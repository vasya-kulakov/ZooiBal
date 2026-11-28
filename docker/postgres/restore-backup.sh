#!/bin/sh
set -eu

backup_file="${DATABASE_BACKUP_FILE:-/backup/backup.dump}"

if [ ! -f "$backup_file" ]; then
    echo "Database backup not found at $backup_file" >&2
    exit 1
fi

signature="$(od -An -N5 -tx1 "$backup_file" | tr -d '[:space:]')"

if [ "$signature" = "5047444d50" ]; then
    echo "Restoring PostgreSQL custom-format backup"
    pg_restore \
        --exit-on-error \
        --no-owner \
        --no-acl \
        --username "$POSTGRES_USER" \
        --dbname "$POSTGRES_DB" \
        "$backup_file"
else
    echo "Restoring PostgreSQL SQL backup"
    psql \
        --set ON_ERROR_STOP=1 \
        --username "$POSTGRES_USER" \
        --dbname "$POSTGRES_DB" \
        --file "$backup_file"
fi

touch "$PGDATA/.backup-restored"
