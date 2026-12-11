import os
import psycopg2
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

def get_conn():
    return psycopg2.connect(
        host="postgres",
        dbname=os.environ.get("DB_NAME", "igov_prod"),
        user=os.environ.get("DB_USER", "admin_igov"),
        password=os.environ.get("DB_PASSWORD", ""),
    )

def init_db():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS clients (
                    id SERIAL PRIMARY KEY,
                    nom VARCHAR(120) NOT NULL,
                    ville VARCHAR(120),
                    cree_le TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("ALTER TABLE clients ADD COLUMN IF NOT EXISTS ville VARCHAR(120);")
            cur.execute("ALTER TABLE clients ADD COLUMN IF NOT EXISTS cree_le TIMESTAMP DEFAULT CURRENT_TIMESTAMP;")
        conn.commit()

HTML = """
<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>PRA Cloud Resilient — Portail IGOV</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 780px; margin: 40px auto; padding: 0 16px; }
    form.add { display: flex; gap: 8px; margin-bottom: 24px; }
    input, button { padding: 8px 12px; font-size: 14px; }
    button.del { padding: 4px 8px; font-size: 12px; background: #fee2e2; border: 1px solid #ef4444; color: #991b1b; cursor: pointer; }
    table { width: 100%; border-collapse: collapse; }
    th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
    th { background: #f3f4f6; }
  </style>
</head>
<body>
  <h1>PRA Cloud Résilient — Gestion Clients (IGOV)</h1>
  <p><strong>Total d'enregistrements en base :</strong> {{ total }}</p>
  <form class="add" method="post" action="/ajouter">
    <input type="text" name="nom" placeholder="Nom du client" required>
    <input type="text" name="ville" placeholder="Ville (ex. Rabat)" required>
    <button type="submit">Ajouter</button>
  </form>
  <table>
    <thead><tr><th>ID</th><th>Nom</th><th>Ville</th><th>Date</th><th>Action</th></tr></thead>
    <tbody>
      {% for c in clients %}
      <tr>
        <td>{{ c[0] }}</td>
        <td>{{ c[1] }}</td>
        <td>{{ c[2] or "-" }}</td>
        <td>{{ c[3] }}</td>
        <td>
          <form method="post" action="/supprimer/{{ c[0] }}" style="margin:0;">
            <button class="del" type="submit">Supprimer</button>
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
    init_db()
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM clients;")
            total = cur.fetchone()[0]
            cur.execute("SELECT id, nom, ville, cree_le FROM clients ORDER BY id DESC LIMIT 20;")
            clients = cur.fetchall()
    return render_template_string(HTML, total=total, clients=clients)

@app.route("/ajouter", methods=["POST"])
def ajouter():
    init_db()
    nom = request.form.get("nom", "").strip()
    ville = request.form.get("ville", "").strip()
    if nom and ville:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO clients (nom, ville) VALUES (%s, %s);", (nom, ville))
            conn.commit()
    return redirect("/")

@app.route("/supprimer/<int:client_id>", methods=["POST"])
def supprimer(client_id):
    init_db()
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM clients WHERE id = %s;", (client_id,))
        conn.commit()
    return redirect("/")

@app.route("/health")
def health():
    return {"status": "ok"}, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
