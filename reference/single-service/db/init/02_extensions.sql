-- Extensions need the superuser, so they are enabled here, not in migrations.
\connect app

-- Uncomment what the schema needs:
-- CREATE EXTENSION IF NOT EXISTS pg_trgm;    -- trigram text search
-- CREATE EXTENSION IF NOT EXISTS citext;     -- case-insensitive text
