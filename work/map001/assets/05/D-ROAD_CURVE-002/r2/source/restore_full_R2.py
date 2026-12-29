"""Restore the whole original native Darrow R2 .blend from its private capsule and the existing protected Palmer original (no R1 master needed). New near and far local repair native scene GLBs are complete file bodies here. The unaltered road/bays' six original game GLBs stay in the explicitly listed previously preserved Darrow R1 capsule."""
from pathlib import Path
import argparse,hashlib,subprocess,zipfile,tempfile,json
sha=lambda v:hashlib.sha256(v).hexdigest();p=argparse.ArgumentParser()
for k in ['palmer','reset','out']:p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();assert not a.out.exists()
with zipfile.ZipFile(a.palmer)as base,zipfile.ZipFile(a.reset)as cap,tempfile.TemporaryDirectory()as td:
 t=Path(td);assert base.testzip()is None and cap.testzip()is None;orig=base.read(next(k for k in base.namelist()if k.endswith('.blend')));assert sha(orig)=='d7f1b9799089f92a31612e5c2ef41a73f313a38d3635a55607e9566c0fc469d6';(t/'base.blend').write_bytes(orig);reg=json.loads(cap.read('CUSTODY.json'))
 for k,ev in reg['members'].items():
  b=cap.read(k);assert sha(b)==ev['sha256']and len(b)==ev['bytes']
 (t/'delta').write_bytes(cap.read('source/Darrow-R2-from-Palmer.zstpatch'));subprocess.run(['zstd','-q','-d','--patch-from='+str(t/'base.blend'),str(t/'delta'),'-o',str(t/'master')],check=True);data=(t/'master').read_bytes();assert (sha(data),len(data))==(reg['whole_source']['sha256'],reg['whole_source']['bytes']);a.out.parent.mkdir(exist_ok=True,parents=True);a.out.write_bytes(data);print('EXACT_DARROW_R2_MASTER',len(data),sha(data))
