"""Restore only the five original signed-off scan inputs from the public provider. SHA and size gates before any destination write. Usage: python source/recover_ceramic.py FRESH_MATERIAL_HOST. Data paths exactly match Godot's established project material."""
from pathlib import Path
import sys,json,hashlib
from urllib.request import Request,urlopen
r=Path(__file__).resolve().parent;d=Path(sys.argv[1]);d.mkdir(exist_ok=False,parents=True);t=d/'textures';t.mkdir()
for f in json.loads((r/'source-file-recovery.json').read_text())['files']:
 b=urlopen(Request(f['public_source_url'],headers={'User-Agent':'Map001 existing original CC0 scan recovery'}),timeout=90).read()
 assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256'] and hashlib.md5(b).hexdigest()==f['md5'] and b.startswith(b'\x89PNG\r\n\x1a\n');(t/f['production']).write_bytes(b)
(d/'MAT_URB_Ceramic_Warm_001.tres').write_bytes((r/'canonical-ceramic.tres').read_bytes())
