#!/bin/bash
# bd-14: respaldo diario de ti3062_14 hacia el volumen LUKS en /respaldos.
# Instalar como /usr/local/bin/respaldo-postgresql.sh (root:root, 700) y programar en el cron de ROOT:
#   sudo crontab -e   ->   0 2 * * * /usr/local/bin/respaldo-postgresql.sh >> /var/log/respaldo-postgresql.log 2>&1
set -euo pipefail
umask 077
DESTINO=/respaldos/postgresql
BASE=ti3062_14

# Si el volumen LUKS está cerrado no se respalda (evita escribir en el disco sin cifrar)
mountpoint -q /respaldos || { echo "$(date -Is) ERROR: /respaldos no está montado (LUKS cerrado)" >&2; exit 1; }

ARCHIVO="$DESTINO/${BASE}_$(date +%F_%H-%M-%S).sql.gz"
runuser -u postgres -- pg_dump --no-owner "$BASE" | gzip > "$ARCHIVO"
gzip -t "$ARCHIVO"
find "$DESTINO" -type f -name "${BASE}_*.sql.gz" -mtime +7 -delete
echo "$(date -Is) OK: $ARCHIVO ($(du -h "$ARCHIVO" | cut -f1))"
