cat <<'EOF' > app/app.py
import os
import psycopg2
from flask import Flask, render_template_string, request, redirect

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "postgres"),
        database=os.environ.get("DB_NAME", "igov_prod"),
        user=os.environ.get("DB_USER", "admin_igov"),
        password=os.environ.get("DB_PASSWORD", "")
    )

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>PRA Cloud Résilient — Gestion Clients (IGOV)</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #fff; color: #111; }
        h1 { font-size: 28px; margin-bottom: 10px; }
        .stats { font-size: 16px; margin-bottom: 20px; }
        form.add-form { display: flex; gap: 10px; margin-bottom: 25px; }
        input { padding: 10px; font-size: 14px; border: 1px solid #ccc; border-radius: 4px; width: 220px; }
        button.btn-add { padding: 10px 18px; font-size: 14px; cursor: pointer; background: #eee; border: 1px solid #999; border-radius: 4px; }
        table { width: 100%; max-width: 900px; border-collapse: collapse; }
        th, td { border: 1px solid #ddd; padding: 10px 12px; text-align: left; }
        th { background: #f5f5f5; }
        button.btn-del { background: #fde8e8; color: #b91c1c; border: 1px solid #f5b5b5; padding: 5px 10px; border-radius: 4px; cursor: pointer; }
    </style>
</head>
<body>
    <h1>PRA Cloud Résilient — Gestion Clients (IGOV)</h1>
    <div class="stats"><strong>Total d'enregistrements en base :</strong> {{ total }}</div>

    <form class="add-form" method="POST" action="/ajouter">
        <input type="text" name="nom" placeholder="Nom du client" required>
        <input type="text" name="ville" placeholder="Ville (ex. Rabat)" required>
        <button class="btn-add" type="submit">Ajouter</button>
    </form>

    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Nom</th>
                <th>Ville</th>
                <th>Date</th>
                <th>Action</th>
            </tr>
        </thead>
        <tbody>
            {% for c in clients %}
            <tr>
                <td>{{ c[0] }}</td>
                <td>{{ c[1] }}</td>
                <td>{{ c[2] or '-' }}</td>
                <td>{{ c[3] }}</td>
                <td>
                    <form method="POST" action="/supprimer/{{ c[0] }}" style="margin:0;">
                        <button class="btn-del" type="submit">Supprimer</button>
                    </form>
                </td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
</body>
</html>
"""

@app.route("/")
def index():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM clients;")
    total = cur.fetchone()[0]
    cur.execute("SELECT id, nom, ville, date_creation FROM clients ORDER BY id DESC LIMIT 20;")
    clients = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(HTML_TEMPLATE, total=total, clients=clients)

@app.route("/ajouter", methods=["POST"])
def ajouter():
    nom = request.form.get("nom", "").strip()
    ville = request.form.get("ville", "").strip()
    if nom:
        conn = get_db_connection()
        cur = conn.cursor()
        # Trouve le plus petit ID manquant ou MAX(id) + 1
        cur.execute("""
            SELECT COALESCE(
                (SELECT gs FROM generate_series(1, COALESCE((SELECT MAX(id) FROM clients), 0) + 1) gs
                 WHERE NOT EXISTS (SELECT 1 FROM clients WHERE id = gs)
                 ORDER BY gs LIMIT 1),
                1
            );
        """)
        prochain_id = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO clients (id, nom, ville) VALUES (%s, %s, %s);",
            (prochain_id, nom, ville)
        )
        cur.execute("SELECT setval(pg_get_serial_sequence('clients', 'id'), COALESCE((SELECT MAX(id) FROM clients), 1), true);")
        conn.commit()
        cur.close()
        conn.close()
    return redirect("/")

@app.route("/supprimer/<int:client_id>", methods=["POST"])
def supprimer(client_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM clients WHERE id = %s;", (client_id,))
    # Compacte les IDs pour éviter tout décalage si l'utilisateur ajoute ensuite
    cur.execute("""
        WITH renum AS (
            SELECT id, ROW_NUMBER() OVER (ORDER BY id) AS new_id
            FROM clients
        )
        UPDATE clients c
        SET id = r.new_id
        FROM renum r
        WHERE c.id = r.id AND c.id <> r.new_id;
    """)
    cur.execute("SELECT setval(pg_get_serial_sequence('clients', 'id'), COALESCE((SELECT MAX(id) FROM clients), 1), true);")
    conn.commit()
    cur.close()
    conn.close()
    return redirect("/")

@app.route("/health")
def health():
    return {"status": "ok"}, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
EOF
