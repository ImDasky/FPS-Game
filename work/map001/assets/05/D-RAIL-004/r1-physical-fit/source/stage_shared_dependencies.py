"""Stage existing exact ordinary shared material and retained true stock sidewalk sources. No network or paid storage and no rewrite of mismatched local files."""
from pathlib import Path
import argparse,json,hashlib,zipfile,os,shutil
a=argparse.ArgumentParser();a.add_argument('--checkout',type=Path,required=True);a.add_argument('--stock-foundation-zip',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--link-editable-textures',action='store_true');k=a.parse_args()
here=Path(__file__).resolve().parent;d=json.loads((here/'shared-dependencies.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest();stock=d['original_stock_dependency_register']
def place(p,src,h):
 b=src.read_bytes();assert sha(b)==h,p;p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists():assert sha(p.read_bytes())==h
 else:
  try:os.link(src,p)
  except OSError:p.write_bytes(b)
for n,v in d['shared_zinc_maps'].items():
 src=k.checkout/v['canonical_ordinary_repository_path'];p=k.out/'textures'/n;place(p,src,v['sha256'])
 if k.link_editable_textures:place(here/'textures'/n,src,v['sha256'])
for n,v in stock['concrete_source_maps'].items():place(k.out/'textures'/n,k.checkout/v['canonical_ordinary_repository_path'],v['sha256'])
for n,v in stock['native_host'].items():
 paths=v['canonical_ordinary_repository_paths'];src=next((k.checkout/a for a in paths if (k.checkout/a).is_file()),None);assert src is not None,n;place(k.out/'native-host'/n,src,v['sha256'])
zinc=d['canonical_zinc_material'];f=k.checkout/zinc['path'];b=f.read_bytes();assert len(b)==zinc['bytes'] and hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()==zinc['git_blob'];place(k.out/'native-host'/f.name,f,sha(b))
assert sha(k.stock_foundation_zip.read_bytes())==stock['archive_sha256']
with zipfile.ZipFile(k.stock_foundation_zip)as z:
 for n,v in stock['members'].items():
  b=z.read(v['zip_member']);assert sha(b)==v['sha256'];p=k.out/n;p.parent.mkdir(exist_ok=True,parents=True)
  if p.exists():assert sha(p.read_bytes())==v['sha256']
  else:p.write_bytes(b)
print('Verified existing exact shared zinc maps/native stock source/receiver dependencies; unchanged sources only.')
