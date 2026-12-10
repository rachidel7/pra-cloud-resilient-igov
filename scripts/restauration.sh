#!/bin/bash
# set -e
set -a; source .env; set +a
DEBUT_RTO=$(date +%s.%N)
echo "[$(date '+%Y-%m-%d %H:%M:%S')] DEBUT RESTAURATION PRA..." | tee -a journaux/pra.log

ARCHIVE_VALIDE=""
for fic in $(ls -t coffre_s3/*.enc); do
  if sha256sum -c "${fic}.sha256" > /dev/null 2>&1; then
    ARCHIVE_VALIDE="$fic"
    echo "[OK] Integrite SHA-256 validee pour : ${ARCHIVE_VALIDE}" | tee -a journaux/pra.log
    break
  else
    echo "[ALERTE] Archive corrompue detectee et rejetee : ${fic}" | tee -a journaux/pra.log
  fi
done

openssl enc -d -aes-256-cbc -pbkdf2 -pass env:CLE_CHIFFREMENT \
  -in "${ARCHIVE_VALIDE}" -out "/tmp/restauration.tar.gz"
tar -xzf "/tmp/restauration.tar.gz" -C /tmp

docker compose up -d --wait
docker exec -i pra_postgres psql -U "$DB_USER" -d "$DB_NAME" < /tmp/base_*.sql > /dev/null
rm -f /tmp/base_*.sql /tmp/restauration.tar.gz

FIN_RTO=$(date +%s.%N)
RTO_TOTAL=$(python3 -c "print(round(${FIN_RTO} - ${DEBUT_RTO}, 2))")
echo "[$(date '+%Y-%m-%d %H:%M:%S')] REPRISE TERMINEE — RTO MESURE : ${RTO_TOTAL} s" | tee -a journaux/pra.log
