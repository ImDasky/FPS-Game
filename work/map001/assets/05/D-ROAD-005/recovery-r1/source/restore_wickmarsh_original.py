"""Restore the complete original editable source using the exact archived Palmer R2 data as lossless storage dictionary. Locally offline; no paid hosting or authentication needed. Native GLBs are full, separately extractable bytes in this capsule. Do not run on unrelated archives."""
from pathlib import Path
import sys,zipfile,tempfile,json,hashlib,subprocess
src,cap,out=map(Path,sys.argv[1:4]);sha=lambda b:hashlib.sha256(b).hexdigest();assert not out.exists()
with zipfile.ZipFile(src)as base,zipfile.ZipFile(cap)as new,tempfile.TemporaryDirectory()as tdir:
 t=Path(tdir);assert base.testzip() is None and new.testzip() is None;meta=json.loads(new.read('CUSTODY.json'));b=base.read('source/D-ROAD_CURVE-001-Palmer-Editable.blend');assert sha(b)==meta['base']['blend_sha256'];(t/'base').write_bytes(b)
 for name,pin in meta['members'].items():
  body=new.read(name);assert (len(body),sha(body))==(pin['bytes'],pin['sha256']),name
 patch=new.read('source/Wickmarsh-from-exact-Palmer.zstpatch');(t/'patch').write_bytes(patch);q=t/'whole.blend'
 subprocess.run(['zstd','-q','-d','--patch-from='+str(t/'base'),str(t/'patch'),'-o',str(q)],check=True);body=q.read_bytes();assert (len(body),sha(body))==(meta['whole_master']['bytes'],meta['whole_master']['sha256']);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(body);print('Verified whole original Wickmarsh source',len(body),sha(body))
