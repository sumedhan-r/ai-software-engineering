-- Runs once, as the postgres superuser, the first time the container starts with an empty data volume.
-- One role + one database per service, so a service can only reach its own tables.
-- Local dev credentials only: other environments create roles and passwords in infra, not here.
-- New service: copy the block below and rename.

-- greetings_service
CREATE ROLE greetings_service LOGIN PASSWORD 'greetings_service';
CREATE DATABASE greetings_service OWNER greetings_service;
REVOKE ALL ON DATABASE greetings_service FROM PUBLIC;
