"""Stage exact existing shared dependencies from authorized checkout/retained local archive, not a paid or private network request. No overwrite of nonmatching bytes."""
import argparse,hashlib,json,zipfile,os,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--checkout',type=Path,required=True);p.add_argument('--retained-foundation-zip',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--link-blender-textures',action='store_true');k=p.parse_args()
here=Path(__file__).resolve().parent;reg=json.loads((here/'shared-dependency-register.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest()
def put(p,b,h):
 assert sha(b)==h,p;p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists():assert sha(p.read_bytes())==h,p
 else:p.write_bytes(b)
for n,v in reg['shared_photographic_texture_bodies'].items():
 src=k.checkout/v['canonical_ordinary_repository_path'];b=src.read_bytes();assert sha(b)==v['sha256']
 out=k.out/'textures'/n;out.parent.mkdir(exist_ok=True,parents=True)
 if out.exists():assert sha(out.read_bytes())==v['sha256']
 else:
  try:os.link(src,out)
  except OSError:put(out,b,v['sha256'])
 if k.link_blender_textures:
  dst=here/'textures'/n;dst.parent.mkdir(exist_ok=True,parents=True)
  if dst.exists():assert sha(dst.read_bytes())==v['sha256']
  else:
   try:os.link(out,dst)
   except OSError:shutil.copyfile(out,dst)
for n,v in reg['shared_helper_sources'].items():
 assert sha((k.checkout/v['canonical_ordinary_repository_path']).read_bytes())==v['sha256'],n
for n,v in reg['shared_native_host'].items():
 paths=v['canonical_ordinary_repository_paths'];available=next((k.checkout/p for p in paths if (k.checkout/p).is_file()),None)
 if available is None:raise FileNotFoundError((n,paths))
 put(k.out/'native-host'/n,available.read_bytes(),v['sha256'])
for n,v in reg['shared_optional_neutral_profile']['actual_live_branch_ordinary_resource_readback_pins'].items():
 src=k.checkout/v['canonical_ordinary_repository_path'];put(k.out/'shared_briarmere_r21'/n,src.read_bytes(),v['sha256'])
f=reg['retained_original_stock_capsule'];assert k.retained_foundation_zip.stat().st_size==f['bytes'] and sha(k.retained_foundation_zip.read_bytes())==f['sha256']
with zipfile.ZipFile(k.retained_foundation_zip)as z:
 for n,v in f['actual_stock_game_members'].items():put(k.out/n,z.read(v['zip_member']),v['sha256'])
print('All requested existing shared source dependency bodies matched by SHA; no new duplicate archive payload.')
