-- Extensions need the superuser, so they are enabled here, not in migrations.
-- Enable them per service database, only where that service needs them.

\connect greetings_service
-- CREATE EXTENSION IF NOT EXISTS pg_trgm;    -- trigram text search
-- CREATE EXTENSION IF NOT EXISTS citext;     -- case-insensitive text
