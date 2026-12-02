# Local/dev PostgreSQL for the single-service reference. Built by ../compose.yaml (service "db").
FROM postgres:17

# .sql files here run once, in name order, as the superuser, on first start with an empty data volume
COPY init/ /docker-entrypoint-initdb.d/

# Applied on demand after migrations (see README.md)
COPY seeds/ /db/seeds/
