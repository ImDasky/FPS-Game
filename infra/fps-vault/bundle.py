"""Build the offline source bundle. Container images are pulled during installation."""
import hashlib
import subprocess
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
output = base.parent / 'releases' / 'fps-debian.sh'
seed = subprocess.check_output([sys.executable, str(base/'manifest.py'), *sys.argv[1:]], text=True)
parts = ["""#!/usr/bin/env bash
set -euo pipefail
umask 077
if [[ $EUID != 0 && ${1:-} != --check ]]; then echo 'Use sudo bash fps-debian.sh or bash fps-debian.sh --check'; exit 1; fi
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
cd "$stage"
"""]
for name in ['coordinator.py','drive.sh','team.py','compose.yaml','setup.sh','queue.sql','verify-queue.sh','backup.sh','roundtrip.sh','README.md','seed.sql']:
    body = seed if name=='seed.sql' else (base/name).read_text()
    assert body.endswith('\n') and 'END_FPS_ITEM' not in body
    parts.append(f"cat > {name} <<'END_FPS_ITEM'\n{body}END_FPS_ITEM\n")
parts.append("""for script in *.sh; do bash -n "$script"; done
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
""")
output.parent.mkdir(exist_ok=True)
output.write_text(''.join(parts))
print(hashlib.sha256(output.read_bytes()).hexdigest(), output.name)
