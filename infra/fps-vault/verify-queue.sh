#!/usr/bin/env bash
# Run from the installed directory as root. Never modifies fps_queue.
set -euo pipefail
db="probe_$(openssl rand -hex 8)"
database() { docker compose exec -T database "$@"; }
database createdb -U postgres "$db"
trap 'database dropdb -U postgres "$db"' EXIT
probe() { database psql -XqAt -v ON_ERROR_STOP=1 -U postgres -d "$db" "$@"; }
probe < queue.sql
probe <<'SQL'
INSERT INTO tasks(asset,lane,state) SELECT 'fixture-'||i,'01','READY' FROM generate_series(1,60) i;
DO $$ BEGIN IF EXISTS (SELECT FROM take_job('test','01')) THEN RAISE EXCEPTION 'Hold failed'; END IF; END $$;
UPDATE control SET paused=false;
SQL
database sh -ec 'f=$(mktemp); echo "SELECT * FROM take_job(chr(97)||:client_id, chr(48)||chr(49));" > "$f"; pgbench -n -U postgres -c 60 -j 4 -t 1 -f "$f" "$1"; rm "$f"' sh "$db"
[[ $(probe -c "SELECT count(DISTINCT owner_id) FROM tasks WHERE state='CLAIMED'") == 60 ]]
[[ $(probe -c "SELECT count(*) FROM events") == 60 ]]
echo "60 distinct simulated clients claimed 60 separate tasks."
