ARG POSTGRES_VERSION=17
FROM postgres:${POSTGRES_VERSION}-alpine

COPY restore-backup.sh /docker-entrypoint-initdb.d/20-restore-backup.sh
RUN chmod 0555 /docker-entrypoint-initdb.d/20-restore-backup.sh
