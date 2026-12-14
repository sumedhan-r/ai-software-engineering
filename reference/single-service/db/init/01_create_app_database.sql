-- Runs once, as the postgres superuser, the first time the container starts with an empty data volume.
-- Creates the role the application connects as (never postgres) and the database it owns.
-- Local dev credentials only: other environments create roles and passwords in infra, not here.

CREATE ROLE app LOGIN PASSWORD 'app';
CREATE DATABASE app OWNER app;
