"""Restore the entire original Darrow Blender source from the already-verified Palmer R2 base master and this new capsule. All six game GLBs are complete in the capsule even without the base; photographed image bytes derive from the actual twelve inherited PBR maps. No network or LFS needed."""
from pathlib import Path
import argparse,zipfile,hashlib,json,tempfile,subprocess
sha=lambda b:hashlib.sha256(b).hexdigest();p=argparse.ArgumentParser()
for k in ('palmer-original','darrow-original','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();assert not a.out.exists()
with zipfile.ZipFile(a.palmer_original)as orig,zipfile.ZipFile(a.darrow_original)as capsule,tempfile.TemporaryDirectory()as tmp:
 t=Path(tmp);assert orig.testzip()is None and capsule.testzip()is None;master=orig.read(next(p for p in orig.namelist()if p.endswith('.blend')));assert sha(master)=='d7f1b9799089f92a31612e5c2ef41a73f313a38d3635a55607e9566c0fc469d6';(t/'base.blend').write_bytes(master);reg=json.loads(capsule.read('CUSTODY.json'))
 for f,proof in reg['members'].items():
  b=capsule.read(f);assert len(b)==proof['bytes']and sha(b)==proof['sha256']
 (t/'full.zst').write_bytes(capsule.read('source/Darrow-full-master.zstpatch'));subprocess.run(['zstd','-q','-d','--patch-from='+str(t/'base.blend'),str(t/'full.zst'),'-o',str(t/'darrow.blend')],check=True);b=(t/'darrow.blend').read_bytes();assert len(b)==reg['standalone_whole_master']['bytes']and sha(b)==reg['standalone_whole_master']['sha256'];a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_bytes(b);print('Exact stand-alone Darrow source restored:',len(b),sha(b))
