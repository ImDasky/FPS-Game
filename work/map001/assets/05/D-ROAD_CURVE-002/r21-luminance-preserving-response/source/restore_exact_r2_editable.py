"""Restore exact actual R2 edited Blender source from retained R1 source + tiny unique material-source binary patch and already existing exact photograph files. No LFS or network."""
import argparse,json,hashlib,subprocess,zipfile,os,shutil
from pathlib import Path
a=argparse.ArgumentParser();a.add_argument('--r1-source-archive',type=Path,required=True);a.add_argument('--shared-foundation',type=Path,required=True);a.add_argument('--out',type=Path,required=True);k=a.parse_args()
here=Path(__file__).resolve().parent;root=here.parent;rec=json.loads((root/'evidence/exact-R2-source-delta-reconstruction.json').read_text());proof=json.loads((root/'evidence/actual-editable-R2-source-proof.json').read_text());r=rec['records'];sha=lambda b:hashlib.sha256(b).hexdigest()
def verify(p,n):
 b=p.read_bytes();v=r[n];assert len(b)==v['bytes'] and sha(b)==v['sha256'],(p,n)
def put(p,b):
 if p.exists():assert sha(p.read_bytes())==sha(b),p
 else:p.write_bytes(b)
k.out.mkdir(parents=True,exist_ok=True);base=k.out/'exact-R1-compressed-source.blend';raw=k.out/'exact-R1-uncompressed-base.blend';dst=k.out/'Briarmere-R2-Editable.blend'
assert sha(k.r1_source_archive.read_bytes())=='f69553450ef0eb8b7d42eae9595580a36841e5817a28180e393ded5e88c53e51'
with zipfile.ZipFile(k.r1_source_archive)as z:assert z.testzip() is None;put(base,z.read(rec['exact_R1_zip_member']))
verify(base,'exact_retained_R1_compressed_source')
if not raw.exists():
 with raw.open('wb')as f:subprocess.run(['zstd','-q','-d','-c',str(base)],check=True,stdout=f)
verify(raw,'exact_R1_uncompressed_base')
patch=here/'Briarmere-R2-exact-material-only-source.zstpatch';verify(patch,'unique_R2_material_source_patch')
if not dst.exists():subprocess.run(['zstd','-q','-d','--patch-from='+str(raw),str(patch),'-o',str(dst)],check=True)
verify(dst,'actual_R2_editable_source')
(k.out/'textures').mkdir(exist_ok=True)
for n,h in proof['exact_external_original_photo_hashes'].items():
 p=k.shared_foundation/'textures'/n;t=k.out/'textures'/n;assert sha(p.read_bytes())==h,n
 if t.exists():assert sha(t.read_bytes())==h,n
 else:
  try:os.link(p,t)
  except OSError:shutil.copyfile(p,t)
print('Verified exact whole real R2 editable:',dst,dst.stat().st_size,sha(dst.read_bytes()))
