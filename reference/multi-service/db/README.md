# db

PostgreSQL for local development of all services. One server, but **one database and one role per service**, so a service can only reach its own tables. That keeps the database-per-service boundary even though everything runs in one container locally.

```
db/
  Dockerfile        # postgres:17 + init/ and seeds/
  init/             # SQL run once by the superuser, on first start with an empty volume
    01_create_service_databases.sql   # one role + database per service
    02_extensions.sql                 # extensions per service database (need superuser)
  migrations/       # schema changes: Alembic, placeholder for now
  seeds/
    greetings_service/  # local/dev sample data, NNNN_short_description.sql
```

## Order

| Step | Folder | Runs as | When |
| --- | --- | --- | --- |
| 1 | `init/` | `postgres` (superuser) | Automatically, once, on an empty volume |
| 2 | `migrations/` | the service's role | Before that service starts, locally and on every deploy |
| 3 | `seeds/<service>/` | the service's role | On demand, local/dev only |

Seeds depend on tables that migrations create, so they can't run in `init/`.

## Run

```bash
# from reference/multi-service/
docker compose up --build db
# greetings_service connects with: postgresql://greetings_service:greetings_service@localhost:5432/greetings_service

# after migrations, load greetings_service's seeds:
docker compose exec db sh -c 'for f in /db/seeds/greetings_service/*.sql; do psql -v ON_ERROR_STOP=1 -U greetings_service -d greetings_service -f "$f"; done'

# start over (init/ runs again):
docker compose down -v
```

## Adding a service's database

1. Copy the `greetings_service` block in `init/01_create_service_databases.sql` (and `02_extensions.sql` if needed) and rename it.
2. Create `seeds/orders_service/`.
3. Recreate the volume: `docker compose down -v && docker compose up --build`.

## Rules

- A service only touches its own database. No cross-service tables, foreign keys or queries; services talk over their APIs.
- `init/` is for what needs the superuser: roles, databases, extensions. Tables go in migrations.
- Seeds are sample data, never production data, and must be re-runnable (`ON CONFLICT DO NOTHING`).
- The passwords in `init/` are for local dev only.
