set -e

# Create role only if it doesn't exist
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
DO
\$do\$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles WHERE rolname = '$APP_DB_USER'
   ) THEN
      CREATE ROLE $APP_DB_USER WITH LOGIN SUPERUSER PASSWORD '$APP_DB_PASSWORD';
   END IF;
END
\$do\$;
EOSQL

# Create database only if it doesn't exist
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
DO
\$do\$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_database WHERE datname = '$POSTGRES_DB'
   ) THEN
      CREATE DATABASE $POSTGRES_DB OWNER $APP_DB_USER;
   END IF;
END
\$do\$;
EOSQL

echo "Initialization complete."
