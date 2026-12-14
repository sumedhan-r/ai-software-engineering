# db

PostgreSQL for local development of the single-service reference: one database, `app`, owned by the `app` role the application connects as.

```
db/
  Dockerfile        # postgres:17 + init/ and seeds/
  init/             # SQL run once by the superuser, on first start with an empty volume
    01_create_app_database.sql   # role + database
    02_extensions.sql            # extensions (need superuser)
  migrations/       # schema changes: Alembic, placeholder for now
  seeds/            # local/dev sample data, NNNN_short_description.sql
```

## Order

| Step | Folder | Runs as | When |
| --- | --- | --- | --- |
| 1 | `init/` | `postgres` (superuser) | Automatically, once, on an empty volume |
| 2 | `migrations/` | `app` | Before the app starts, locally and on every deploy |
| 3 | `seeds/` | `app` | On demand, local/dev only |

Seeds depend on tables that migrations create, so they can't run in `init/`.

## Run

```bash
# from reference/single-service/
docker compose up --build db
# connect: postgresql://app:app@localhost:5432/app

# after migrations, load seeds:
docker compose exec db sh -c 'for f in /db/seeds/*.sql; do psql -v ON_ERROR_STOP=1 -U app -d app -f "$f"; done'

# start over (init/ runs again):
docker compose down -v
```

## Rules

- `init/` is for what needs the superuser: roles, databases, extensions. Tables go in migrations.
- Seeds are sample data, never production data, and must be re-runnable (`ON CONFLICT DO NOTHING`).
- The passwords in `init/` are for local dev only.
