"""Build the offline source bundle. Container images are pulled during installation."""
import hashlib
from pathlib import Path

base = Path(__file__).resolve().parent
output = base.parent / 'releases' / 'fps-debian.sh'
parts = ["""#!/usr/bin/env bash
set -euo pipefail
umask 077
if [[ $EUID != 0 && ${1:-} != --check && ${1:-} != --inspect ]]; then echo 'Use sudo bash fps-debian.sh or bash fps-debian.sh --check'; exit 1; fi
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
cd "$stage"
"""]
for name in ['drive.sh','compose.yaml','setup.sh','backup.sh','README.md']:
    body = (base/name).read_text()
    assert body.endswith('\n') and 'END_FPS_ITEM' not in body
    parts.append(f"cat > {name} <<'END_FPS_ITEM'\n{body}END_FPS_ITEM\n")
parts.append("""for script in *.sh; do bash -n "$script"; done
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
""")
output.parent.mkdir(exist_ok=True)
output.write_text(''.join(parts))
print(hashlib.sha256(output.read_bytes()).hexdigest(), output.name)
