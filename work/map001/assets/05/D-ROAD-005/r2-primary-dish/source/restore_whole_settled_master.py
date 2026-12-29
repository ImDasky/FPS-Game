"""Offline lossless full source reconstruction; usage: restore_whole_settled_master.py EXACT_PALMER_ZIP WICKMARSH_R1_ZIP WICKMARSH_SETTLED_ZIP NEW_BLEND. R1 is already a necessary game dependency (the five unchanged original mesh roles); no fallback to a remote URL, charge, or regeneration."""
from pathlib import Path
import sys,json,hashlib,tempfile,subprocess,zipfile
palmer,r1,r2,out=map(Path,sys.argv[1:5]);assert not out.exists();sha=lambda b:hashlib.sha256(b).hexdigest()
with tempfile.TemporaryDirectory()as tdir:
 t=Path(tdir)
 with zipfile.ZipFile(palmer)as z:assert z.testzip() is None;orig=z.read('source/D-ROAD_CURVE-001-Palmer-Editable.blend')
 assert sha(orig)=='d7f1b9799089f92a31612e5c2ef41a73f313a38d3635a55607e9566c0fc469d6';prev=t/'Palmer';prev.write_bytes(orig)
 for i,(zpath,delta) in enumerate([(r1,'source/Wickmarsh-from-exact-Palmer.zstpatch'),(r2,'source/Wickmarsh-R2-from-original-R1.zstpatch')]):
  with zipfile.ZipFile(zpath)as z:
   assert z.testzip() is None;info=json.loads(z.read('CUSTODY.json'));b=z.read(delta);assert sha(b)==info['members'][delta]['sha256']
   for n,x in info['members'].items():
    body=z.read(n);assert sha(body)==x['sha256'] and len(body)==x['bytes'],n
   patch=t/f'patch{i}';patch.write_bytes(b);nextfile=t/f'new{i}';subprocess.run(['zstd','-q','-d','--patch-from='+str(prev),str(patch),'-o',str(nextfile)],check=True);b=nextfile.read_bytes();assert sha(b)==info['whole_master']['sha256'] and len(b)==info['whole_master']['bytes'];prev=nextfile
 out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b);print('Whole preserved original R2 master',len(b),sha(b))
