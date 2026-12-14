# Local/dev PostgreSQL for all services: one server, one database + role per service.
# Built by ../compose.yaml (service "db").
FROM postgres:17

# .sql files here run once, in name order, as the superuser, on first start with an empty data volume
COPY init/ /docker-entrypoint-initdb.d/

# One subfolder per service; applied on demand after migrations (see README.md)
COPY seeds/ /db/seeds/
