"""Recover detached Godot test host solely from pinned ordinary repository sources and dependencies, without any local donor workspace."""
from pathlib import Path
import json,hashlib,sys
r=Path(__file__).resolve().parents[1];repo=Path(sys.argv[1]);out=Path(sys.argv[2])
for v in json.loads((r/'proof/runtime-files.json').read_text())['runtime_files']:
 p=repo/v['repository_path'];b=p.read_bytes();assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'];d=out/v['godot_path'];d.parent.mkdir(parents=True,exist_ok=True)
 if d.exists() and d.read_bytes()!=b:raise ValueError('Will not overwrite '+str(d))
 if not d.exists():d.write_bytes(b)
print('Canonical Nerlow native dependency graph verified.')
