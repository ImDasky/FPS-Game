"""Recreate one true native derivative in a clean host from exact preserved Git bytes. Does not fetch missing assets, silently overwrite or assume private backups are in Git LFS."""
import hashlib,json,sys
from pathlib import Path
r=Path(__file__).resolve().parents[1];repo=Path(sys.argv[1]);out=Path(sys.argv[2]);rows=json.loads((r/'proof/runtime-files.json').read_text())['runtime_files'];n=0
for q in rows:
 b=(repo/q['repository_path']).read_bytes();assert len(b)==q['bytes'] and hashlib.sha256(b).hexdigest()==q['sha256'];t=out/q['godot_path'];t.parent.mkdir(parents=True,exist_ok=True)
 if t.exists()and t.read_bytes()!=b:raise ValueError('Refusing to change differing host file '+str(t))
 if not t.exists():t.write_bytes(b)
 n+=len(b)
print('REGISTERED_THORNMERE',len(rows),n)
