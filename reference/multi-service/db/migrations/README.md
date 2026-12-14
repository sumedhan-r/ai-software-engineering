# migrations

Placeholder. Schema migrations will be managed with Alembic, one migration history per service; until then this folder is empty.

Each service's migrations run against its own database as its own role (e.g. `greetings_service`), as a step before that service starts. They are not run by the database container's `init/`.
