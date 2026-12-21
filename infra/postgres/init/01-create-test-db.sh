#!/bin/sh
set -eu

if [ -z "${POSTGRES_TEST_DB:-}" ]; then
  echo "POSTGRES_TEST_DB is not set; skipping test database creation" >&2
  exit 0
fi

if psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" --tuples-only --no-align \
  --command "SELECT 1 FROM pg_database WHERE datname = '$POSTGRES_TEST_DB'" | grep -qx '1'; then
  echo "Database $POSTGRES_TEST_DB already exists"
else
  createdb --username "$POSTGRES_USER" --owner "$POSTGRES_USER" "$POSTGRES_TEST_DB"
  echo "Created database $POSTGRES_TEST_DB"
fi
