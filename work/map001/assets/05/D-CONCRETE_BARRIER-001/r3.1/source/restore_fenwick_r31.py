"""Recover the entire exact Fenwick R3.1 editable from two already preserved private source files. The optimized, cap-corrected near/far GLBs are complete individually in the R3.1 capsule. No service, token, or LFS space needed."""
from pathlib import Path
import hashlib,argparse,zipfile,json,subprocess,tempfile
sha=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser()
for k in ['original-r1','exact-r31','out']:p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();assert not a.out.exists()
with zipfile.ZipFile(a.original_r1)as za,zipfile.ZipFile(a.exact_r31)as zb,tempfile.TemporaryDirectory()as td:
 t=Path(td);assert za.testzip()is None and zb.testzip()is None;master=za.read('source/D-CONCRETE_BARRIER-001-Fenwick-Editable.blend');assert sha(master)=='dfc4ad3aecd639dc0fd92b4c5cfa7b8e3b36322963b73545a23156337284aba9';(t/'original.blend').write_bytes(master);report=json.loads(zb.read('CUSTODY.json'));delta=zb.read('source/complete-editable.zstpatch');assert sha(delta)==report['members']['source/complete-editable.zstpatch']['sha256'];(t/'edit.zst').write_bytes(delta)
 for member,signature in report['members'].items():
  v=zb.read(member);assert len(v)==signature['bytes'] and sha(v)==signature['sha256']
 subprocess.run(['zstd','-q','-d','--patch-from='+str(t/'original.blend'),str(t/'edit.zst'),'-o',str(t/'unpacked.blend')],check=True);body=(t/'unpacked.blend').read_bytes();assert len(body)==report['restored_full_editable']['bytes'] and sha(body)==report['restored_full_editable']['sha256'];a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_bytes(body);print('Restored complete original:',len(body),sha(body))
