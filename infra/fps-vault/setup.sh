#!/usr/bin/env bash
set -euo pipefail
umask 077
cd -- "$(dirname -- "$0")"
[[ $EUID == 0 && $# == 2 && $1 == /srv ]] || { echo "Run sudo bash setup.sh /srv FILESYSTEM_UUID"; exit 1; }
for tool in docker openssl curl realpath; do command -v "$tool" >/dev/null; done
source ./drive.sh
check_disk "$2"
volume=/mnt/game-storage/fps-vault
[[ ! -e "$volume" && ! -L "$volume" ]] || { echo "Existing asset directory, stopping."; exit 1; }
(( $(df -B1 --output=avail /mnt/game-storage | tail -1) >= 100*1024**3 )) || exit 1
docker compose version
docker info >/dev/null
[[ $(docker context inspect --format '{{.Endpoints.docker.Host}}') == unix:///var/run/docker.sock && -z ${DOCKER_HOST:-} ]] || { echo "Local default Docker socket required"; exit 1; }
[[ $(docker version --format '{{.Server.Version}}' | cut -d. -f1) -ge 28 ]] || { echo "Docker 28+ required"; exit 1; }
python3 - <<'PYPORT'
import socket
with socket.socket() as s:
    s.bind(('127.0.0.1',3310))
PYPORT
parent=$(realpath -e -- "$1")
df -h "$parent"
available=$(df -B1 --output=avail "$parent" | tail -1)
(( available >= 80*1024**3 )) || { echo "This pilot requires 80 GiB free on the selected drive at installation."; exit 1; }
target="$parent/fps-vault"
[[ ! -e "$target" ]] || { echo "Existing installation or partial setup at $target. Inspect before continuing."; exit 1; }
[[ $(stat -c %u "$parent") == 0 && $(stat -c %a "$parent") =~ [0-7][0145][0145]$ ]] || { echo "Choose a root-owned parent without group or other write permission."; exit 1; }
if docker ps -a --filter label=com.docker.compose.project=fps-vault -q | grep -q .; then echo "Project already exists"; exit 1; fi
image_digest() {
  docker pull "$1" >&2
  docker image inspect --format '{{index .RepoDigests 0}}' "$1"
}
db=$(image_digest postgres:17-alpine)
app=$(image_digest docker.gitea.com/gitea:latest-rootless)
mkdir -m 700 -- "$target"
cp drive.sh compose.yaml queue.sql verify-queue.sh backup.sh "$target/"
cd "$target"
printf '%s\n' "$2" > disk.uuid
check_disk "$2"
mkdir -m 700 "$volume"
mkdir postgres config "$volume/data"
chown 1000:1000 "$volume/data" config
password=$(openssl rand -hex 32)
cat > .env <<ENV
DB_IMAGE=$db
VAULT_IMAGE=$app
DB_PASSWORD=$(openssl rand -hex 32)
APP_PASSWORD=$password
LFS_KEY=$(openssl rand -base64 32 | tr '+/' '-_' | tr -d '=')
SECRET_KEY=$(openssl rand -hex 32)
INTERNAL_TOKEN=$(openssl rand -hex 64)
ENV
docker compose config -q
docker compose up -d --wait database
docker compose exec -T database psql -U postgres -d gitea -v ON_ERROR_STOP=1 <<SQL
CREATE ROLE vault LOGIN PASSWORD '$password';
ALTER DATABASE gitea OWNER TO vault;
CREATE DATABASE fps_queue;
SQL
docker compose exec -T database psql -U postgres -d fps_queue -v ON_ERROR_STOP=1 < queue.sql
docker compose up -d vault
curl -fsS --retry 45 --retry-delay 2 --retry-all-errors http://127.0.0.1:3310/api/healthz
echo "Creating local admin. Password output will be in $target/first-login.txt (root only)."
docker compose exec -T vault gitea --config /etc/gitea/app.ini admin user create --username fpsowner --email fpsowner@localhost.invalid --admin --random-password --random-password-length 24 --must-change-password=true > first-login.txt
echo "Vault ready on loopback. No assets migrated. Queue on HOLD."
