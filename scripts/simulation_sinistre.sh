#!/bin/bash
source .env
case "$1" in
  1) echo "=== SCENARIO 1 : Suppression forcee du conteneur PostgreSQL ==="
     docker rm -f pra_postgres ;;
  2) echo "=== SCENARIO 2 : Suppression logique de la table clients ==="
     docker exec pra_postgres psql -U "$DB_USER" -d "$DB_NAME" -c "DROP TABLE IF EXISTS clients CASCADE;" ;;
  3) echo "=== SCENARIO 3 : Sinistre majeur total (docker compose down -v) ==="
     docker compose down -v ;;
  4) echo "=== SCENARIO 4 : Alteration d'un octet sur la derniere sauvegarde ==="
     DERNIERE=$(ls -t coffre_s3/*.enc | head -n 1)
     printf '\x00' >> "$DERNIERE"
     echo "Archive alteree : $DERNIERE" ;;
  *) echo "Usage : bash scripts/simulation_sinistre.sh [1|2|3|4]" ;;
esac
