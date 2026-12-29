"""Exact private, lossless offline archive for the four native meshes and whole editable source. Ordinary Git does not transport LFS-matched objects via different extensions. Verify recovered bytes, not a pointer."""
from pathlib import Path
import sys,zipfile,subprocess,tempfile,json,hashlib
r,base,cap=map(Path,sys.argv[1:4]);sha=lambda b:hashlib.sha256(b).hexdigest();out=r/'source/Henshaw-Editable.blend';digest=lambda p:{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())}
with tempfile.TemporaryDirectory()as d:
 t=Path(d);patch=t/'henshaw.zstpatch';subprocess.run(['zstd','-q','-8','--patch-from='+str(base),str(out),'-o',str(patch)],check=True)
 meta={'asset':'D-INTERSECTION-002 Henshaw Cross R1; 4-way, original binder/scans and 4 reduced source roles. Original 3D sources, not an LFS publication.','whole_master':digest(out),'base':{'blend_sha256':digest(base)['sha256'],'library_file_id':'libfile_c71c71dd0d2c819181b143733885a517','private_archive_sha256':'df514a25e43cf885225f2a4771889c086935a5f4318f955c2b04cda08d63330d'},'members':{}}
 members={'source/Henshaw-from-exact-Palmer.zstpatch':patch};members.update({str(f.relative_to(r)):f for f in sorted((r/'production').glob('*.glb'))+sorted((r/'source').glob('*.py'))+list((r/'production').glob('*.json'))});meta['members']={k:digest(f)for k,f in members.items()}
 with zipfile.ZipFile(cap,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  for n,f in members.items():z.write(f,n)
  z.writestr('CUSTODY.json',json.dumps(meta,indent=2)+'\n')
 with zipfile.ZipFile(cap)as z:
  assert z.testzip()is None
  for n,f in members.items():assert z.read(n)==f.read_bytes(),n
 subprocess.run(['zstd','-q','-d','--patch-from='+str(base),str(patch),'-o',str(t/'fresh.blend')],check=True);assert (t/'fresh.blend').read_bytes()==out.read_bytes()
 print('WHOLE',meta['whole_master'],'ARCHIVE',digest(cap),'MEMBERS',len(members)+1)
