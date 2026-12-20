ARG POSTGRES_VERSION=17.12

# The official image, plus pgBackRest, pg_activity and this major's extensions from
# postgres.yaml. archive_command runs inside the PostgreSQL container, so pgBackRest has
# to be here; pg_activity is here because only beside the server can it show each
# backend's CPU, memory and I/O. The official image already carries PostgreSQL's own
# apt repository, so every package matches its distribution.
FROM postgres:${POSTGRES_VERSION}
ARG PGBACKREST_VERSION=2.60.1
# Extensions as PGDG names their packages, without the postgresql-<major>- prefix,
# separated by spaces: pgvector, repack, postgis-3.
ARG EXTENSIONS=""

# The server is held: an extension built against a newer minor than the image's must
# fail the build, not upgrade PostgreSQL behind the image's tag. The hold stays, so
# images built on this one are protected the same way.
RUN set -eux; \
  apt-mark hold "postgresql-${PG_MAJOR}" "postgresql-client-${PG_MAJOR}"; \
  packages=""; \
  for extension in ${EXTENSIONS}; do \
    packages="${packages} postgresql-${PG_MAJOR}-${extension}"; \
  done; \
  apt-get update; \
  apt-get install -y --no-install-recommends \
    ca-certificates \
    "pgbackrest=${PGBACKREST_VERSION}-*" \
    pg-activity \
    ${packages}; \
  rm -rf /var/lib/apt/lists/*; \
  pgbackrest version | grep -qx "pgBackRest ${PGBACKREST_VERSION}"; \
  postgres --version | grep -qF "(Debian ${PG_VERSION})"; \
  pg_activity --version; \
  if [ -n "${packages}" ]; then dpkg-query -W ${packages}; fi

# Configuration comes from PGBACKREST_* environment variables, not a file; the
# directories pgBackRest writes to belong to postgres.
RUN install -d -o postgres -g postgres -m 0750 \
  /var/lib/pgbackrest /var/log/pgbackrest /var/spool/pgbackrest /tmp/pgbackrest

# pgBackRest's data directory is the image's own: PGDATA moved in PostgreSQL 18's image.
ENV PGBACKREST_PG1_PATH=${PGDATA}

LABEL systems.glo.pgbackrest.version="${PGBACKREST_VERSION}" \
  systems.glo.postgres.extensions="${EXTENSIONS}"
