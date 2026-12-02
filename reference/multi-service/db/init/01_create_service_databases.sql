-- Runs once, as the postgres superuser, the first time the container starts with an empty data volume.
-- One role + one database per service, so a service can only reach its own tables.
-- Local dev credentials only: other environments create roles and passwords in infra, not here.
-- New service: copy the block below and rename.

-- service_a
CREATE ROLE service_a LOGIN PASSWORD 'service_a';
CREATE DATABASE service_a OWNER service_a;
REVOKE ALL ON DATABASE service_a FROM PUBLIC;
