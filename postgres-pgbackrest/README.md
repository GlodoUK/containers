# postgres-pgbackrest

The official `postgres` image with [pgBackRest](https://pgbackrest.org),
[pg_activity](https://github.com/dalibo/pg_activity) and a handful of extensions.
Nothing is configured in the image: it all happens at run time.

## Backups

pgBackRest is configured through PostgreSQL's `-c` flags and `PGBACKREST_*` environment
variables. doop does this for you from a project's `pgbackrest:` block.

The container that runs scheduled backups must use the same pgBackRest version as this
image. You'll find it in the tag and in the `systems.glo.pgbackrest.version` label.

## What's running?

```sh
docker exec -it <container> pg_activity -U postgres
```

Run inside the container, pg_activity also shows each query's CPU, memory and I/O.

### Repacking tables

On 13 to 18, run the `pg_repack` that comes with the image, inside the container. It
must match the extension's version, so one from elsewhere will refuse to run:

```sh
docker exec -it <container> pg_repack -U postgres -d <database> --table <table>
```

19 does this itself, so it has no pg_repack: `REPACK (CONCURRENTLY) <table>;`

## Changing what's built

Everything lives in `postgres.yaml`: one entry per PostgreSQL major, each with its own
extensions. Extensions use PGDG's package name without the `postgresql-<major>-` prefix,
so `postgresql-17-postgis-3` is `postgis-3`.

PGDG builds extensions against the latest minor release, so keep the `postgres` versions
current. If one falls behind, its build fails rather than quietly upgrading PostgreSQL
under the image's tag.

To see which versions an image has: `docker run --rm <image> dpkg-query -W 'postgresql-*'`

## Building locally

```sh
docker build . \
  --build-arg POSTGRES_VERSION=17.12 \
  --build-arg PGBACKREST_VERSION=2.60.1 \
  --build-arg EXTENSIONS="pgvector repack hypopg pg-hint-plan pg-wait-sampling"
```
