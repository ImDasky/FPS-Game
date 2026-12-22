"""Rebuild site 05 / Relay using the original pinned geometry/material generators.
Use only for the bounded source-rebuilt fallback, never to claim recovery of the original .blend bytes.
Example: python3 rebuild_source.py --repo /path/to/pinned-repo --out /new/private/scratch-dir
Requires Blender 4.3.2, Python with NumPy, SciPy, Pillow; all scripts are verified before running.
"""
import argparse,hashlib,json,os,platform,shutil,subprocess,sys
from pathlib import Path
import numpy as np,scipy,PIL
from PIL import Image
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def oid(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def one_replace(f,a,b):
 s=f.read_text();assert s.count(a)==1,(f,'unexpected pinned structure');f.write_text(s.replace(a,b))
P=argparse.ArgumentParser();P.add_argument('--repo',required=True,type=Path);P.add_argument('--out',required=True,type=Path);P.add_argument('--blender',default='blender');P.add_argument('--threads',type=int,default=3)
a=P.parse_args();repo=a.repo.resolve();root=a.out.resolve()
assert root!=repo and not root.exists(),'Choose a new, unused scratch directory.'
pins=json.loads((Path(__file__).resolve().parent/'source-pins.json').read_text())
for rel,digest in pins['source_git_blobs'].items():
 f=repo/rel
 assert f.is_file() and oid(f.read_bytes())==digest,(rel,'source pin mismatch')
version=subprocess.check_output([a.blender,'--version'],text=True).splitlines()[0]
assert version=='Blender 4.3.2',version
out=root/'generated';logs=root/'reports';logs.mkdir(exist_ok=False,parents=True)
for rel in pins['source_git_blobs']:
 f=out/rel;f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(repo/rel,f)
for sub in ('Workshop/records','Range/contact/plates'):(out/sub).mkdir(parents=True,exist_ok=True)
b=[a.blender,'-b'];t=['-t',str(a.threads),'--python-exit-code','1','-P']
env=os.environ.copy();env['OMP_NUM_THREADS']=str(a.threads);env['OPENBLAS_NUM_THREADS']='1'
def step(name,args):
 with (logs/(name+'.log')).open('w') as log:subprocess.run(args,cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True,env=env)
one_replace(out/'Workshop/kit.py',' R.seed(790+idx)'," if tag != '05': continue  # mirror only the source dependency for this site\n R.seed(790+idx)")
one_replace(out/'Range/contact/lab.py',",'save','clay','clay-right','clay-raking','main','grazing','flat-clay','flat'",",'save'")
step('01-forge',b+['--factory-startup']+t+['Workshop/kit.py'])
# Catalog previews are not inputs to Landmark / Equipment geometry. Use verified upstream collection construction, without image previews.
(out/'Workshop/Forge-Library.blend').symlink_to('Industrial-Kit.blend')
step('02-site',b+['--factory-startup']+t+['Range/build.py','--','05'])
source=json.loads((repo/'Range/records/assets.json').read_text()); select={k:v for k,v in source.items() if k.startswith('05 ')}
made=json.loads((out/'Range/records/assets.json').read_text());assert len(select)==15 and select==made
step('03-data',[sys.executable,'Range/contact/form.py'])
fields={};maps={}
for n,h in pins['height_sha256'].items():
 d=out/'Range/contact/data'/n;fields[n]=sha(d/'mesh.f32');assert fields[n]==h,(n,'height differs from signed LFS object, stop')
 for name in ['model.json','color.png','micro.png','roughness.png']:
  raw=repo/'Range/contact/data'/n/name
  if name!='model.json':
   mx=int(np.max(np.abs(np.asarray(Image.open(raw),dtype=np.int16)-np.asarray(Image.open(d/name),dtype=np.int16))))
   maps[n+'/'+name]=mx;assert mx==0,(n,name,'generated pixel mismatch')
  else:assert (d/name).read_bytes()==raw.read_bytes()
  shutil.copyfile(raw,d/name)  # remove even lossless PNG-encoder differences
step('04-masters',b+['--factory-startup']+t+['Range/contact/lab.py','--'])
step('05-fit',b+['Range/Environments.blend']+t+['Range/contact/crossing.py'])
step('06-probe',b+['Range/contact/Relay.blend']+t+['Range/contact/probe.py'])
actual=out/'Range/contact/proof.json';assert actual.read_bytes()==(repo/'Range/contact/proof.json').read_bytes()
scene=out/'Range/contact/Relay.blend'
summary=dict(source_revision=pins['upstream_commit'],source_regenerated=True,original_lfs_recovered=False,sha256=sha(scene),bytes=scene.stat().st_size,
   canonical_lfs_expected=pins['canonical_relay'],registered_site05_collections=len(select),heights_sha256=fields,generated_vs_archived_png_max_channel_error=maps,
   loaded_pngs='Original Git blob bytes',probe_json_sha256=sha(actual),probe_matches_canonical_bytes=True,blender=version,numpy=np.__version__,scipy=scipy.__version__,pillow=PIL.__version__,python=platform.python_version(),platform=platform.platform())
(logs/'reproduction.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
