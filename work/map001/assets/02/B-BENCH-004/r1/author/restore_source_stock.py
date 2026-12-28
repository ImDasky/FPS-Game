"""Stage the exact original reusable project stock; fail on missing or changed bytes before rebuilding geometry or finishes."""
from pathlib import Path
import json,hashlib,sys
r=Path(__file__).resolve().parents[1];repo=Path(sys.argv[1]);out=r/'stock';out.mkdir(exist_ok=True)
for v in json.loads((r/'proof/registered-donors.json').read_text())['sources']:
 p=repo/v['repository_path'];b=p.read_bytes();assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'];d=out/v['filename']
 if d.exists() and d.read_bytes()!=b:raise ValueError('Will not overwrite '+str(d))
 if not d.exists():d.write_bytes(b)
print('All registered donor sources verified.')
