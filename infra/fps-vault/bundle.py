"""Build the offline source bundle. Container images are pulled during installation."""
import hashlib
from pathlib import Path

base = Path(__file__).resolve().parent
output = base.parent / 'releases' / 'fps-debian.sh'
parts = ["""#!/usr/bin/env bash
set -euo pipefail
umask 077
if [[ $EUID != 0 && ${1:-} != --check ]]; then echo 'Use sudo bash fps-debian.sh or bash fps-debian.sh --check'; exit 1; fi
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
[[ $# == 1 ]] || { echo "Pass the verified drive UUID"; exit 1; }
test -d /srv
bash setup.sh /srv "$1"
cp README.md /srv/fps-vault/
cd /srv/fps-vault
docker compose ps
echo 'Pilot installed. Initial credentials in /srv/fps-vault/first-login.txt. Keep them private.'
""")
output.parent.mkdir(exist_ok=True)
output.write_text(''.join(parts))
print(hashlib.sha256(output.read_bytes()).hexdigest(), output.name)
