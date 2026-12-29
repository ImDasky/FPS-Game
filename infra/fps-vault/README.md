# FPS Game private asset vault · Debian pilot

This creates a separate private Gitea LFS service and a paused PostgreSQL staging queue. GitHub remains authoritative for code and production approvals. No history rewrite, GitHub LFS download, paid service, external listener, migration, or automatic assignment. The queue is a snapshot, not a second live planner.

## Debian 13 single-file pilot

The generated release in infra/releases includes a copy of the scripts plus a task snapshot from this branch. Rebuild with python3 infra/fps-vault/bundle.py from a clean checkout. Verify its digest against the maintainer-provided value before execution. It installs into /srv/fps-vault and runs the disposable test and paused snapshot import. It will not replace an existing vault. A startup check requires at least 80 GiB available, not a continuous quota. Watch df -h /srv and stop ingestion well before disk exhaustion. The password stays in the root-only installation directory. Follow Verify storage below after installation. Do not repeat the manual installation.

## Before installation

Use a trusted single-admin Debian host with local rootful Docker Engine 28 or newer, Compose v2 with --wait, OpenSSL, curl, Python 3, Git and git-lfs. Check Docker context is local, TCP 3310 unused, and that the storage disk is mounted and persistent across reboot. Use a root-owned local Linux filesystem directory outside any checkout. Do not use a public proxy, shared host or port forwarding to the internet. The entire install lives under the chosen parent in fps-vault. Restrict Docker access as root-equivalent. Review scripts before running with sudo.

From the project root on this branch, with LFS smudge skipped, run the following. Change /srv to your verified storage parent. The install pulls stable Gitea rootless and PostgreSQL 17 Alpine once and records the fetched digests. Check upstream advisories before deployment. Generated credentials stay under the root-only install directory. Do not send .env, config files, Compose output with interpolated variables, admin passwords, or access tokens to chat.

```bash
cd infra/fps-vault
df -h /srv
docker compose version
python3 manifest.py | tail -n 2
sudo bash setup.sh /srv
sudo bash -c 'cd /srv/fps-vault && bash verify-queue.sh'
python3 manifest.py | sudo bash -c 'cd /srv/fps-vault && docker compose exec -T database psql -X -U postgres -d fps_queue -v ON_ERROR_STOP=1'
```

The import requires an empty paused queue. Compare the counts with the branch manifest. The real queue stays on hold even if the synthetic 60-client pgbench test passes. Do not publish a database port. Jobs require a validated dependency graph, scoped authenticated gateway, independent review and fenced completion against the active lease before live use. Expired jobs require reconciliation. No Dot has been granted access.

## Verify storage

Use an SSH tunnel on your own computer (substitute your login and host).

```bash
ssh -N -L 127.0.0.1:3310:127.0.0.1:3310 user@server
```

Open http://127.0.0.1:3310/ locally. Read the initial password locally with `sudo cat /srv/fps-vault/first-login.txt`. Change the one-time fpsowner password, then remove that temporary credential file. Create an empty private fps-lfs-probe repository owned by fpsowner with no initial files. Run the following from infra/fps-vault on Debian as a normal user. Use a short-lived repository token at the password prompts and revoke it after verification. The synthetic probe remains in the test repository.

```bash
bash roundtrip.sh
```

A successful result checks a 1 MiB LFS pointer, separate clone, fsck and file digest. The --local option exercises only a temporary file remote. Create a separate private FPS-Game-Assets repository after the server test. Keep administrative access separate from per-person accounts. Pilot two users before broad rollout. Keep credentials outside remote URLs. Do not give collaborators access to private historical transcripts without review.

## Recovery and migration

Set up an independent encrypted Restic repository and keep its recovery password separately. From /srv/fps-vault as root, set RESTIC_REPOSITORY and RESTIC_PASSWORD_FILE outside the installation and run bash backup.sh during an agreed outage. This stops both services while copying the full directory including keys and database. It does not back up the separate GitHub repo or Library. Restore the snapshot on an isolated spare machine with the same Docker architecture and pinned images, start Compose from the restored folder and repeat the clone and digest check for the original probe. Schedule backups only after a successful restore.

Inventory exact sources, full archives and dependent deltas first, especially A-WALL-002. Compare each to recorded SHA-256 values. Use verified local copies first. Check bandwidth before fetching historical LFS objects. Keep original paths, rights and dependencies, record each new asset commit and digest in a review branch, and prove a clean Godot import before switching any reference. Preserve all originals and holds.

For partial setup, inspect sudo docker compose ps from the installed directory and local service logs privately. Never rerun over existing data. To pause, run docker compose stop from the installation as root. Resume using docker compose up -d. Do not remove volumes or directories. No changes to main or production are needed to stop this pilot.
