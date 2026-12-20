#!/bin/bash
# Runs once, on an empty data volume (clickhouse-server entrypoint). Creates the two databases
# and one user per tenant. Grants follow:
#   Langfuse  https://langfuse.com/self-hosting/deployment/infrastructure/clickhouse#user-permissions (checked 2026-12-20)
#   ClickStack https://clickhouse.com/docs/use-cases/observability/clickstack/ingesting-data/otel-collector (checked 2026-12-20)
set -euo pipefail
clickhouse client --user "$CLICKHOUSE_USER" --password "$CLICKHOUSE_PASSWORD" --multiquery <<SQL
CREATE DATABASE IF NOT EXISTS langfuse;
CREATE DATABASE IF NOT EXISTS otel;

CREATE USER IF NOT EXISTS langfuse IDENTIFIED WITH sha256_password BY '${CH_LANGFUSE_PASSWORD}' DEFAULT DATABASE langfuse;
GRANT SELECT, INSERT, ALTER UPDATE, ALTER DELETE, CREATE TABLE, CREATE VIEW, DROP TABLE, DROP VIEW,
      ALTER ADD COLUMN, ALTER MODIFY COLUMN, ALTER DROP COLUMN, ALTER VIEW MODIFY QUERY,
      ALTER ADD INDEX, ALTER DROP INDEX, ALTER MATERIALIZE INDEX, ALTER SETTINGS, ALTER MATERIALIZE COLUMN,
      SYSTEM SYNC REPLICA, SYSTEM MERGES
  ON langfuse.* TO langfuse;
GRANT SELECT(database, table, name, partition, partition_id, active, rows) ON system.parts TO langfuse;
GRANT SELECT(database, table, is_done) ON system.mutations TO langfuse;
GRANT SELECT(database, name, engine) ON system.tables TO langfuse;
GRANT SELECT ON system.processes TO langfuse;
GRANT SELECT ON system.query_log TO langfuse;

CREATE USER IF NOT EXISTS otel_ingest IDENTIFIED WITH sha256_password BY '${CH_OTEL_PASSWORD}' DEFAULT DATABASE otel;
GRANT SELECT, INSERT, CREATE DATABASE, CREATE TABLE, CREATE VIEW, CREATE DICTIONARY, ALTER, DROP TABLE, DROP VIEW ON otel.* TO otel_ingest;

CREATE SETTINGS PROFILE IF NOT EXISTS readonly_profile SETTINGS readonly = 2;
CREATE USER IF NOT EXISTS hyperdx_reader IDENTIFIED WITH sha256_password BY '${CH_READER_PASSWORD}'
  DEFAULT DATABASE otel SETTINGS PROFILE readonly_profile;
GRANT SELECT ON otel.* TO hyperdx_reader;
GRANT SELECT ON langfuse.* TO hyperdx_reader;
GRANT SELECT ON system.* TO hyperdx_reader;
SQL
