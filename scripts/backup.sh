#!/usr/bin/env bash
# Database backup script for HMS PostgreSQL
# Uses environment variables for credentials:
#   PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE
set -euo pipefail

: "${PGHOST:=localhost}"
: "${PGPORT:=5432}"
: "${PGUSER:=hms}"
: "${PGPASSWORD:=hms_password}"
: "${PGDATABASE:=hms}"

BACKUP_DIR="${BACKUP_DIR:-/backups}"
KEEP_DAYS=7
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
FILENAME="${BACKUP_DIR}/${PGDATABASE}_${TIMESTAMP}.sql.gz"

mkdir -p "$BACKUP_DIR"

echo "[$(date)] Starting backup of database '${PGDATABASE}' ..."

export PGPASSWORD
pg_dump -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" \
    --no-owner --no-acl | gzip > "$FILENAME"

echo "[$(date)] Backup saved to ${FILENAME}"

# Remove backups older than KEEP_DAYS
echo "[$(date)] Removing backups older than ${KEEP_DAYS} days ..."
find "$BACKUP_DIR" -name "${PGDATABASE}_*.sql.gz" -type f -mtime +${KEEP_DAYS} -delete

echo "[$(date)] Backup complete."
