#!/usr/bin/env bash
# Operator-only cold backup to an existing encrypted Restic repository.
set -euo pipefail
umask 077
[[ $EUID == 0 && -f queue.sql && -d postgres && -d /mnt/game-storage/fps-vault/data && -d config && -f .env ]] || exit 1
: "${RESTIC_REPOSITORY:?Set an independent backup target}"
: "${RESTIC_PASSWORD_FILE:?Set the path to a private password file outside the vault}"
source ./drive.sh
check_disk "$(cat disk.uuid)"
restic snapshots >/dev/null
docker compose stop vault database
trap 'docker compose up -d' EXIT
restic backup --tag fps-vault "$PWD" /mnt/game-storage/fps-vault
docker compose up -d
trap - EXIT
restic check
