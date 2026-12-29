"""Build a native test project from named ordinary Git bodies at one verified checkout. No network/push. Every source blob and SHA is checked. Usage: python rehydrate_native.py path/to/runtime-files.json /path/to/repo /new/host; godot --headless --editor --path /new/host --import; then run res://verify_valwen.gd with an output JSON argument."""
from pathlib import Path
import json,hashlib,sys
manifest,root,host=map(Path,sys.argv[1:]);rr=json.loads(manifest.read_text())['runtime_files']
for x in rr:
 src=root/x['repository_path'];b=src.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];q=host/x['godot_path'];q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(b)
print('VALWEN AUTHENTIC REPLAY',len(rr))
