# Debian Git and LFS storage pilot

Debian runs one Gitea container. It handles logins, Git operations, file transfers and normal maintenance. Its embedded SQLite metadata and configuration live on the system disk. Repositories and LFS objects live on the asset drive. Actions and repository code indexing are disabled. There is no worker, dispatcher, build service or task database in this installer. The earlier SQL files and manifest converter in the branch are historical experiments and are excluded from the release.

## Fresh install

Review the bundle in infra/releases/fps-debian.sh, generated with python3 infra/fps-vault/bundle.py. Do not run over an existing installation. Identify the disk with lsblk -f and inspect contents before mounting. Never assume a disk is empty. Mount the intended filesystem persistently by UUID at /mnt/game-storage. Confirm with findmnt -M /mnt/game-storage. Use a dedicated root-owned ext4, xfs or btrfs mount with no group or other write access. The installer checks for a matching UUID, a separate filesystem, at least 100 GiB available on the drive and 80 GiB on /srv. These are pilot preflight margins, not quotas. No formatting or partitioning is performed.

On a trusted Debian host with local rootful Docker 28+, Compose, Python 3, curl and OpenSSL, check the release digest against the supplied value. Run bash fps-debian.sh --check for shell syntax only. Then run sudo bash fps-debian.sh YOUR_VERIFIED_FILESYSTEM_UUID. The installer pins the pulled image digest and creates /srv/fps-vault and /mnt/game-storage/fps-vault. Read the login locally with sudo cat /srv/fps-vault/first-login.txt. Change the fpsowner password and remove that temporary credential file. Keep credentials private. Stop Compose before unmounting. The UUID check runs at install and backup, not continuously. The asset bind mount disables automatic folder creation.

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
