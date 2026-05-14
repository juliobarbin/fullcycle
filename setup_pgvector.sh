#!/bin/bash
set -e

KEY_URL="https://www.postgresql.org/media/keys/ACCC4CF8.asc"
KEY_PATH="/usr/share/postgresql-common/pgdg/apt.postgresql.org.asc"
REPO_LINE="deb [signed-by=${KEY_PATH}] https://apt.postgresql.org/pub/repos/apt jammy-pgdg main"

sudo install -d /usr/share/postgresql-common/pgdg
sudo curl -fsSL -o "$KEY_PATH" "$KEY_URL"
echo "$REPO_LINE" | sudo tee /etc/apt/sources.list.d/pgdg.list
sudo apt-get update
sudo apt-get install -y postgresql-14-pgvector
sudo -u postgres psql -d rag -c "CREATE EXTENSION IF NOT EXISTS vector;"
psql "postgresql://postgres:postgres@localhost:5432/rag" -c "SELECT extname FROM pg_extension;"
