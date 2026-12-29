"""Offline whole editable original source restoration from exact archived Palmer R2 source and exact already-durable original 2K Asphalt033 height PNG. No paid LFS upload, no reconstructed approximation."""
import hashlib,sys,zipfile,tempfile,subprocess,json
from pathlib import Path
base,photo,archive,out=map(Path,sys.argv[1:5]);assert not out.exists();sha=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(base)as z,zipfile.ZipFile(archive)as n,tempfile.TemporaryDirectory()as d:
 assert z.testzip()is None and n.testzip()is None;m=json.loads(n.read('CUSTODY.json'));orig=z.read('source/D-ROAD_CURVE-001-Palmer-Editable.blend');h=photo.read_bytes();assert sha(orig)==m['base_original_palmer_master_sha256'] and sha(h)==m['original_asphalt_height_sha256'];t=Path(d);dic=t/'dict';dic.write_bytes(orig+h);assert sha(dic.read_bytes())==m['combined_dictionary_sha256']
 for key,x in m['members'].items():
  b=n.read(key);assert len(b)==x['bytes'] and sha(b)==x['sha256']
 p=t/'patch';p.write_bytes(n.read('source/Wrenwick-from-Palmer-and-original-height.zstpatch'));raw=t/'whole.blend';subprocess.run(['zstd','-q','-d','--patch-from='+str(dic),str(p),'-o',str(raw)],check=True);body=raw.read_bytes();assert len(body)==m['whole_master']['bytes'] and sha(body)==m['whole_master']['sha256'];out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(body);print('Exact Wrenwick editable recovery',len(body),sha(body))
