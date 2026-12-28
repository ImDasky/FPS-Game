from pathlib import Path
import json,hashlib,sys,shutil
d=Path(__file__).resolve().parent;native=Path(sys.argv[1]);street=Path(sys.argv[2]);out=Path(sys.argv[3]);n=Path(sys.argv[4]) if len(sys.argv)>4 else d.parent/'r1/proof/runtime-files.json';rr=json.loads(n.read_text())['runtime_files'];ss=json.loads((d/'proof/registered-street.json').read_text())['files']
def put(src,rel,want=None):
 b=src.read_bytes();assert not want or hashlib.sha256(b).hexdigest()==want;z=out/rel;z.parent.mkdir(parents=True,exist_ok=True)
 if z.exists() and z.read_bytes()!=b:raise ValueError('Nonmatching host file '+str(z))
 if not z.exists():z.write_bytes(b)
for v in rr:put(native/v['godot_path'],v['godot_path'],v['sha256'])
for v in ss:put(street/v['host_path'],v['host_path'],v['sha256'])
put(d/'verify_nerlow_walk.gd','verify_nerlow_walk.gd');print(len(rr),len(ss))
