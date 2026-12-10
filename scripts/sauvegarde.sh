#!/bin/bash
set -e
set -a; source .env; set +a
mkdir -p coffre_s3 journaux

HORODATAGE=$(date +"%Y%m%d_%H%M%S")
ARCHIVE="sauvegarde_${HORODATAGE}.tar.gz"
ARCHIVE_CHIFFREE="${ARCHIVE}.enc"

docker exec pra_postgres pg_dump -U "$DB_USER" "$DB_NAME" > "/tmp/base_${HORODATAGE}.sql"
tar -czf "/tmp/${ARCHIVE}" -C /tmp "base_${HORODATAGE}.sql"

openssl enc -aes-256-cbc -salt -pbkdf2 -pass env:CLE_CHIFFREMENT \
  -in "/tmp/${ARCHIVE}" -out "coffre_s3/${ARCHIVE_CHIFFREE}"

sha256sum "coffre_s3/${ARCHIVE_CHIFFREE}" > "coffre_s3/${ARCHIVE_CHIFFREE}.sha256"
rm -f "/tmp/base_${HORODATAGE}.sql" "/tmp/${ARCHIVE}"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] SAUVEGARDE OK -> ${ARCHIVE_CHIFFREE}" | tee -a journaux/pra.log
