"""Materialize actual receipted native Godot surfaces into a clean working scene. The code never overwrites user edits or depends on a particular relative scratch directory."""
from pathlib import Path
import json,hashlib,sys
p=Path(__file__).resolve().parent;repo=Path(sys.argv[1]);out=Path(sys.argv[2])
def sig(b):return hashlib.sha256(b).hexdigest()
for v in json.loads((p/'proof/actual-reachable-files.json').read_text())['runtime_files']:
 n=v['godot_path'];src=repo/v['repository_path'];data=src.read_bytes();f=out/n
 if sig(data)!=v['sha256']:raise ValueError('mismatched source '+str(src))
 if f.exists() and f.read_bytes()!=data:raise ValueError('refusing to overwrite '+str(f))
 f.parent.mkdir(parents=True,exist_ok=True)
 if not f.exists():f.write_bytes(data)
print('Verified all real native fixture dependencies.')
