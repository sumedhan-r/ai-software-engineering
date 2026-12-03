# migrations

Placeholder. Schema migrations will be managed with Alembic; until then this folder is empty.

Migrations run against the `app` database as the `app` role, as a step before the app starts (locally and in deploys). They are not run by the database container's `init/`.
