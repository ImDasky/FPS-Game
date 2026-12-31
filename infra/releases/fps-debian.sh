#!/usr/bin/env bash
set -euo pipefail
umask 077
if [[ $EUID != 0 && ${1:-} != --check && ${1:-} != --inspect ]]; then echo 'Use sudo bash fps-debian.sh or bash fps-debian.sh --check'; exit 1; fi
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
cd "$stage"
cat > drive.sh <<'END_FPS_ITEM'
# Sourced by setup and backup. Accept only the explicitly selected mounted filesystem.
check_disk() {
  local root=/mnt/game-storage
  [[ ${1:-} =~ ^[0-9a-fA-F-]{8,64}$ ]] || { echo "Supply the verified filesystem UUID"; return 1; }
  [[ $(realpath -e "$root") == "$root" ]] && mountpoint -q "$root" &&
    [[ $(findmnt -nro UUID -M "$root") == "$1" ]] &&
    [[ $(findmnt -nro FSTYPE -M "$root") =~ ^(ext4|xfs|btrfs)$ ]] &&
    [[ $(stat -c %d "$root") != $(stat -c %d /) ]] &&
    [[ $(stat -c %u "$root") == 0 && $(stat -c %a "$root") =~ [0-7][0145][0145]$ ]] ||
    { echo "Expected the specified separate root-owned Linux volume at $root. Stopping."; return 1; }
  df -h "$root"
}
END_FPS_ITEM
cat > compose.yaml <<'END_FPS_ITEM'
name: fps-vault
services:
  vault:
    image: ${VAULT_IMAGE:?run setup first}
    restart: unless-stopped
    logging:
      driver: local
      options:
        max-size: "10m"
        max-file: "3"
    ports:
      - "127.0.0.1:3310:3000"
    volumes:
      - type: bind
        source: /mnt/game-storage/fps-vault/data
        target: /var/lib/gitea
        bind:
          create_host_path: false
      - ./config:/etc/gitea
      - ./metadata:/var/lib/fps-meta
    environment:
      GITEA__database__DB_TYPE: sqlite3
      GITEA__database__PATH: /var/lib/fps-meta/gitea.db
      GITEA__indexer__REPO_INDEXER_ENABLED: "false"
      GITEA__server__ROOT_URL: http://127.0.0.1:3310/
      GITEA__server__DISABLE_SSH: "true"
      GITEA__server__LFS_START_SERVER: "true"
      GITEA__server__LFS_JWT_SECRET: ${LFS_KEY:?}
      GITEA__security__INSTALL_LOCK: "true"
      GITEA__security__SECRET_KEY: ${SECRET_KEY:?}
      GITEA__security__INTERNAL_TOKEN: ${INTERNAL_TOKEN:?}
      GITEA__service__DISABLE_REGISTRATION: "true"
      GITEA__service__REQUIRE_SIGNIN_VIEW: "true"
      GITEA__repository__FORCE_PRIVATE: "true"
      GITEA__actions__ENABLED: "false"
      GITEA__webhook__ALLOWED_HOST_LIST: external
END_FPS_ITEM
cat > setup.sh <<'END_FPS_ITEM'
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
app=$(image_digest docker.gitea.com/gitea:latest-rootless)
mkdir -m 700 -- "$target"
cp drive.sh compose.yaml backup.sh "$target/"
cd "$target"
printf '%s\n' "$2" > disk.uuid
check_disk "$2"
mkdir -m 700 "$volume"
mkdir metadata config "$volume/data"
chown 1000:1000 "$volume/data" config metadata
cat > .env <<ENV
VAULT_IMAGE=$app
LFS_KEY=$(openssl rand -base64 32 | tr '+/' '-_' | tr -d '=')
SECRET_KEY=$(openssl rand -hex 32)
INTERNAL_TOKEN=$(openssl rand -hex 64)
ENV
docker compose config -q
docker compose up -d vault
curl -fsS --retry 45 --retry-delay 2 --retry-all-errors http://127.0.0.1:3310/api/healthz
echo "Creating local admin. Password output will be in $target/first-login.txt (root only)."
docker compose exec -T vault gitea --config /etc/gitea/app.ini admin user create --username fpsowner --email fpsowner@localhost.invalid --admin --random-password --random-password-length 24 --must-change-password=true > first-login.txt
echo "Vault ready on loopback. No assets migrated."
END_FPS_ITEM
cat > backup.sh <<'END_FPS_ITEM'
#!/usr/bin/env bash
# Operator-only cold backup to an existing encrypted Restic repository.
set -euo pipefail
umask 077
[[ $EUID == 0 && -f disk.uuid && -d metadata && -d /mnt/game-storage/fps-vault/data && -d config && -f .env ]] || exit 1
: "${RESTIC_REPOSITORY:?Set an independent backup target}"
: "${RESTIC_PASSWORD_FILE:?Set the path to a private password file outside the vault}"
source ./drive.sh
check_disk "$(cat disk.uuid)"
restic snapshots >/dev/null
docker compose stop vault
trap 'docker compose up -d' EXIT
restic backup --tag fps-vault "$PWD" /mnt/game-storage/fps-vault
docker compose up -d
trap - EXIT
restic check
END_FPS_ITEM
cat > README.md <<'END_FPS_ITEM'
# Debian Git and LFS storage pilot

Debian runs one Gitea container. It handles logins, Git operations, file transfers and normal maintenance. Its embedded SQLite metadata and configuration live on the system disk. Repositories and LFS objects live on the asset drive. Actions and repository code indexing are disabled. There is no worker, dispatcher, build service or task database in this installer. The earlier SQL files and manifest converter in the branch are historical experiments and are excluded from the release.

## Fresh install

Review the bundle in infra/releases/fps-debian.sh, generated with python3 infra/fps-vault/bundle.py. Do not run over an existing installation. Identify the disk with lsblk -f and inspect contents before mounting. Never assume a disk is empty. Use a persistent mount such as /mnt/game-storage. Substitute the existing /mnt/NAME in every command. Inspect it with sudo bash fps-debian.sh --inspect /mnt/NAME UUID. Keep the existing mount and permissions intact. If another service has access to the whole volume, review isolation and available space first. Never expose the repository to a media scanner or grant Gitea the entire disk. Confirm with findmnt -M /mnt/game-storage. Use a dedicated root-owned ext4, xfs or btrfs mount with no group or other write access. The installer checks for a matching UUID, a separate filesystem, at least 100 GiB available on the drive and 80 GiB on /srv. These are pilot preflight margins, not quotas. No formatting or partitioning is performed.

On a trusted Debian host with local rootful Docker 28+, Compose, Python 3, curl and OpenSSL, check the release digest against the supplied value. Run bash fps-debian.sh --check for shell syntax only. Then run sudo bash fps-debian.sh /mnt/game-storage YOUR_VERIFIED_FILESYSTEM_UUID. The installer pins the pulled image digest and creates /srv/fps-vault and /mnt/game-storage/fps-vault. Read the login locally with sudo cat /srv/fps-vault/first-login.txt. Change the fpsowner password and remove that temporary credential file. Keep credentials private. Stop Compose before unmounting. The UUID check runs at install and backup, not continuously. The asset bind mount disables automatic folder creation.

## Owner and Mac access

From the trusted Mac, run ssh -N -L 127.0.0.1:3310:127.0.0.1:3310 user@10.0.0.200. Keep this tunnel open while accessing the private web interface at http://127.0.0.1:3310/. Create a private fpsowner/FPS-Game-Assets repository with a README on main. Protect main and disallow force pushes and deletion on jobs/**. Give each contributor an individual non-admin account, limiting access to the asset repository. Use read-only access for reviewers. Never give an agent host credentials.

Use Python 3, Git and Git LFS on clients. Authenticate with a repository token via the client's secure Git credential helper. For a Mac checkout from a reviewed receipt, run python3 /path/to/team.py restore JOB FULL_COMMIT from a new local folder. Open JOB/payload in Finder. This downloads the chosen submission only.

## Dot workflow

The client files coordinator.py and team.py belong together in each authorized client environment outside the server. Run from a private writable local workspace. Do not use a shared checkout. Each Dot needs a runtime that can run these tools, reach Gitea and authenticate securely. The owner tunnel does not give cloud Dots access. Before remote use, configure an authenticated HTTPS route with adequate LFS transfer limits, set the matching Gitea ROOT_URL and set FPS_ASSET_REMOTE to the full HTTPS clone URL without credentials on each client. Verify from two separate accounts. No public route or Dot integration is provisioned by this package.

1. Run python3 coordinator.py selftest and python3 team.py selftest locally first. Both use disposable file remotes and deliberately reject a conflicting push. After connecting, python3 team.py probe creates six synthetic branches and checks fresh downloads. Test real asset sizes before scaling.
2. Select up to six approved, independent assignments from the current live plan. Preserve all holds, repository reservations, dependency checks, provenance and review gates. Run python3 coordinator.py dispatch dot01 JOB1 JOB2 using globally agreed lowercase asset/revision IDs. This reserves branches. It does not start agents. Use a unique Dot name but the same job ID on competing clients. Never force-push, take over or rename a rejected assignment to bypass a conflict.
3. Each Dot launches its own authorized workers if supported, one per successful RESERVED result. Give each a separate input folder and task brief. Keep tokens and Git control folders private. Separate folders are cooperative, not security isolation. Preserve local files until verification and backup. Status from python3 coordinator.py status is local to the client.
4. Review completed inputs for editable sources, rights, evidence, dependencies and secrets. Avoid links, hidden files and zero-byte files. Run python3 coordinator.py publish dot01 JOB1 on the client after the worker stops. It pushes to the job branch, verifies a fresh checkout by SHA-256 and records receipt.json. Keep originals on failure. The designated integrator alone records accepted revisions on GitHub after review. No automatic promotion or merge occurs.

## Backup

The asset drive is primary storage. Keep an independent encrypted backup. The optional backup.sh is a manual cold backup, never scheduled automatically. From /srv/fps-vault as root set RESTIC_REPOSITORY and RESTIC_PASSWORD_FILE for an existing independent target and run bash backup.sh during planned downtime. Restore both paths to an isolated test machine and verify a prior receipt before trusting the backup. Preserve GitHub and any remaining source archives separately.
END_FPS_ITEM
for script in *.sh; do bash -n "$script"; done
if [[ ${1:-} == --check ]]; then
  echo "Bundle extracted and shell syntax checked. No installation performed."
  exit 0
fi
if [[ ${1:-} == --inspect ]]; then
  [[ $# == 3 ]] || { echo "Usage: --inspect MOUNT UUID"; exit 1; }
  inspect=yes
  shift
else
  inspect=no
fi
[[ $# == 2 ]] || { echo "Pass the existing mount path and verified UUID"; exit 1; }
disk=$1
[[ $disk =~ ^/mnt/[a-zA-Z0-9_-]+$ ]] || { echo "Expected /mnt/NAME"; exit 1; }
for item in drive.sh setup.sh compose.yaml backup.sh README.md; do
  sed -i "s|/mnt/game-storage|$disk|g" "$item"
done
source ./drive.sh
check_disk "$2"
if [[ $inspect == yes ]]; then
  echo "Verified filesystem. Check existing uses before installing."
  if [[ -e $disk/fps-vault || -L $disk/fps-vault || -e /srv/fps-vault ]]; then
    echo "Existing installation path detected. Do not reinstall."
    exit 1
  fi
  exit 0
fi
test -d /srv
bash setup.sh /srv "$2"
cp README.md /srv/fps-vault/
cd /srv/fps-vault
docker compose ps
echo 'Pilot installed. Initial credentials in /srv/fps-vault/first-login.txt. Keep them private.'
