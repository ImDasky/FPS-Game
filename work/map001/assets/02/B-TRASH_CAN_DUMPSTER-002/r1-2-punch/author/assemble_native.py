"""Assemble the complete verified R1.2 Godot host from the existing repository. Dependencies are pinned by exact body size and SHA-256, including unchanged assets from original R1. Never overwrite an unrelated project file."""
from pathlib import Path
import sys,hashlib,json,shutil
root=Path(sys.argv[1]);host=Path(sys.argv[2]);R=Path(__file__).resolve().parents[1];reg=json.loads((R/'proof/runtime-files.json').read_text());host.mkdir(exist_ok=True,parents=True)
for v in reg['runtime_files']:
 p=root/v['repository_path'];b=p.read_bytes();assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'],v['repository_path']
 t=host/v['godot_path'];t.parent.mkdir(exist_ok=True,parents=True)
 if t.exists() and t.read_bytes()!=b:raise ValueError('Different existing native resource; choose a clean host: '+str(t))
 if not t.exists():shutil.copyfile(p,t)
print('FENWICK_PINNED_NATIVE_HOST',len(reg['runtime_files']))
