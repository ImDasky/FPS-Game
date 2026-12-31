#!/usr/bin/env bash
set -euo pipefail
umask 077
if [[ $EUID != 0 && ${1:-} != --check ]]; then echo 'Use sudo bash fps-debian.sh or bash fps-debian.sh --check'; exit 1; fi
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
cd "$stage"
cat > coordinator.py <<'END_FPS_ITEM'
"""Debian operator interface. Use a dedicated unprivileged account, never the vault admin."""
from pathlib import Path
import argparse
import json
import os
import sys
import subprocess
import tempfile
import team

def dispatch(root, dot, jobs, remote=team.REMOTE):
    team.label(dot)
    if not 1 <= len(jobs) <= 6 or len(set(jobs)) != len(jobs):
        raise ValueError('Provide one to six distinct authorized job IDs')
    for job in jobs:
        team.label(job)
    base = root / team.label(dot)
    base.mkdir(exist_ok=True, mode=0o700)
    if base.is_symlink():
        raise ValueError('Invalid team workspace')
    for job in jobs:
        try:
            path = team.claim(base,job,dot,remote)
        except (FileExistsError, subprocess.CalledProcessError):
            yield dict(job=job, state='STOP_CHECK_CLAIM')
        else:
            yield dict(dot=dot, job=job, state='RESERVED', input=str(path))

def status(root):
    for folder in sorted(root.glob('*/*')):
        if not folder.is_dir():
            continue
        receipt = folder/'receipt.json'
        state='CHECK_CLAIM'
        if receipt.is_file():
            state='RECEIPT_ON_DISK'
        elif (folder/'input').is_dir():
            state='AWAITING_REVIEW' if any((folder/'input').iterdir()) else 'RESERVED'
        yield dict(dot=folder.parent.name,job=folder.name,state=state)

def test():
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        team.git(path,'init','-q','--bare','test.git')
        remote=(path/'test.git').as_uri()
        root=path/'jobs'
        root.mkdir()
        jobs=['test-'+str(i) for i in range(6)]
        try:
            list(dispatch(root,'alpha',jobs+['overflow'],remote))
        except ValueError:
            pass
        else:
            raise AssertionError('Oversized batch accepted')
        run=list(dispatch(root,'alpha',jobs,remote))
        assert len(run)==6 and all(j['state']=='RESERVED' for j in run)
        duplicate=list(dispatch(root,'beta',[jobs[0]],remote))
        assert duplicate[0]['state']=='STOP_CHECK_CLAIM'
        for job in run:
            (Path(job['input'])/'fixture.txt').write_text(job['job'])
            result=team.publish(root/'alpha',job['job'],remote)
            assert result['state']=='REVIEW_PENDING'
        assert sum(j['state']=='RECEIPT_ON_DISK' for j in status(root))==6
        print('PASS: six receipts, duplicate refused, oversized batch refused')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='action',required=True)
    sub.add_parser('selftest')
    sub.add_parser('status')
    book=sub.add_parser('dispatch')
    book.add_argument('dot')
    book.add_argument('jobs',nargs='+')
    submit=sub.add_parser('publish')
    submit.add_argument('dot')
    submit.add_argument('job')
    args=cli.parse_args()
    if args.action=='selftest':
        test()
        sys.exit(0)
    if sys.platform!='linux' or os.geteuid()==0:
        sys.exit('Run on the Debian server as an unprivileged coordinator.')
    root=Path('/mnt/game-storage/fps-staging')
    if not root.parent.is_mount() or not root.is_dir() or root.is_symlink() or root.stat().st_uid!=os.geteuid():
        sys.exit('Check the asset mount and staging account first.')
    if args.action=='publish':
        print(json.dumps(team.publish(root/team.label(args.dot),args.job)))
    else:
        rows=status(root) if args.action=='status' else dispatch(root,args.dot,args.jobs)
        for row in rows:
            print(json.dumps(row),flush=True)
END_FPS_ITEM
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
cat > team.py <<'END_FPS_ITEM'
"""Debian transfer helper and Mac restore client for the private, dedicated FPS-Game-Assets repository."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import tempfile
import unicodedata

REMOTE = 'http://127.0.0.1:3310/fpsowner/FPS-Game-Assets.git'

def git(cwd, *args, skip=False):
    env = dict(os.environ, GIT_LFS_SKIP_SMUDGE='1' if skip else '0')
    return subprocess.run(['git', *args], cwd=cwd, env=env, check=True,
                          stdout=subprocess.PIPE, text=True).stdout.strip()

def label(value):
    if not re.fullmatch('[a-z0-9][a-z0-9_-]{0,90}', value):
        raise ValueError('Expected a lowercase assignment ID, letters, digits, _ or -')
    return value

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()

def inventory(root):
    result = {}
    names = set()
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Expected a payload folder')
    for folder, dirs, files in os.walk(root, onerror=lambda e: (_ for _ in ()).throw(e)):
        for name in dirs + files:
            path = Path(folder)/name
            relative = path.relative_to(root).as_posix()
            normalized = unicodedata.normalize('NFC', relative).casefold()
            if (name.startswith('.') or name.lower().endswith(('.pem','.key','.p12','.env','.pfx'))
                or any(ord(c)<32 or c in ':\\' for c in name)
                or path.is_symlink() or normalized in names):
                raise ValueError('Unsafe or ambiguous payload path: '+relative)
            names.add(normalized)
            if name in files:
                if not path.is_file() or path.stat().st_nlink != 1:
                    raise ValueError('Expected standalone regular file')
                result[relative] = digest(path)
    if not result:
        raise ValueError('No files to upload')
    return result

def claim(root, job, actor, remote=REMOTE):
    branch = 'jobs/'+label(job)
    label(actor)
    root = root/job
    root.mkdir(mode=0o700)
    repo = root/'control'
    git(root,'init','-q','-b',branch,'control')
    git(repo,'config','user.name',actor)
    git(repo,'config','user.email',actor+'@fps.invalid')
    git(repo,'lfs','install','--local')
    git(repo,'remote','add','origin',remote)
    (repo/'claim.json').write_text(json.dumps(dict(job=job, actor=actor, nonce=secrets.token_hex(16))))
    (repo/'.gitattributes').write_text('payload/** filter=lfs diff=lfs merge=lfs -text\n')
    git(repo,'add','claim.json','.gitattributes')
    git(repo,'commit','-qm','Reserve '+job)
    # Independent root commits cannot fast-forward an existing reservation.
    git(repo,'push','-q','origin','HEAD:refs/heads/'+branch)
    (root/'input').mkdir()
    return root/'input'

def verify(repo, job, commit):
    if git(repo,'rev-parse','HEAD') != commit:
        raise ValueError('Unexpected remote revision')
    git(repo,'lfs','install','--local')
    git(repo,'lfs','pull','--include=payload/**','--exclude=')
    git(repo,'lfs','fsck')
    actual = inventory(repo/'payload')
    if actual != json.loads((repo/'sha256.json').read_text()):
        raise ValueError('Remote payload failed digest verification')
    return dict(job=job, revision=commit, files=len(actual), state='REVIEW_PENDING')

def restore(root, job, commit, remote=REMOTE):
    if not re.fullmatch('[a-f0-9]{40}',commit):
        raise ValueError('Require a full Git revision')
    branch = 'jobs/'+label(job)
    git(root,'clone','-q','--no-checkout','--single-branch','--branch',branch,remote,job,skip=True)
    dest = root/job
    git(dest,'checkout','-q','--detach',commit,skip=True)
    return verify(dest,job,commit)

def publish(root, job, remote=REMOTE):
    loc = root/label(job)
    repo = loc/'control'
    branch = 'jobs/'+job
    if git(repo,'remote','get-url','--push','origin') != remote or git(repo,'branch','--show-current') != branch:
        raise ValueError('Unexpected remote or branch')
    head = git(repo,'rev-parse','HEAD')
    remote_head = git(repo,'ls-remote','origin','refs/heads/'+branch).split()[0]
    if not (repo/'sha256.json').exists():
        if head != remote_head or git(repo,'status','--porcelain'):
            raise ValueError('Inspect conflicting reservation')
        expected = inventory(loc/'input')
        shutil.copytree(loc/'input',repo/'payload',symlinks=True)
        if inventory(repo/'payload') != expected:
            raise ValueError('Input changed while copying')
        (repo/'sha256.json').write_text(json.dumps(expected,sort_keys=True))
        git(repo,'add','-f','--','sha256.json','payload')
        tracked = git(repo,'lfs','ls-files','-n').splitlines()
        if len(tracked) != len(expected):
            raise ValueError('Missing LFS pointer. Check for empty files.')
        git(repo,'commit','-qm','Submit '+job+' for review')
        head = git(repo,'rev-parse','HEAD')
    if not git(repo,'ls-tree','HEAD','sha256.json') or git(repo,'status','--porcelain'):
        raise ValueError('Incomplete local submission, inspect before retry')
    git(repo,'push','-q','origin','HEAD:refs/heads/'+branch)
    with tempfile.TemporaryDirectory() as check:
        receipt = restore(Path(check),job,head,remote)
    (loc/'receipt.json').write_text(json.dumps(receipt,indent=2))
    return receipt

def demo(root,remote):
    prefix='probe-'+secrets.token_hex(5)
    def worker(i):
        job=prefix+'-'+str(i)
        target=claim(root,job,'pilot-'+str(i),remote)
        (target/'sample.bin').write_bytes(os.urandom(65536))
        return publish(root,job,remote)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        return list(pool.map(worker,range(1,7)))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    cmd=parser.add_subparsers(dest='command',required=True)
    for name,params in {'claim':['job','actor'],'publish':['job'],'restore':['job','commit'],'probe':[],'selftest':[]}.items():
        sub=cmd.add_parser(name)
        for param in params:
            sub.add_argument(param)
    args=parser.parse_args()
    root=Path.cwd()
    if args.command=='selftest':
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            git(root,'init','-q','--bare','remote.git')
            remote=(root/'remote.git').as_uri()
            results=demo(root,remote)
            other=root/'duplicate'
            other.mkdir()
            try:
                claim(other,results[0]['job'],'contender',remote)
            except subprocess.CalledProcessError as err:
                if err.cmd[1]!='push' or (other/results[0]['job']/'input').exists():
                    raise
            else:
                raise RuntimeError('Duplicate accepted')
            print('PASS: six isolated LFS restores and duplicate blocked')
    elif args.command=='probe':
        print(json.dumps(demo(root,REMOTE),indent=2))
    elif args.command=='claim':
        print(claim(root,args.job,args.actor))
    elif args.command=='publish':
        print(json.dumps(publish(root,args.job),indent=2))
    else:
        print(json.dumps(restore(root,args.job,args.commit),indent=2))
END_FPS_ITEM
cat > compose.yaml <<'END_FPS_ITEM'
name: fps-vault
services:
  database:
    image: ${DB_IMAGE:?run setup first}
    restart: unless-stopped
    logging:
      driver: local
      options:
        max-size: "10m"
        max-file: "3"
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD:?}
      POSTGRES_DB: gitea
    volumes:
      - ./postgres:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d gitea -h 127.0.0.1"]
      interval: 5s
      retries: 24
      timeout: 4s
  vault:
    image: ${VAULT_IMAGE:?run setup first}
    restart: unless-stopped
    logging:
      driver: local
      options:
        max-size: "10m"
        max-file: "3"
    depends_on:
      database:
        condition: service_healthy
    ports:
      - "127.0.0.1:3310:3000"
    volumes:
      - type: bind
        source: /mnt/game-storage/fps-vault/data
        target: /var/lib/gitea
        bind:
          create_host_path: false
      - ./config:/etc/gitea
    environment:
      GITEA__database__DB_TYPE: postgres
      GITEA__database__HOST: database:5432
      GITEA__database__NAME: gitea
      GITEA__database__USER: vault
      GITEA__database__PASSWD: ${APP_PASSWORD:?}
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
END_FPS_ITEM
cat > queue.sql <<'END_FPS_ITEM'
BEGIN;
DO $$ BEGIN
  EXECUTE format('REVOKE ALL ON DATABASE %I FROM PUBLIC', current_database());
END $$;
CREATE TABLE control (id boolean PRIMARY KEY CHECK (id), paused boolean NOT NULL);
INSERT INTO control VALUES (true,true);
CREATE TABLE tasks (
  asset text PRIMARY KEY, lane text NOT NULL, state text NOT NULL,
  owner_id text, lease_id uuid UNIQUE, expires timestamptz,
  CHECK ((state='CLAIMED') = (lease_id IS NOT NULL)),
  CHECK ((owner_id IS NULL) = (lease_id IS NULL)),
  CHECK ((expires IS NULL) = (lease_id IS NULL))
);
CREATE TABLE events (
  occurred timestamptz NOT NULL DEFAULT clock_timestamp(), asset text NOT NULL,
  actor text NOT NULL, lease_id uuid NOT NULL, action text NOT NULL
);
-- Internal operator interface. Workers must never receive database credentials.
CREATE FUNCTION take_job(actor text, department text) RETURNS SETOF tasks LANGUAGE plpgsql AS $$
DECLARE job tasks;
BEGIN
  IF actor IS NULL OR btrim(actor)='' THEN RAISE EXCEPTION 'Missing worker'; END IF;
  IF (SELECT paused FROM control WHERE id FOR SHARE) IS DISTINCT FROM false THEN RETURN; END IF;
  SELECT * INTO job FROM tasks WHERE state='READY' AND lane=department
    ORDER BY asset LIMIT 1 FOR UPDATE SKIP LOCKED;
  IF NOT FOUND THEN RETURN; END IF;
  UPDATE tasks SET state='CLAIMED', owner_id=actor, lease_id=gen_random_uuid(),
    expires=clock_timestamp()+interval '30 minutes' WHERE asset=job.asset RETURNING * INTO job;
  INSERT INTO events(asset,actor,lease_id,action) VALUES(job.asset,actor,job.lease_id,'CLAIM');
  RETURN NEXT job;
END;
$$;
CREATE FUNCTION heartbeat(worker text, ticket uuid) RETURNS boolean LANGUAGE sql AS $$
  WITH changed AS (
    UPDATE tasks SET expires=clock_timestamp()+interval '30 minutes'
      WHERE owner_id=worker AND lease_id=ticket AND state='CLAIMED' AND expires>clock_timestamp()
      RETURNING asset
  ) SELECT EXISTS (SELECT FROM changed);
$$;
-- Expiry requires human recovery, never silently reassign an artist's work.
CREATE VIEW needs_recovery AS SELECT * FROM tasks WHERE state='CLAIMED' AND expires<=now();
COMMIT;
END_FPS_ITEM
cat > verify-queue.sh <<'END_FPS_ITEM'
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
END_FPS_ITEM
cat > backup.sh <<'END_FPS_ITEM'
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
END_FPS_ITEM
cat > roundtrip.sh <<'END_FPS_ITEM'
#!/usr/bin/env bash
# Use a dedicated empty test repository. Never use a production remote.
set -euo pipefail
umask 077
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
if [[ ${1:-} == --local ]]; then
  git init -q --bare -b main remote.git
  remote="file://$scratch/remote.git"
else
  remote=http://127.0.0.1:3310/fpsowner/fps-lfs-probe.git
fi
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
unset GIT_LFS_SKIP_SMUDGE
git init -q -b main upload
cd upload
git config user.name "FPS storage test"
git config user.email "probe@localhost.invalid"
git lfs install --local
git remote add origin "$remote"
git lfs track '*.blend'
head -c 1048576 /dev/urandom > probe.blend
sha256sum probe.blend > ../digest
git add .gitattributes probe.blend
git commit -qm 'Verify synthetic LFS transfer'
git show HEAD:probe.blend | grep -Fx "oid sha256:$(cut -d ' ' -f1 ../digest)"
git push origin HEAD:refs/heads/main
cd ..
GIT_LFS_SKIP_SMUDGE=1 git clone -q --branch main "$remote" restore
cd restore
git lfs install --local
git lfs pull
git lfs fsck
sha256sum -c ../digest
echo "Verified synthetic LFS object in a separate checkout."
END_FPS_ITEM
cat > README.md <<'END_FPS_ITEM'
# Map 001 storage and six-worker pilot

Use only the private infrastructure branch. No change to production, its planner, existing LFS remotes, or art holds. The packaged database seed is a historical fixture from the original infrastructure branch point. Production advanced since then. Never open this snapshot for live dispatch.

## Storage

Use a trusted Debian host with local rootful Docker 28+, Compose, Python 3, curl, OpenSSL, Git and git-lfs. Confirm the drive and inventory any existing files first. Mount the intended Linux filesystem persistently by UUID at /mnt/game-storage. Check findmnt -M /mnt/game-storage. Do not format a drive to run this pilot. The installer requires a separate, root-owned mount without group or other write permission, a matching UUID and at least 100 GiB free. It creates a new fps-vault folder only. System files and PostgreSQL stay on /srv/fps-vault with an 80 GiB free preflight. If a prior pilot exists, stop and plan migration. Do not delete it.

The infra/releases/fps-debian.sh bundle is generated by python3 infra/fps-vault/bundle.py. Verify the downloaded digest and review it before running. Run bash fps-debian.sh --check first, then sudo bash fps-debian.sh YOUR_VERIFIED_FILESYSTEM_UUID. Images are resolved to digests on install. Setup runs a disposable 60-client SQL exercise. This is independent of file transfers. Inspect local logs privately if setup stops. Never paste credentials or .env. The admin login is fpsowner. Get the initial password locally with sudo cat /srv/fps-vault/first-login.txt and remove the file after changing the password.

The bind mount forbids automatic creation of missing host folders. The UUID is checked during install and backup, not continuously. Stop Compose before unmounting. If the drive is missing or wrong, do not restart until verified. Check df -h /srv /mnt/game-storage regularly. No automatic disk formatting, public port forwarding or data migration.

## Debian is the coordinator

Gitea, PostgreSQL, batch reservations, staging, publication, and fresh verification all run on Debian. The Mac is optional. The operator commands below manage files and reservations. Dots launch their own authorized specialists in supported runtimes. This pilot provides no autonomous cloud connection, worker launch API, public listener or credential sharing.

From a trusted computer, use a local SSH tunnel to the Debian host for Gitea administration. On the Mac use ssh -N -L 127.0.0.1:3310:127.0.0.1:3310 user@10.0.0.200. Open http://127.0.0.1:3310/ and initialize the private fpsowner/FPS-Game-Assets repository with a README on main. Protect main and prohibit deletion and force pushes to jobs/**. Use a separate non-admin Gitea account scoped to that repository for the Debian coordinator. Use individual read-only credentials for reviewers. Never give agents the admin login or SSH access to the host.

After setup and verification of the mounted drive, provision a new non-login local coordinator account once. These commands assume no existing fpscoord account or staging area. Check first. Use the ordinary Debian operator account for sudo, not inside an agent task.

    sudo adduser --system --group --home /var/lib/fpscoord fpscoord
    sudo install -d -o root -g root -m 755 /opt/fps-coordinator
    sudo install -m 644 /srv/fps-vault/{team,coordinator}.py /opt/fps-coordinator/
    sudo bash -ec 'cd /srv/fps-vault; source ./drive.sh; check_disk "$(cat disk.uuid)"; mkdir -m 700 /mnt/game-storage/fps-staging; chown fpscoord:fpscoord /mnt/game-storage/fps-staging'
    sudo -Hu fpscoord bash
    cd /opt/fps-coordinator
    git config --global credential.helper 'cache --timeout=3600'
    git ls-remote http://127.0.0.1:3310/fpsowner/FPS-Game-Assets.git
    python3 coordinator.py selftest
    mkdir /mnt/game-storage/fps-staging/probes
    (cd /mnt/game-storage/fps-staging/probes && python3 /opt/fps-coordinator/team.py probe)

Use a repository-scoped token at the password prompt only. The offline selftest deliberately rejects a competing push. The live probe writes six small test branches to Gitea. Verify the receipts, then verify the same probe from the independent backup before authorizing production.

## Operating a batch

Run commands from /opt/fps-coordinator on Debian under fpscoord. Keep tasks authorized, globally named and dependency-ready. The example IDs below are synthetic. Replace them with approved IDs only after the end-to-end test. Git reservations are authoritative for this pilot. The historical SQL queue is deliberately not used for dispatch.

    python3 coordinator.py dispatch dot01 test-a-r1 test-b-r1 test-c-r1 test-d-r1 test-e-r1 test-f-r1
    python3 coordinator.py status
    python3 coordinator.py publish dot01 test-a-r1

Dispatch takes one to six unique lowercase job IDs per batch. Reuse the exact same asset/revision ID across Dots, never silently suffix a rejected job. Only RESERVED entries may be assigned. Failed claims need manual review. The repository rejects conflicting unrelated branch roots. No force push, reassignment, auto-approval or auto-release. The batch size is not a global runtime limit. Git access is cooperative among trusted coordinators. Keep a single operator during this pilot.

Give each authorized specialist one brief, source pins, scope and acceptance tests. Start only as many as the runtime permits. Preserve production claims, holds and independent reviews. Have each specialist write only to a separate local output folder. For this pilot the operator transfers reviewed folders to the corresponding empty Debian input directories. Do not expose staging as a shared writable network drive. Do not include hidden files, secrets, links, empty files or unlicensed content. No direct cloud upload has been configured. Before publishing, verify every source, dependency and its handoff. A nonempty folder in status is not proof of completion.

For example an operator can copy an approved folder from the Mac to a new private directory in their Debian home using scp, then from that Debian account run the following once after inspecting the source and confirming the destination is the reserved empty directory. Never run a script from the uploaded folder.

    sudo -u fpscoord test -d /mnt/game-storage/fps-staging/dot01/test-a-r1/input
    tar -C ~/test-a-r1 -cf - . | sudo -u fpscoord tar --no-same-owner --keep-old-files -C /mnt/game-storage/fps-staging/dot01/test-a-r1/input -xf -

Publish one completed job at a time. The coordinator commits LFS pointers, pushes the job branch and verifies file digests in a fresh checkout. Keep all originals. A receipt means review pending only. Only the integration owner may update the live game project. Budget for staging, copies and verification. Keep staging backed up separately until the verified delivery and restoration are complete.

## Optional Mac retrieval

Use the owner's SSH tunnel above, Git LFS, Python 3 and the private team.py helper. On macOS with Homebrew, install git-lfs and python if missing, then run git lfs install. Authenticate to Gitea with a personal read-only token using the macOS credential helper. Keep tokens out of commands. From a fresh local directory run python3 ~/Downloads/team.py restore JOB FULL_COMMIT with the exact job and revision in the approved receipt. Open JOB/payload in Finder. A local Dot requires separate local computer authorization. The server works even when the Mac is off.

## Backup and recovery

Use an independent encrypted Restic destination and retain the recovery key separately. From /srv/fps-vault as root set RESTIC_REPOSITORY and RESTIC_PASSWORD_FILE outside both installations. Run bash backup.sh during an agreed outage. Both services stop while copying both storage paths. Restore into an isolated test host with equivalent mount paths, verify the UUID configuration, start the pinned images and repeat restore for an earlier probe receipt. GitHub history, Library archives and unsubmitted files need separate preservation. Keep production paused until testing, restore, migration review and authorization are complete.
END_FPS_ITEM
cat > seed.sql <<'END_FPS_ITEM'
BEGIN;
LOCK TABLE control, tasks IN EXCLUSIVE MODE;
DO $$ BEGIN IF EXISTS (SELECT FROM tasks) OR NOT EXISTS (SELECT FROM control WHERE paused) THEN RAISE EXCEPTION 'Requires empty paused queue'; END IF; END $$;
COPY tasks(asset,lane,state) FROM STDIN;
A-ADDITIONAL_MODULE-001	01	BACKLOG
A-ADDITIONAL_MODULE-002	01	BACKLOG
A-ADDITIONAL_MODULE-003	01	BACKLOG
A-ADDITIONAL_MODULE-004	01	BACKLOG
A-ARCHITECTURAL_TRANSITION-001	01	BACKLOG
A-ARCHITECTURAL_TRANSITION-002	01	BACKLOG
A-ARCHITECTURAL_TRIM-001	01	VALIDATING
A-ARCHITECTURAL_TRIM-002	01	VALIDATING
A-ARCHITECTURAL_TRIM-003	01	BACKLOG
A-ARCHITECTURAL_TRIM-004	01	BACKLOG
A-ARCHITECTURAL_TRIM-005	01	BACKLOG
A-ARCHITECTURAL_TRIM-006	01	BACKLOG
A-BALCONY-001	01	REVISION_REQUIRED
A-BALCONY-002	01	VALIDATING
A-BALCONY-003	01	BACKLOG
A-BALCONY-004	01	BACKLOG
A-BALCONY-005	01	BACKLOG
A-BALCONY-006	01	BACKLOG
A-CEILING-001	01	REVISION_REQUIRED
A-CEILING-002	01	VALIDATING
A-CEILING-003	01	BACKLOG
A-CEILING-004	01	BACKLOG
A-COLUMN_BEAM-001	01	BACKLOG
A-COLUMN_BEAM-002	01	BACKLOG
A-COLUMN_BEAM-003	01	BACKLOG
A-COLUMN_BEAM-004	01	BACKLOG
A-COLUMN_BEAM-005	01	BACKLOG
A-COLUMN_BEAM-006	01	BACKLOG
A-CORNER-001	01	REVISION_REQUIRED
A-CORNER-002	01	VALIDATING
A-CORNER-003	01	REVISION_REQUIRED
A-CORNER-004	01	REVISION_REQUIRED
A-CORNER-005	01	READY
A-CORNER-006	01	BACKLOG
A-DOOR-001	01	BACKLOG
A-DOOR-002	01	BACKLOG
A-DOOR-003	01	BACKLOG
A-DOOR-004	01	BACKLOG
A-DOOR-005	01	BACKLOG
A-DOOR-006	01	BACKLOG
A-DOOR-007	01	BACKLOG
A-DOOR-008	01	BACKLOG
A-DOOR_FRAME-001	01	REVISION_REQUIRED
A-DOOR_FRAME-002	01	VALIDATING
A-DOOR_FRAME-003	01	BACKLOG
A-DOOR_FRAME-004	01	BACKLOG
A-DOOR_FRAME-005	01	BACKLOG
A-DOOR_FRAME-006	01	BACKLOG
A-FLOOR-001	01	BACKLOG
A-FLOOR-002	01	BACKLOG
A-FLOOR-003	01	BACKLOG
A-FLOOR-004	01	BACKLOG
A-FLOOR-005	01	BACKLOG
A-FLOOR-006	01	BACKLOG
A-FND-001	01	REVISION_REQUIRED
A-FND-002	01	BACKLOG
A-FND-003	01	BACKLOG
A-FND-004	01	BACKLOG
A-INT-001	01	REVISION_REQUIRED
A-INT-002	01	REVISION_REQUIRED
A-INT-003	01	VALIDATING
A-INT-004	01	VALIDATING
A-INT-005	01	VALIDATING
A-INT-006	01	REVISION_REQUIRED
A-INT-007	01	REVISION_REQUIRED
A-INT-008	01	READY
A-LANDMARK_BUILDING-001	01	BACKLOG
A-LANDMARK_BUILDING-002	01	BACKLOG
A-LANDMARK_BUILDING-003	01	BACKLOG
A-LANDMARK_BUILDING-004	01	BACKLOG
A-LANDMARK_BUILDING-005	01	BACKLOG
A-LANDMARK_BUILDING-006	01	BACKLOG
A-ROOF-001	01	REVISION_REQUIRED
A-ROOF-002	01	VALIDATING
A-ROOF-003	01	BACKLOG
A-ROOF-004	01	BACKLOG
A-ROOF-005	01	BACKLOG
A-ROOF-006	01	BACKLOG
A-ROOF-007	01	BACKLOG
A-ROOF-008	01	BACKLOG
A-STAIR_LANDING-001	01	REVIEW_PENDING
A-STAIR_LANDING-002	01	BACKLOG
A-STAIR_LANDING-003	01	BACKLOG
A-STAIR_LANDING-004	01	BACKLOG
A-STAIR_LANDING-005	01	BACKLOG
A-STAIR_LANDING-006	01	BACKLOG
A-STOREFRONT-001	01	BACKLOG
A-STOREFRONT-002	01	BACKLOG
A-STOREFRONT-003	01	BACKLOG
A-STOREFRONT-004	01	BACKLOG
A-STOREFRONT-005	01	BACKLOG
A-STOREFRONT-006	01	BACKLOG
A-STOREFRONT-007	01	BACKLOG
A-STOREFRONT-008	01	BACKLOG
A-WALL-001	01	REVISION_REQUIRED
A-WALL-002	01	REVISION_REQUIRED
A-WALL-003	01	REVISION_REQUIRED
A-WALL-004	01	BLOCKED
A-WALL-005	01	VALIDATING
A-WALL-006	01	VALIDATING
A-WALL-007	01	VALIDATING
A-WALL-008	01	VALIDATING
A-WALL-009	01	REVISION_REQUIRED
A-WALL-010	01	REVISION_REQUIRED
A-WALL-011	01	REVISION_REQUIRED
A-WALL-012	01	BACKLOG
A-WINDOW_FRAME-001	01	VALIDATING
A-WINDOW_FRAME-002	01	IN_PROGRESS
A-WINDOW_FRAME-003	01	REVIEW_PENDING
A-WINDOW_FRAME-004	01	REVISION_REQUIRED
A-WINDOW_FRAME-005	01	BACKLOG
A-WINDOW_FRAME-006	01	BACKLOG
A-WINDOW_FRAME-007	01	BACKLOG
A-WINDOW_FRAME-008	01	BACKLOG
A-WINDOW_GLASS_SHUTTER-001	01	BACKLOG
A-WINDOW_GLASS_SHUTTER-002	01	BACKLOG
A-WINDOW_GLASS_SHUTTER-003	01	BACKLOG
A-WINDOW_GLASS_SHUTTER-004	01	BACKLOG
A-WINDOW_GLASS_SHUTTER-005	01	BACKLOG
A-WINDOW_GLASS_SHUTTER-006	01	BACKLOG
B-AC_UNIT-001	02	BACKLOG
B-AC_UNIT-002	02	BACKLOG
B-AC_UNIT-003	02	BACKLOG
B-AC_UNIT-004	02	BACKLOG
B-AWNING-001	02	REVIEW_PENDING
B-AWNING-002	02	REVIEW_PENDING
B-AWNING-003	02	BACKLOG
B-AWNING-004	02	BACKLOG
B-BENCH-001	02	REVIEW_PENDING
B-BENCH-002	02	REVIEW_PENDING
B-BENCH-003	02	VALIDATING
B-BENCH-004	02	VALIDATING
B-BOLLARD-001	02	REVISION_REQUIRED
B-BOLLARD-002	02	BACKLOG
B-BOLLARD-003	02	BACKLOG
B-BOLLARD-004	02	BACKLOG
B-BUS_SHELTER-001	02	BACKLOG
B-BUS_SHELTER-002	02	BACKLOG
B-CIVILIAN_VEHICLE-001	02	BACKLOG
B-CIVILIAN_VEHICLE-002	02	BACKLOG
B-CIVILIAN_VEHICLE-003	02	BACKLOG
B-CIVILIAN_VEHICLE-004	02	BACKLOG
B-CIVILIAN_VEHICLE-005	02	BACKLOG
B-CIVILIAN_VEHICLE-006	02	BACKLOG
B-CIVILIAN_VEHICLE-007	02	BACKLOG
B-CIVILIAN_VEHICLE-008	02	BACKLOG
B-ELECTRICAL_BOX-001	02	BACKLOG
B-ELECTRICAL_BOX-002	02	BACKLOG
B-ELECTRICAL_BOX-003	02	BACKLOG
B-ELECTRICAL_BOX-004	02	BACKLOG
B-FIRE_HYDRANT-001	02	BACKLOG
B-FIRE_HYDRANT-002	02	BACKLOG
B-MAILBOX-001	02	REVISION_REQUIRED
B-MAILBOX-002	02	BACKLOG
B-MAILBOX-003	02	BACKLOG
B-MARKET_STALL-001	02	BACKLOG
B-MARKET_STALL-002	02	BACKLOG
B-MARKET_STALL-003	02	BACKLOG
B-MARKET_STALL-004	02	BACKLOG
B-OUTDOOR_TABLE_CHAIR-001	02	BACKLOG
B-OUTDOOR_TABLE_CHAIR-002	02	BACKLOG
B-OUTDOOR_TABLE_CHAIR-003	02	BACKLOG
B-OUTDOOR_TABLE_CHAIR-004	02	BACKLOG
B-OUTDOOR_TABLE_CHAIR-005	02	BACKLOG
B-OUTDOOR_TABLE_CHAIR-006	02	BACKLOG
B-PLANTER-001	02	REVIEW_PENDING
B-PLANTER-002	02	VALIDATING
B-PLANTER-003	02	VALIDATING
B-PLANTER-004	02	BACKLOG
B-PLANTER-005	02	BACKLOG
B-PUBLIC_SCULPTURE-001	02	BACKLOG
B-PUBLIC_SCULPTURE-002	02	BACKLOG
B-SHOPPING_CART_BICYCLE-001	02	BACKLOG
B-SHOPPING_CART_BICYCLE-002	02	BACKLOG
B-SHOPPING_CART_BICYCLE-003	02	BACKLOG
B-SHOPPING_CART_BICYCLE-004	02	BACKLOG
B-STREETLIGHT-001	02	REVISION_REQUIRED
B-STREETLIGHT-002	02	REVIEW_PENDING
B-STREETLIGHT-003	02	READY
B-STREETLIGHT-004	02	BACKLOG
B-STREETLIGHT-005	02	BACKLOG
B-STREET_SIGN-001	02	READY
B-STREET_SIGN-002	02	BACKLOG
B-STREET_SIGN-003	02	BACKLOG
B-STREET_SIGN-004	02	BACKLOG
B-STREET_SIGN-005	02	BACKLOG
B-STREET_SIGN-006	02	BACKLOG
B-STREET_SIGN-007	02	BACKLOG
B-STREET_SIGN-008	02	BACKLOG
B-STREET_SIGN-009	02	BACKLOG
B-STREET_SIGN-010	02	BACKLOG
B-TRAFFIC_LIGHT-001	02	REVISION_REQUIRED
B-TRAFFIC_LIGHT-002	02	BACKLOG
B-TRAFFIC_LIGHT-003	02	BACKLOG
B-TRAFFIC_LIGHT-004	02	BACKLOG
B-TRASH_CAN_DUMPSTER-001	02	REVISION_REQUIRED
B-TRASH_CAN_DUMPSTER-002	02	VALIDATING
B-TRASH_CAN_DUMPSTER-003	02	REVISION_REQUIRED
B-TRASH_CAN_DUMPSTER-004	02	REVIEW_PENDING
B-TRASH_CAN_DUMPSTER-005	02	READY
B-TRASH_CAN_DUMPSTER-006	02	READY
B-UTILITY_POLE-001	02	BACKLOG
B-UTILITY_POLE-002	02	BACKLOG
B-UTILITY_POLE-003	02	BACKLOG
B-UTILITY_POLE-004	02	BACKLOG
C-BATHROOM_FIXTURE-001	02	REVIEW_PENDING
C-BATHROOM_FIXTURE-002	02	BACKLOG
C-BATHROOM_FIXTURE-003	02	BACKLOG
C-BATHROOM_FIXTURE-004	02	BACKLOG
C-BATHROOM_FIXTURE-005	02	BACKLOG
C-BED_MATTRESS-001	02	VALIDATING
C-BED_MATTRESS-002	02	BACKLOG
C-BED_MATTRESS-003	02	BACKLOG
C-BED_MATTRESS-004	02	BACKLOG
C-BOOK_MAGAZINE-001	02	REVISION_REQUIRED
C-BOOK_MAGAZINE-002	02	BACKLOG
C-BOOK_MAGAZINE-003	02	BACKLOG
C-BOOK_MAGAZINE-004	02	BACKLOG
C-BOX_CONTAINER-001	02	VALIDATING
C-BOX_CONTAINER-002	02	BACKLOG
C-BOX_CONTAINER-003	02	BACKLOG
C-BOX_CONTAINER-004	02	BACKLOG
C-BOX_CONTAINER-005	02	BACKLOG
C-BOX_CONTAINER-006	02	BACKLOG
C-CABINET_WARDROBE-001	02	BLOCKED
C-CABINET_WARDROBE-002	02	VALIDATING
C-CABINET_WARDROBE-003	02	BACKLOG
C-CABINET_WARDROBE-004	02	BACKLOG
C-CABINET_WARDROBE-005	02	BACKLOG
C-CABINET_WARDROBE-006	02	BACKLOG
C-CHAIR-001	02	REVIEW_PENDING
C-CHAIR-002	02	VALIDATING
C-CHAIR-003	02	VALIDATING
C-CHAIR-004	02	VALIDATING
C-CHAIR-005	02	REVISION_REQUIRED
C-CHAIR-006	02	BACKLOG
C-COMPUTER_ELECTRONICS-001	02	BACKLOG
C-COMPUTER_ELECTRONICS-002	02	BACKLOG
C-COMPUTER_ELECTRONICS-003	02	BACKLOG
C-COMPUTER_ELECTRONICS-004	02	BACKLOG
C-CURTAIN_BLIND-001	02	BACKLOG
C-CURTAIN_BLIND-002	02	BACKLOG
C-CURTAIN_BLIND-003	02	BACKLOG
C-CURTAIN_BLIND-004	02	BACKLOG
C-KITCHEN_APPLIANCE-001	02	BACKLOG
C-KITCHEN_APPLIANCE-002	02	BACKLOG
C-KITCHEN_APPLIANCE-003	02	BACKLOG
C-KITCHEN_APPLIANCE-004	02	BACKLOG
C-KITCHEN_APPLIANCE-005	02	BACKLOG
C-KITCHEN_APPLIANCE-006	02	BACKLOG
C-KITCHEN_COUNTER-001	02	BACKLOG
C-KITCHEN_COUNTER-002	02	BACKLOG
C-KITCHEN_COUNTER-003	02	BACKLOG
C-KITCHEN_COUNTER-004	02	BACKLOG
C-LAMP_FIXTURE-001	02	BACKLOG
C-LAMP_FIXTURE-002	02	BACKLOG
C-LAMP_FIXTURE-003	02	BACKLOG
C-LAMP_FIXTURE-004	02	BACKLOG
C-LAMP_FIXTURE-005	02	BACKLOG
C-LAMP_FIXTURE-006	02	BACKLOG
C-MIRROR_CLOCK-001	02	VALIDATING
C-MIRROR_CLOCK-002	02	BACKLOG
C-MIRROR_CLOCK-003	02	BACKLOG
C-MIRROR_CLOCK-004	02	BACKLOG
C-PICTURE_ART-001	02	BACKLOG
C-PICTURE_ART-002	02	BACKLOG
C-PICTURE_ART-003	02	BACKLOG
C-PICTURE_ART-004	02	BACKLOG
C-PICTURE_ART-005	02	BACKLOG
C-PLATE_CUP_BOTTLE-001	02	REVIEW_PENDING
C-PLATE_CUP_BOTTLE-002	02	BACKLOG
C-PLATE_CUP_BOTTLE-003	02	BACKLOG
C-PLATE_CUP_BOTTLE-004	02	BACKLOG
C-PLATE_CUP_BOTTLE-005	02	BACKLOG
C-PLATE_CUP_BOTTLE-006	02	BACKLOG
C-RUG_CARPET-001	02	BACKLOG
C-RUG_CARPET-002	02	BACKLOG
C-RUG_CARPET-003	02	BACKLOG
C-RUG_CARPET-004	02	BACKLOG
C-SHELVING-001	02	VALIDATING
C-SHELVING-002	02	VALIDATING
C-SHELVING-003	02	BACKLOG
C-SHELVING-004	02	BACKLOG
C-SHELVING-005	02	BACKLOG
C-SOFA-001	02	REVIEW_PENDING
C-SOFA-002	02	BACKLOG
C-SOFA-003	02	BACKLOG
C-SOFA-004	02	BACKLOG
C-SOFA-005	02	BACKLOG
C-TABLE-001	02	REVIEW_PENDING
C-TABLE-002	02	REVIEW_PENDING
C-TABLE-003	02	VALIDATING
C-TABLE-004	02	VALIDATING
C-TABLE-005	02	VALIDATING
C-TABLE-006	02	REVISION_REQUIRED
C-TV_MONITOR-001	02	BACKLOG
C-TV_MONITOR-002	02	BACKLOG
C-TV_MONITOR-003	02	BACKLOG
C-TV_MONITOR-004	02	BACKLOG
D-CONCRETE_BARRIER-001	05	IN_PROGRESS
D-CONCRETE_BARRIER-002	05	BACKLOG
D-CONCRETE_BARRIER-003	05	BACKLOG
D-CONCRETE_BARRIER-004	05	BACKLOG
D-CONCRETE_BARRIER-005	05	BACKLOG
D-CURB-001	05	REVIEW_PENDING
D-CURB-002	05	REVIEW_PENDING
D-CURB-003	05	VALIDATING
D-CURB-004	05	REVISION_REQUIRED
D-CURB-005	05	VALIDATING
D-CURB-006	05	VALIDATING
D-GATE-001	05	REVISION_REQUIRED
D-GATE-002	05	BACKLOG
D-GATE-003	05	BACKLOG
D-GATE-004	05	BACKLOG
D-GRATE-001	05	REVIEW_PENDING
D-GRATE-002	05	REVISION_REQUIRED
D-GRATE-003	05	BACKLOG
D-INTERSECTION-001	05	REVISION_REQUIRED
D-INTERSECTION-002	05	REVISION_REQUIRED
D-INTERSECTION-003	05	REVISION_REQUIRED
D-INTERSECTION-004	05	READY
D-MANHOLE_COVER-001	05	REVISION_REQUIRED
D-MANHOLE_COVER-002	05	BACKLOG
D-METAL_FENCE-001	05	VALIDATING
D-METAL_FENCE-002	05	VALIDATING
D-METAL_FENCE-003	05	REVISION_REQUIRED
D-METAL_FENCE-004	05	BACKLOG
D-METAL_FENCE-005	05	BACKLOG
D-METAL_FENCE-006	05	BACKLOG
D-PIPE_CONDUIT-001	05	REVISION_REQUIRED
D-PIPE_CONDUIT-002	05	VALIDATING
D-PIPE_CONDUIT-003	05	BACKLOG
D-PIPE_CONDUIT-004	05	BACKLOG
D-PIPE_CONDUIT-005	05	BACKLOG
D-PIPE_CONDUIT-006	05	BACKLOG
D-RAIL-001	05	REVISION_REQUIRED
D-RAIL-002	05	REVISION_REQUIRED
D-RAIL-003	05	REVIEW_PENDING
D-RAIL-004	05	READY
D-ROAD-001	05	REVIEW_PENDING
D-ROAD-002	05	REVIEW_PENDING
D-ROAD-003	05	REVISION_REQUIRED
D-ROAD-004	05	REVISION_REQUIRED
D-ROAD-005	05	REVISION_REQUIRED
D-ROAD_CURVE-001	05	VALIDATING
D-ROAD_CURVE-002	05	READY
D-ROAD_CURVE-003	05	REVISION_REQUIRED
D-ROAD_CURVE-004	05	READY
D-SIDEWALK-001	05	REVIEW_PENDING
D-SIDEWALK-002	05	REVISION_REQUIRED
D-SIDEWALK-003	05	REVIEW_PENDING
D-SIDEWALK-004	05	REVIEW_PENDING
D-SIDEWALK-005	05	VALIDATING
D-SIDEWALK-006	05	VALIDATING
E-BROKEN_DOOR-001	04	BACKLOG
E-BROKEN_DOOR-002	04	BACKLOG
E-BROKEN_DOOR-003	04	BACKLOG
E-BROKEN_DOOR-004	04	BACKLOG
E-BROKEN_WINDOW-001	04	BACKLOG
E-BROKEN_WINDOW-002	04	BACKLOG
E-BROKEN_WINDOW-003	04	BACKLOG
E-BROKEN_WINDOW-004	04	BACKLOG
E-BROKEN_WINDOW-005	04	BACKLOG
E-BROKEN_WINDOW-006	04	BACKLOG
E-COLLAPSED_BUILDING_SECTION-001	04	BACKLOG
E-COLLAPSED_BUILDING_SECTION-002	04	BACKLOG
E-COLLAPSED_BUILDING_SECTION-003	04	BACKLOG
E-COLLAPSED_BUILDING_SECTION-004	04	BACKLOG
E-COLLAPSED_BUILDING_SECTION-005	04	BACKLOG
E-COLLAPSED_BUILDING_SECTION-006	04	BACKLOG
E-DESTROYED_CIVILIAN_VEHICLE-001	04	BACKLOG
E-DESTROYED_CIVILIAN_VEHICLE-002	04	BACKLOG
E-DESTROYED_CIVILIAN_VEHICLE-003	04	BACKLOG
E-DESTROYED_CIVILIAN_VEHICLE-004	04	BACKLOG
E-DESTROYED_CIVILIAN_VEHICLE-005	04	BACKLOG
E-DESTROYED_CIVILIAN_VEHICLE-006	04	BACKLOG
E-DESTROYED_COLUMN-001	04	BACKLOG
E-DESTROYED_COLUMN-002	04	BACKLOG
E-DESTROYED_COLUMN-003	04	BACKLOG
E-DESTROYED_COLUMN-004	04	BACKLOG
E-DESTROYED_FLOOR-001	04	BACKLOG
E-DESTROYED_FLOOR-002	04	BACKLOG
E-DESTROYED_FLOOR-003	04	BACKLOG
E-DESTROYED_FLOOR-004	04	BACKLOG
E-DESTROYED_FLOOR-005	04	BACKLOG
E-DESTROYED_FLOOR-006	04	BACKLOG
E-DESTROYED_FURNITURE-001	04	BACKLOG
E-DESTROYED_FURNITURE-002	04	BACKLOG
E-DESTROYED_FURNITURE-003	04	BACKLOG
E-DESTROYED_FURNITURE-004	04	BACKLOG
E-DESTROYED_FURNITURE-005	04	BACKLOG
E-DESTROYED_FURNITURE-006	04	BACKLOG
E-DESTROYED_FURNITURE-007	04	BACKLOG
E-DESTROYED_FURNITURE-008	04	BACKLOG
E-DESTROYED_ROOF-001	04	BACKLOG
E-DESTROYED_ROOF-002	04	BACKLOG
E-DESTROYED_ROOF-003	04	BACKLOG
E-DESTROYED_ROOF-004	04	BACKLOG
E-DESTROYED_ROOF-005	04	BACKLOG
E-DESTROYED_ROOF-006	04	BACKLOG
E-DYNAMIC_RUBBLE_PILE-001	04	BACKLOG
E-DYNAMIC_RUBBLE_PILE-002	04	BACKLOG
E-DYNAMIC_RUBBLE_PILE-003	04	BACKLOG
E-DYNAMIC_RUBBLE_PILE-004	04	BACKLOG
E-DYNAMIC_RUBBLE_PILE-005	04	BACKLOG
E-DYNAMIC_RUBBLE_PILE-006	04	BACKLOG
E-FULLY_DESTROYED_WALL-001	04	BACKLOG
E-FULLY_DESTROYED_WALL-002	04	BACKLOG
E-FULLY_DESTROYED_WALL-003	04	BACKLOG
E-FULLY_DESTROYED_WALL-004	04	BACKLOG
E-FULLY_DESTROYED_WALL-005	04	BACKLOG
E-FULLY_DESTROYED_WALL-006	04	BACKLOG
E-FULLY_DESTROYED_WALL-007	04	BACKLOG
E-FULLY_DESTROYED_WALL-008	04	BACKLOG
E-FULLY_DESTROYED_WALL-009	04	BACKLOG
E-FULLY_DESTROYED_WALL-010	04	BACKLOG
E-FULLY_DESTROYED_WALL-011	04	BACKLOG
E-FULLY_DESTROYED_WALL-012	04	BACKLOG
E-PWALL-001	04	REVISION_REQUIRED
E-PWALL-002	04	BACKLOG
E-PWALL-003	04	BACKLOG
E-PWALL-004	04	BACKLOG
E-PWALL-005	04	BACKLOG
E-PWALL-006	04	BACKLOG
E-PWALL-007	04	BACKLOG
E-PWALL-008	04	BACKLOG
E-PWALL-009	04	BACKLOG
E-PWALL-010	04	BACKLOG
E-PWALL-011	04	BACKLOG
E-PWALL-012	04	BACKLOG
E-REBAR_STRUCTURAL_REMAINS-001	04	BACKLOG
E-REBAR_STRUCTURAL_REMAINS-002	04	BACKLOG
E-REBAR_STRUCTURAL_REMAINS-003	04	BACKLOG
E-REBAR_STRUCTURAL_REMAINS-004	04	BACKLOG
F-BRICK-001	04	REVISION_REQUIRED
F-BRICK-002	04	REVISION_REQUIRED
F-BRICK-003	04	REVISION_REQUIRED
F-BRICK-004	04	REVISION_REQUIRED
F-BRICK-005	04	REVISION_REQUIRED
F-BRICK-006	04	REVISION_REQUIRED
F-CAN_BOTTLE-001	04	REVISION_REQUIRED
F-CAN_BOTTLE-002	04	REVIEW_PENDING
F-CAN_BOTTLE-003	04	REVIEW_PENDING
F-CAN_BOTTLE-004	04	VALIDATING
F-CAN_BOTTLE-005	04	READY
F-CAN_BOTTLE-006	04	BACKLOG
F-CONCRETE-001	04	REVISION_REQUIRED
F-CONCRETE-002	04	REVISION_REQUIRED
F-CONCRETE-003	04	REVISION_REQUIRED
F-CONCRETE-004	04	REVISION_REQUIRED
F-CONCRETE-005	04	REVISION_REQUIRED
F-CONCRETE-006	04	REVISION_REQUIRED
F-CONCRETE-007	04	BACKLOG
F-CONCRETE-008	04	BACKLOG
F-DAMAGED_CARDBOARD-001	04	REVISION_REQUIRED
F-DAMAGED_CARDBOARD-002	04	REVIEW_PENDING
F-DAMAGED_CARDBOARD-003	04	VALIDATING
F-DAMAGED_CARDBOARD-004	04	BACKLOG
F-DAMAGED_CARDBOARD-005	04	BACKLOG
F-FABRIC_SCRAP-001	04	REVISION_REQUIRED
F-FABRIC_SCRAP-002	04	REVISION_REQUIRED
F-FABRIC_SCRAP-003	04	REVISION_REQUIRED
F-FABRIC_SCRAP-004	04	BACKLOG
F-GLASS_PILE-001	04	REVISION_REQUIRED
F-GLASS_PILE-002	04	REVISION_REQUIRED
F-GLASS_PILE-003	04	READY
F-GLASS_PILE-004	04	BACKLOG
F-LOOSE_CABLE-001	04	REVISION_REQUIRED
F-LOOSE_CABLE-002	04	BLOCKED
F-LOOSE_CABLE-003	04	BACKLOG
F-LOOSE_CABLE-004	04	BACKLOG
F-MIXED_GARBAGE-001	04	BACKLOG
F-MIXED_GARBAGE-002	04	BACKLOG
F-MIXED_GARBAGE-003	04	BACKLOG
F-MIXED_GARBAGE-004	04	BACKLOG
F-PAPER_LITTER-001	04	REVISION_REQUIRED
F-PAPER_LITTER-002	04	REVISION_REQUIRED
F-PAPER_LITTER-003	04	REVISION_REQUIRED
F-PAPER_LITTER-004	04	REVIEW_PENDING
F-PAPER_LITTER-005	04	REVISION_REQUIRED
F-TILE-001	04	REVISION_REQUIRED
F-TILE-002	04	REVISION_REQUIRED
F-TILE-003	04	REVISION_REQUIRED
F-TILE-004	04	BACKLOG
F-TRASH_BAG-001	04	REVISION_REQUIRED
F-TRASH_BAG-002	04	REVISION_REQUIRED
F-TRASH_BAG-003	04	REVISION_REQUIRED
F-TRASH_BAG-004	04	READY
F-TWISTED_METAL-001	04	REVISION_REQUIRED
F-TWISTED_METAL-002	04	VALIDATING
F-TWISTED_METAL-003	04	REVIEW_PENDING
F-TWISTED_METAL-004	04	BLOCKED
F-TWISTED_METAL-005	04	BACKLOG
F-WOOD-001	04	REVISION_REQUIRED
F-WOOD-002	04	REVISION_REQUIRED
F-WOOD-003	04	REVISION_REQUIRED
F-WOOD-004	04	BLOCKED
F-WOOD-005	04	REVISION_REQUIRED
F-WOOD-006	04	VALIDATING
G-FLOODLIGHT-001	02	BACKLOG
G-FLOODLIGHT-002	02	BACKLOG
G-FLOODLIGHT-003	02	BACKLOG
G-GENERATOR_PROP-001	02	BACKLOG
G-GENERATOR_PROP-002	02	BACKLOG
G-GENERATOR_PROP-003	02	BACKLOG
G-INERT_AMMUNITION_CONTAINER-001	02	BACKLOG
G-INERT_AMMUNITION_CONTAINER-002	02	BACKLOG
G-INERT_AMMUNITION_CONTAINER-003	02	BACKLOG
G-INERT_AMMUNITION_CONTAINER-004	02	BACKLOG
G-INERT_RADIO-001	02	BACKLOG
G-INERT_RADIO-002	02	BACKLOG
G-INERT_RADIO-003	02	BACKLOG
G-MEDICAL_SUPPLY_PROP-001	02	BACKLOG
G-MEDICAL_SUPPLY_PROP-002	02	BACKLOG
G-MILITARY_SIGNAGE-001	02	BACKLOG
G-MILITARY_SIGNAGE-002	02	BACKLOG
G-NETTING-001	02	BACKLOG
G-NETTING-002	02	BACKLOG
G-NETTING-003	02	BACKLOG
G-PORTABLE_BARRICADE-001	02	BACKLOG
G-PORTABLE_BARRICADE-002	02	BACKLOG
G-PORTABLE_BARRICADE-003	02	BACKLOG
G-PORTABLE_BARRICADE-004	02	BACKLOG
G-SANDBAG-001	02	BACKLOG
G-SANDBAG-002	02	BACKLOG
G-SANDBAG-003	02	BACKLOG
G-SANDBAG-004	02	BACKLOG
G-SANDBAG-005	02	BACKLOG
G-SANDBAG-006	02	BACKLOG
G-SANDBAG-007	02	BACKLOG
G-SANDBAG-008	02	BACKLOG
G-SUPPLY_CRATE-001	02	BACKLOG
G-SUPPLY_CRATE-002	02	BACKLOG
G-SUPPLY_CRATE-003	02	BACKLOG
G-SUPPLY_CRATE-004	02	BACKLOG
G-SUPPLY_CRATE-005	02	BACKLOG
G-TENT-001	02	BACKLOG
G-TENT-002	02	BACKLOG
G-TENT-003	02	BACKLOG
H-BUSH-001	05	BACKLOG
H-BUSH-002	05	BACKLOG
H-BUSH-003	05	BACKLOG
H-BUSH-004	05	BACKLOG
H-BUSH-005	05	BACKLOG
H-DEAD_VEGETATION-001	05	BACKLOG
H-DEAD_VEGETATION-002	05	BACKLOG
H-DEAD_VEGETATION-003	05	BACKLOG
H-DEAD_VEGETATION-004	05	BACKLOG
H-FLOWER-001	05	BACKLOG
H-FLOWER-002	05	BACKLOG
H-FLOWER-003	05	BACKLOG
H-GRASS-001	05	BACKLOG
H-GRASS-002	05	BACKLOG
H-GRASS-003	05	BACKLOG
H-GRASS-004	05	BACKLOG
H-GRASS-005	05	BACKLOG
H-GRASS-006	05	BACKLOG
H-LARGE_TREE-001	05	BACKLOG
H-LARGE_TREE-002	05	BACKLOG
H-LARGE_TREE-003	05	BACKLOG
H-LARGE_TREE-004	05	BACKLOG
H-LARGE_TREE-005	05	BACKLOG
H-SMALL_TREE-001	05	BACKLOG
H-SMALL_TREE-002	05	BACKLOG
H-SMALL_TREE-003	05	BACKLOG
H-SMALL_TREE-004	05	BACKLOG
H-VINE-001	05	BACKLOG
H-VINE-002	05	BACKLOG
H-VINE-003	05	BACKLOG
H-WEED-001	05	BLOCKED
H-WEED-002	05	REVISION_REQUIRED
H-WEED-003	05	BACKLOG
H-WEED-004	05	BACKLOG
H-WEED-005	05	BACKLOG
I-CRATER-001	05	BACKLOG
I-CRATER-002	05	BACKLOG
I-CRATER-003	05	BACKLOG
I-CRATER-004	05	BACKLOG
I-CRATER-005	05	BACKLOG
I-DIRT_MOUND-001	05	BACKLOG
I-DIRT_MOUND-002	05	BACKLOG
I-DIRT_MOUND-003	05	BACKLOG
I-DIRT_MOUND-004	05	BACKLOG
I-DIRT_MOUND-005	05	BACKLOG
I-DIRT_RIDGE-001	05	BACKLOG
I-DIRT_RIDGE-002	05	BACKLOG
I-DIRT_RIDGE-003	05	BACKLOG
I-DIRT_RIDGE-004	05	BACKLOG
I-GROUND_DEPRESSION-001	05	VALIDATING
I-GROUND_DEPRESSION-002	05	BACKLOG
I-GROUND_DEPRESSION-003	05	BACKLOG
I-GROUND_DEPRESSION-004	05	BACKLOG
I-ROCK-001	05	REVISION_REQUIRED
I-ROCK-002	05	REVISION_REQUIRED
I-ROCK-003	05	BACKLOG
I-ROCK-004	05	BACKLOG
I-ROCK-005	05	BACKLOG
I-ROCK-006	05	BACKLOG
I-ROCK-007	05	BACKLOG
I-ROCK-008	05	BACKLOG
I-TERRAIN_TRANSITION-001	05	REVISION_REQUIRED
I-TERRAIN_TRANSITION-002	05	VALIDATING
I-TERRAIN_TRANSITION-003	05	BACKLOG
I-TERRAIN_TRANSITION-004	05	BACKLOG
J-DISTANT_BUILDING-001	05	REVISION_REQUIRED
J-DISTANT_BUILDING-002	05	BACKLOG
J-DISTANT_BUILDING-003	05	BACKLOG
J-DISTANT_BUILDING-004	05	BACKLOG
J-DISTANT_BUILDING-005	05	BACKLOG
J-DISTANT_BUILDING-006	05	BACKLOG
J-DISTANT_BUILDING-007	05	BACKLOG
J-DISTANT_BUILDING-008	05	BACKLOG
J-DISTANT_BUILDING-009	05	BACKLOG
J-DISTANT_BUILDING-010	05	BACKLOG
J-DISTANT_TERRAIN-001	05	BACKLOG
J-DISTANT_TERRAIN-002	05	BACKLOG
J-DISTANT_TERRAIN-003	05	BACKLOG
J-DISTANT_TERRAIN-004	05	BACKLOG
J-SKYLINE_LANDMARK-001	05	BACKLOG
J-SKYLINE_LANDMARK-002	05	BACKLOG
J-SKYLINE_LANDMARK-003	05	BACKLOG
J-SKYLINE_LANDMARK-004	05	BACKLOG
J-SKY_ENVIRONMENT-001	05	BACKLOG
J-SKY_ENVIRONMENT-002	05	BACKLOG
K-ARCHITECTURAL_TRIM_SHEET-001	03	BACKLOG
K-ARCHITECTURAL_TRIM_SHEET-002	03	BACKLOG
K-ARCHITECTURAL_TRIM_SHEET-003	03	BACKLOG
K-ARCHITECTURAL_TRIM_SHEET-004	03	BACKLOG
K-ARCHITECTURAL_TRIM_SHEET-005	03	BACKLOG
K-ASPHALT-001	03	REVIEW_PENDING
K-ASPHALT-002	03	REVISION_REQUIRED
K-ASPHALT-003	03	READY
K-ASPHALT-004	03	BACKLOG
K-BRICK-001	03	REVIEW_PENDING
K-BRICK-002	03	READY
K-BRICK-003	03	BACKLOG
K-BRICK-004	03	BACKLOG
K-BRICK-005	03	BACKLOG
K-BRICK-006	03	BACKLOG
K-CERAMIC_TILE-001	03	REVIEW_PENDING
K-CERAMIC_TILE-002	03	BACKLOG
K-CERAMIC_TILE-003	03	BACKLOG
K-CERAMIC_TILE-004	03	BACKLOG
K-CONCRETE-001	03	REVIEW_PENDING
K-CONCRETE-002	03	REVISION_REQUIRED
K-CONCRETE-003	03	REVISION_REQUIRED
K-CONCRETE-004	03	VALIDATING
K-CONCRETE-005	03	REVISION_REQUIRED
K-CONCRETE-006	03	REVIEW_PENDING
K-CONCRETE-007	03	REVISION_REQUIRED
K-CONCRETE-008	03	BLOCKED
K-DETAIL_DAMAGE-001	03	BACKLOG
K-DETAIL_DAMAGE-002	03	BACKLOG
K-DETAIL_DAMAGE-003	03	BACKLOG
K-DIRT_MUD-001	03	REVISION_REQUIRED
K-DIRT_MUD-002	03	REVISION_REQUIRED
K-DIRT_MUD-003	03	BACKLOG
K-DIRT_MUD-004	03	BACKLOG
K-DIRT_MUD-005	03	BACKLOG
K-FABRIC-001	03	REVIEW_PENDING
K-FABRIC-002	03	REVIEW_PENDING
K-FABRIC-003	03	REVISION_REQUIRED
K-FABRIC-004	03	REVISION_REQUIRED
K-GLASS-001	03	BACKLOG
K-GLASS-002	03	BACKLOG
K-GLASS-003	03	BACKLOG
K-METAL-001	03	REVISION_REQUIRED
K-METAL-002	03	REVIEW_PENDING
K-METAL-003	03	REVISION_REQUIRED
K-METAL-004	03	REVISION_REQUIRED
K-METAL-005	03	REVISION_REQUIRED
K-METAL-006	03	VALIDATING
K-METAL-007	03	BACKLOG
K-METAL-008	03	BACKLOG
K-PAINTED_SURFACE-001	03	REVISION_REQUIRED
K-PAINTED_SURFACE-002	03	BLOCKED
K-PAINTED_SURFACE-003	03	REVISION_REQUIRED
K-PAINTED_SURFACE-004	03	VALIDATING
K-PAINTED_SURFACE-005	03	REVISION_REQUIRED
K-PLASTER-001	03	REVIEW_PENDING
K-PLASTER-002	03	REVISION_REQUIRED
K-PLASTER-003	03	REVISION_REQUIRED
K-PLASTER-004	03	REVISION_REQUIRED
K-PLASTER-005	03	REVISION_REQUIRED
K-PLASTER-006	03	BACKLOG
K-PLASTIC-001	03	REVIEW_PENDING
K-PLASTIC-002	03	BLOCKED
K-PLASTIC-003	03	REVIEW_PENDING
K-PLASTIC-004	03	REVIEW_PENDING
K-ROOFING-001	03	REVIEW_PENDING
K-ROOFING-002	03	REVIEW_PENDING
K-ROOFING-003	03	BACKLOG
K-ROOFING-004	03	BACKLOG
K-STONE-001	03	REVIEW_PENDING
K-STONE-002	03	REVISION_REQUIRED
K-STONE-003	03	REVISION_REQUIRED
K-STONE-004	03	REVISION_REQUIRED
K-STONE-005	03	REVISION_REQUIRED
K-WOOD-001	03	REVIEW_PENDING
K-WOOD-002	03	REVIEW_PENDING
K-WOOD-003	03	VALIDATING
K-WOOD-004	03	BACKLOG
K-WOOD-005	03	BACKLOG
K-WOOD-006	03	BACKLOG
L-BULLET_IMPACT_ART-001	03	BACKLOG
L-BULLET_IMPACT_ART-002	03	BACKLOG
L-BULLET_IMPACT_ART-003	03	BACKLOG
L-BULLET_IMPACT_ART-004	03	BACKLOG
L-BULLET_IMPACT_ART-005	03	BACKLOG
L-BULLET_IMPACT_ART-006	03	BACKLOG
L-BULLET_IMPACT_ART-007	03	BACKLOG
L-BULLET_IMPACT_ART-008	03	BACKLOG
L-DIRT_STAIN-001	03	BACKLOG
L-DIRT_STAIN-002	03	BACKLOG
L-DIRT_STAIN-003	03	BACKLOG
L-DIRT_STAIN-004	03	BACKLOG
L-DIRT_STAIN-005	03	BACKLOG
L-DIRT_STAIN-006	03	BACKLOG
L-DIRT_STAIN-007	03	BACKLOG
L-DIRT_STAIN-008	03	BACKLOG
L-OIL_STAIN-001	03	BACKLOG
L-OIL_STAIN-002	03	BACKLOG
L-OIL_STAIN-003	03	BACKLOG
L-OIL_STAIN-004	03	BACKLOG
L-ORIGINAL_GRAFFITI-001	03	BACKLOG
L-ORIGINAL_GRAFFITI-002	03	BACKLOG
L-ORIGINAL_GRAFFITI-003	03	BACKLOG
L-ORIGINAL_GRAFFITI-004	03	BACKLOG
L-ORIGINAL_GRAFFITI-005	03	BACKLOG
L-ORIGINAL_GRAFFITI-006	03	BACKLOG
L-ORIGINAL_GRAFFITI-007	03	BACKLOG
L-ORIGINAL_GRAFFITI-008	03	BACKLOG
L-ORIGINAL_GRAFFITI-009	03	BACKLOG
L-ORIGINAL_GRAFFITI-010	03	BACKLOG
L-ORIGINAL_POSTER-001	03	BACKLOG
L-ORIGINAL_POSTER-002	03	BACKLOG
L-ORIGINAL_POSTER-003	03	BACKLOG
L-ORIGINAL_POSTER-004	03	BACKLOG
L-ORIGINAL_POSTER-005	03	BACKLOG
L-ORIGINAL_POSTER-006	03	BACKLOG
L-ORIGINAL_POSTER-007	03	BACKLOG
L-ORIGINAL_POSTER-008	03	BACKLOG
L-PEELING_PAINT-001	03	BACKLOG
L-PEELING_PAINT-002	03	BACKLOG
L-PEELING_PAINT-003	03	BACKLOG
L-PEELING_PAINT-004	03	BACKLOG
L-PEELING_PAINT-005	03	BACKLOG
L-PEELING_PAINT-006	03	BACKLOG
L-ROAD_MARKING-001	03	BACKLOG
L-ROAD_MARKING-002	03	BACKLOG
L-ROAD_MARKING-003	03	BACKLOG
L-ROAD_MARKING-004	03	BACKLOG
L-ROAD_MARKING-005	03	BACKLOG
L-ROAD_MARKING-006	03	BACKLOG
L-ROAD_MARKING-007	03	BACKLOG
L-ROAD_MARKING-008	03	BACKLOG
L-RUST_STAIN-001	03	BACKLOG
L-RUST_STAIN-002	03	BACKLOG
L-RUST_STAIN-003	03	BACKLOG
L-RUST_STAIN-004	03	BACKLOG
L-RUST_STAIN-005	03	BACKLOG
L-SCORCH_ART-001	03	BACKLOG
L-SCORCH_ART-002	03	BACKLOG
L-SCORCH_ART-003	03	BACKLOG
L-SCORCH_ART-004	03	BACKLOG
L-SCORCH_ART-005	03	BACKLOG
L-WALL_CRACK-001	03	BACKLOG
L-WALL_CRACK-002	03	BACKLOG
L-WALL_CRACK-003	03	BACKLOG
L-WALL_CRACK-004	03	BACKLOG
L-WALL_CRACK-005	03	BACKLOG
L-WALL_CRACK-006	03	BACKLOG
L-WALL_CRACK-007	03	BACKLOG
L-WALL_CRACK-008	03	BACKLOG
L-WATER_DAMAGE-001	03	BACKLOG
L-WATER_DAMAGE-002	03	BACKLOG
L-WATER_DAMAGE-003	03	BACKLOG
L-WATER_DAMAGE-004	03	BACKLOG
L-WATER_DAMAGE-005	03	BACKLOG
M-DESTRUCTION_DUST-001	06	READY
M-DESTRUCTION_DUST-002	06	BACKLOG
M-DESTRUCTION_DUST-003	06	BACKLOG
M-DESTRUCTION_DUST-004	06	BACKLOG
M-DESTRUCTION_DUST-005	06	BACKLOG
M-DESTRUCTION_DUST-006	06	BACKLOG
M-ELECTRICAL_SPARK-001	06	BACKLOG
M-ELECTRICAL_SPARK-002	06	BACKLOG
M-ELECTRICAL_SPARK-003	06	BACKLOG
M-ELECTRICAL_SPARK-004	06	BACKLOG
M-EMBER-001	06	REVIEW_PENDING
M-EMBER-002	06	BACKLOG
M-EMBER-003	06	BACKLOG
M-FALLING_DEBRIS-001	06	BACKLOG
M-FALLING_DEBRIS-002	06	BACKLOG
M-FALLING_DEBRIS-003	06	BACKLOG
M-FALLING_DEBRIS-004	06	BACKLOG
M-FALLING_DEBRIS-005	06	BACKLOG
M-FIRE-001	06	REVISION_REQUIRED
M-FIRE-002	06	READY
M-FIRE-003	06	BACKLOG
M-FIRE-004	06	BACKLOG
M-FIRE-005	06	BACKLOG
M-FLOATING_DUST-001	06	VALIDATING
M-FLOATING_DUST-002	06	REVISION_REQUIRED
M-FLOATING_DUST-003	06	IN_PROGRESS
M-FLOATING_DUST-004	06	REVIEW_PENDING
M-FLOATING_DUST-005	06	REVISION_REQUIRED
M-HAZE-001	06	VALIDATING
M-HAZE-002	06	VALIDATING
M-SMOKE-001	06	VALIDATING
M-SMOKE-002	06	REVISION_REQUIRED
M-SMOKE-003	06	REVISION_REQUIRED
M-SMOKE-004	06	BLOCKED
M-SMOKE-005	06	REVIEW_PENDING
M-SMOKE-006	06	REVISION_REQUIRED
M-STEAM-001	06	VALIDATING
M-STEAM-002	06	REVISION_REQUIRED
M-STEAM-003	06	REVISION_REQUIRED
M-SURFACE_IMPACT_ART-001	06	BACKLOG
M-SURFACE_IMPACT_ART-002	06	BACKLOG
M-SURFACE_IMPACT_ART-003	06	BACKLOG
M-SURFACE_IMPACT_ART-004	06	BACKLOG
M-SURFACE_IMPACT_ART-005	06	BACKLOG
M-WATER_LEAK-001	06	REVISION_REQUIRED
M-WATER_LEAK-002	06	REVISION_REQUIRED
M-WATER_LEAK-003	06	REVISION_REQUIRED
M-WINDBLOWN_LITTER-001	06	BACKLOG
M-WINDBLOWN_LITTER-002	06	BACKLOG
M-WINDBLOWN_LITTER-003	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-001	06	BLOCKED
N-BUILDING_DESTRUCTION_SOUND-002	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-003	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-004	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-005	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-006	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-007	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-008	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-009	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-010	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-011	06	BACKLOG
N-BUILDING_DESTRUCTION_SOUND-012	06	BACKLOG
N-CONCRETE_IMPACT-001	06	BACKLOG
N-CONCRETE_IMPACT-002	06	BACKLOG
N-CONCRETE_IMPACT-003	06	BACKLOG
N-CONCRETE_IMPACT-004	06	BACKLOG
N-CONCRETE_IMPACT-005	06	BACKLOG
N-CONCRETE_IMPACT-006	06	BACKLOG
N-CREAK-001	06	INTEGRATED
N-CREAK-002	06	INTEGRATED
N-CREAK-003	06	INTEGRATED
N-CREAK-004	06	INTEGRATED
N-DISTANT_FICTIONAL_COMBAT_AMBIENCE-001	06	BACKLOG
N-DISTANT_FICTIONAL_COMBAT_AMBIENCE-002	06	BACKLOG
N-DISTANT_FICTIONAL_COMBAT_AMBIENCE-003	06	BACKLOG
N-DISTANT_FICTIONAL_COMBAT_AMBIENCE-004	06	BACKLOG
N-DISTANT_FICTIONAL_COMBAT_AMBIENCE-005	06	BACKLOG
N-DOOR_INTERACTION-001	06	INTEGRATED
N-DOOR_INTERACTION-002	06	INTEGRATED
N-DOOR_INTERACTION-003	06	INTEGRATED
N-DOOR_INTERACTION-004	06	INTEGRATED
N-FIRE-001	06	INTEGRATED
N-FIRE-002	06	INTEGRATED
N-FIRE-003	06	INTEGRATED
N-FIRE-004	06	INTEGRATED
N-GLASS_BREAK-001	06	INTEGRATED
N-GLASS_BREAK-002	06	INTEGRATED
N-GLASS_BREAK-003	06	INTEGRATED
N-GLASS_BREAK-004	06	BLOCKED
N-GLASS_BREAK-005	06	BACKLOG
N-GLASS_BREAK-006	06	BACKLOG
N-HUM-001	06	INTEGRATED
N-HUM-002	06	INTEGRATED
N-HUM-003	06	INTEGRATED
N-HUM-004	06	INTEGRATED
N-INTERIOR_AMBIENT-001	06	INTEGRATED
N-INTERIOR_AMBIENT-002	06	INTEGRATED
N-INTERIOR_AMBIENT-003	06	INTEGRATED
N-INTERIOR_AMBIENT-004	06	INTEGRATED
N-INTERIOR_AMBIENT-005	06	INTEGRATED
N-INTERIOR_AMBIENT-006	06	INTEGRATED
N-METAL_IMPACT-001	06	INTEGRATED
N-METAL_IMPACT-002	06	INTEGRATED
N-METAL_IMPACT-003	06	INTEGRATED
N-METAL_IMPACT-004	06	BACKLOG
N-METAL_IMPACT-005	06	BACKLOG
N-METAL_IMPACT-006	06	BACKLOG
N-OBJECTIVE_AMBIENCE-001	06	BACKLOG
N-OBJECTIVE_AMBIENCE-002	06	BACKLOG
N-OBJECTIVE_AMBIENCE-003	06	BACKLOG
N-OUT-001	06	INTEGRATED
N-OUT-002	06	INTEGRATED
N-OUT-003	06	INTEGRATED
N-OUT-004	06	INTEGRATED
N-OUT-005	06	INTEGRATED
N-OUT-006	06	INTEGRATED
N-WATER-001	06	INTEGRATED
N-WATER-002	06	INTEGRATED
N-WATER-003	06	INTEGRATED
N-WIND-001	06	INTEGRATED
N-WIND-002	06	INTEGRATED
N-WIND-003	06	INTEGRATED
N-WIND-004	06	INTEGRATED
N-WIND-005	06	INTEGRATED
N-WOOD_BREAK-001	06	BACKLOG
N-WOOD_BREAK-002	06	BACKLOG
N-WOOD_BREAK-003	06	BACKLOG
N-WOOD_BREAK-004	06	BACKLOG
N-WOOD_BREAK-005	06	BACKLOG
N-WOOD_BREAK-006	06	BACKLOG
O-COLOR_GRADE-001	06	VALIDATING
O-COLOR_GRADE-002	06	VALIDATING
O-ELIGHT-001	06	VALIDATING
O-ELIGHT-002	06	VALIDATING
O-ELIGHT-003	06	VALIDATING
O-ELIGHT-004	06	VALIDATING
O-ELIGHT-005	06	VALIDATING
O-EMISSIVE_PRESET-001	06	VALIDATING
O-EMISSIVE_PRESET-002	06	VALIDATING
O-EMISSIVE_PRESET-003	06	VALIDATING
O-EMISSIVE_PRESET-004	06	VALIDATING
O-EXPOSURE-001	06	VALIDATING
O-EXPOSURE-002	06	VALIDATING
O-FLICKER-001	06	VALIDATING
O-FLICKER-002	06	VALIDATING
O-FLICKER-003	06	VALIDATING
O-FOG-001	06	VALIDATING
O-FOG-002	06	VALIDATING
O-GLOBAL_LIGHTING-001	06	VALIDATING
O-ILIGHT-001	06	VALIDATING
O-ILIGHT-002	06	VALIDATING
O-ILIGHT-003	06	VALIDATING
O-ILIGHT-004	06	VALIDATING
O-ILIGHT-005	06	VALIDATING
O-ILIGHT-006	06	VALIDATING
P-AUDIO_ZONE-001	06	BACKLOG
P-AUDIO_ZONE-002	06	BACKLOG
P-AUDIO_ZONE-003	06	BACKLOG
P-AUDIO_ZONE-004	06	BACKLOG
P-CAPTURE_POINT-001	06	BACKLOG
P-CAPTURE_POINT-002	06	BACKLOG
P-CAPTURE_POINT-003	06	BACKLOG
P-CAPTURE_POINT-004	06	BACKLOG
P-CAPTURE_POINT-005	06	BACKLOG
P-GAME_MODE-001	06	BACKLOG
P-GAME_MODE-002	06	BACKLOG
P-GAME_MODE-003	06	BACKLOG
P-GAME_MODE-004	06	BACKLOG
P-GAME_MODE-005	06	BACKLOG
P-NAVIGATION-001	06	BACKLOG
P-NAVIGATION-002	06	BACKLOG
P-NAVIGATION-003	06	BACKLOG
P-OBJECTIVE_PREFAB-001	06	BACKLOG
P-OBJECTIVE_PREFAB-002	06	BACKLOG
P-OBJECTIVE_PREFAB-003	06	BACKLOG
P-OBJECTIVE_PREFAB-004	06	BACKLOG
P-OBJECTIVE_PREFAB-005	06	BACKLOG
P-OUT_OF_BOUNDS-001	06	BACKLOG
P-OUT_OF_BOUNDS-002	06	BACKLOG
P-OUT_OF_BOUNDS-003	06	BACKLOG
P-OUT_OF_BOUNDS-004	06	BACKLOG
P-RESUPPLY_PREFAB-001	06	BACKLOG
P-RESUPPLY_PREFAB-002	06	BACKLOG
P-RESUPPLY_PREFAB-003	06	BACKLOG
P-SPAWN_CONFIGURATION-001	06	BACKLOG
P-SPAWN_CONFIGURATION-002	06	BACKLOG
P-SPAWN_CONFIGURATION-003	06	BACKLOG
P-SPAWN_CONFIGURATION-004	06	BACKLOG
P-SPAWN_CONFIGURATION-005	06	BACKLOG
P-SPAWN_CONFIGURATION-006	06	BACKLOG
P-SPAWN_CONFIGURATION-007	06	BACKLOG
P-SPAWN_CONFIGURATION-008	06	BACKLOG
P-SPAWN_CONFIGURATION-009	06	BACKLOG
P-SPAWN_CONFIGURATION-010	06	BACKLOG
P-SPAWN_CONFIGURATION-011	06	BACKLOG
P-SPAWN_CONFIGURATION-012	06	BACKLOG
P-TRAVERSAL-001	06	BACKLOG
P-TRAVERSAL-002	06	BACKLOG
P-TRAVERSAL-003	06	BACKLOG
P-TRAVERSAL-004	06	BACKLOG
Q-DEPLOYMENT_ART-001	06	BACKLOG
Q-DEPLOYMENT_ART-002	06	BACKLOG
Q-LOADING_ART-001	06	BACKLOG
Q-LOADING_ART-002	06	BACKLOG
Q-OBJECTIVE_ICON-001	06	BACKLOG
Q-OBJECTIVE_ICON-002	06	BACKLOG
Q-OBJECTIVE_ICON-003	06	BACKLOG
Q-OBJECTIVE_ICON-004	06	BACKLOG
Q-SELECTION_THUMBNAIL-001	06	BACKLOG
Q-SELECTION_THUMBNAIL-002	06	BACKLOG
Q-TACTICAL_MAP-001	06	BACKLOG
Q-TACTICAL_MAP-002	06	BACKLOG
R-ARCHITECTURAL_CONCEPT-001	01	BACKLOG
R-ARCHITECTURAL_CONCEPT-002	01	BACKLOG
R-ARCHITECTURAL_CONCEPT-003	01	BACKLOG
R-ARCHITECTURAL_CONCEPT-004	01	BACKLOG
R-ARCHITECTURAL_CONCEPT-005	01	BACKLOG
R-ARCHITECTURAL_CONCEPT-006	01	BACKLOG
R-ARCHITECTURAL_CONCEPT-007	01	BACKLOG
R-ARCHITECTURAL_CONCEPT-008	01	BACKLOG
R-ARCHITECTURAL_CONCEPT-009	01	BACKLOG
R-ARCHITECTURAL_CONCEPT-010	01	BACKLOG
R-DESTRUCTION_CONCEPT-001	01	BACKLOG
R-DESTRUCTION_CONCEPT-002	01	BACKLOG
R-DESTRUCTION_CONCEPT-003	01	BACKLOG
R-DESTRUCTION_CONCEPT-004	01	BACKLOG
R-DESTRUCTION_CONCEPT-005	01	BACKLOG
R-LANDMARK_CONCEPT-001	01	BACKLOG
R-LANDMARK_CONCEPT-002	01	BACKLOG
R-LANDMARK_CONCEPT-003	01	BACKLOG
R-LANDMARK_CONCEPT-004	01	BACKLOG
R-LANDMARK_CONCEPT-005	01	BACKLOG
R-LAYOUT_ITERATION-001	01	BACKLOG
R-LAYOUT_ITERATION-002	01	BACKLOG
R-LAYOUT_ITERATION-003	01	BACKLOG
R-LAYOUT_ITERATION-004	01	BACKLOG
R-LAYOUT_ITERATION-005	01	BACKLOG
R-LIGHT-001	06	REVIEW_PENDING
R-LIGHT-002	01	READY
R-LIGHT-003	01	BACKLOG
R-LIGHT-004	01	BACKLOG
R-LIGHT-005	01	BACKLOG
R-MOOD_BOARD-001	01	BACKLOG
R-MOOD_BOARD-002	01	BACKLOG
R-MOOD_BOARD-003	01	BACKLOG
R-MOOD_BOARD-004	01	BACKLOG
R-MOOD_BOARD-005	01	BACKLOG
R-PROP_CONCEPT-001	01	BACKLOG
R-PROP_CONCEPT-002	01	BACKLOG
R-PROP_CONCEPT-003	01	BACKLOG
R-PROP_CONCEPT-004	01	BACKLOG
R-PROP_CONCEPT-005	01	BACKLOG
R-PROP_CONCEPT-006	01	BACKLOG
R-PROP_CONCEPT-007	01	BACKLOG
R-PROP_CONCEPT-008	01	BACKLOG
R-PROP_CONCEPT-009	01	BACKLOG
R-PROP_CONCEPT-010	01	BACKLOG
S-ACCESSIBLE_WALL_RETURN-001	01	BACKLOG
S-ACCESSIBLE_WALL_RETURN-002	01	BACKLOG
S-ACCESSIBLE_WALL_RETURN-003	01	BACKLOG
S-ACCESSIBLE_WALL_RETURN-004	01	BACKLOG
S-BALCONY_DRAIN_TERMINATION-001	01	BACKLOG
S-BALCONY_DRAIN_TERMINATION-002	01	BACKLOG
S-BALCONY_DRAIN_TERMINATION-003	01	BACKLOG
S-BUILDING_JOINT_COVER-001	01	BACKLOG
S-BUILDING_JOINT_COVER-002	01	BACKLOG
S-BUILDING_JOINT_COVER-003	01	BACKLOG
S-BUILDING_JOINT_COVER-004	01	BACKLOG
S-COURTYARD_ENTRANCE_JAMB-001	01	BACKLOG
S-COURTYARD_ENTRANCE_JAMB-002	01	BACKLOG
S-COURTYARD_ENTRANCE_JAMB-003	01	BACKLOG
S-COURTYARD_ENTRANCE_JAMB-004	01	BACKLOG
S-PAVEMENT_TO_FOUNDATION_JUNCTION-001	01	BACKLOG
S-PAVEMENT_TO_FOUNDATION_JUNCTION-002	01	BACKLOG
S-PAVEMENT_TO_FOUNDATION_JUNCTION-003	01	BACKLOG
S-PAVEMENT_TO_FOUNDATION_JUNCTION-004	01	BACKLOG
S-ROOFTOP_SERVICE_ACCESS_SURROUND-001	01	BACKLOG
S-ROOFTOP_SERVICE_ACCESS_SURROUND-002	01	BACKLOG
S-ROOFTOP_SERVICE_ACCESS_SURROUND-003	01	BACKLOG
S-ROOFTOP_SERVICE_ACCESS_SURROUND-004	01	BACKLOG
S-STAIR_UNDERLANDING_CLOSURE-001	01	BACKLOG
S-STAIR_UNDERLANDING_CLOSURE-002	01	BACKLOG
S-STAIR_UNDERLANDING_CLOSURE-003	01	BACKLOG
S-STAIR_UNDERLANDING_CLOSURE-004	01	BACKLOG
S-UTILITY_RISER_CABINET-001	01	BACKLOG
S-UTILITY_RISER_CABINET-002	01	BACKLOG
S-UTILITY_RISER_CABINET-003	01	BACKLOG
S-UTILITY_RISER_CABINET-004	01	BACKLOG
\.
COMMIT;
SELECT state,count(*) FROM tasks GROUP BY state ORDER BY state;
END_FPS_ITEM
for script in *.sh; do bash -n "$script"; done
if [[ ${1:-} == --check ]]; then
  echo "Bundle extracted and shell syntax checked. Testing a disposable local LFS remote."
  bash roundtrip.sh --local
  exit 0
fi
[[ $# == 1 ]] || { echo "Pass the verified drive UUID"; exit 1; }
test -d /srv
bash setup.sh /srv "$1"
cp coordinator.py team.py README.md roundtrip.sh seed.sql /srv/fps-vault/
cd /srv/fps-vault
docker compose exec -T database psql -X -U postgres -d fps_queue -v ON_ERROR_STOP=1 < seed.sql
bash verify-queue.sh
docker compose ps
echo 'Pilot installed. Production queue paused. Initial credentials in /srv/fps-vault/first-login.txt. Keep them private.'
