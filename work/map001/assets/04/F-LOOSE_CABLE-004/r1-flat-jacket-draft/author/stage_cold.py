"""Create a fresh actual original source/material/receiver fixture; import candidate with its explicit precise sidecars from the first cold import. No copied production stock."""
from pathlib import Path
import json,tempfile,os,hashlib
P=Path(__file__).resolve().parents[1];s=json.load(open(P/'author/source-pins.json'));stock=Path(os.environ['MEREWICK_ORIGINAL_STOCK']);receiver=Path(os.environ['MEREWICK_ORIGINAL_RECEIVER']);root=Path(tempfile.mkdtemp(prefix='merewick-cold-native-'));(root/'home').mkdir();(root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Merewick exact source cold validation"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
def place(src,k,r):
 b=src.read_bytes();assert len(b)==r['bytes']and hashlib.sha256(b).hexdigest()==r['sha256'];p=root/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
for r in s['donor_pins']:place(stock/r['path'],r['path'],r)
for r in s['receiver_pins']:place(receiver/r['fixture'],r['fixture'].replace('threshold/','host/',1) if r['fixture'].startswith('threshold/')else r['fixture'].removeprefix('donors/'),r)
print(str(root),flush=True)
