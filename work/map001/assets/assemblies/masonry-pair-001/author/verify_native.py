"""Paired masonry dependency and native receiving QA directly from existing exact retained ZIP bodies. No donor mesh or texture duplication into the supplemental deliverable; no Git writes. Cold positive canonical/relocated and flat/real receiver; pinned old remote-only negative."""
from pathlib import Path
import os,json,hashlib,tempfile,shutil,zipfile,subprocess,re
P=Path(__file__).resolve().parents[1];archive_dir=Path(os.environ['MASONRY_ORIGINAL_ARCHIVES']);receiver=Path(os.environ['MASONRY_RECEIVER']);pins=json.load(open(P/'author/original-runtime-closure-pins.json'));rp=json.load(open(P/'author/receiver-pins.json'))['files'];ar={r['name']:archive_dir/r['name']for r in pins['archive_ids']};zips={}
for q in pins['archive_ids']:
 f=ar[q['name']];assert f.stat().st_size==q['size']and hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()==q['whole_sha256'];zips[q['name']]=zipfile.ZipFile(f);assert zips[q['name']].testzip()==None
for r in rp:
 f=receiver/r['fixture'];b=f.read_bytes();assert len(b)==r['bytes']and hashlib.sha256(b).hexdigest()==r['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob']
bodies={}
for r in pins['files']:
 b=zips[r['source_archive']].read(r['path']);assert len(b)==r['bytes']and hashlib.sha256(b).hexdigest()==r['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'];bodies[r['path']]=b
for z in zips.values():z.close()
def init(root):
 h=root/'home';h.mkdir();(root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Supplementary native masonry source closure"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');shutil.copyfile(P/'author/layout.json',root/'layout.json');return dict(os.environ,HOME=str(h),XDG_CONFIG_HOME=str(h/'config'),XDG_DATA_HOME=str(h/'data'),XDG_CACHE_HOME=str(h/'cache'),GODOT_SILENCE_ROOT_WARNING='1')
def call(root,env,args):return subprocess.run(['godot','--headless','--path',str(root),*args],env=env,capture_output=True,text=True,timeout=240)
def source_stage(root,assetroot,only_remote=False):
 for r in pins['files']:
  if only_remote and r['status']!='EXACT_REMOTE_BODY':continue
  path=r['path'];q=root/assetroot/path.split('/assets/')[1];q.parent.mkdir(parents=True,exist_ok=True);body=bodies[path]
  if assetroot!='work/map001/assets'and q.suffix=='.import':
   # Only engine import metadata relocated; source TSCN, TRES, OBJ and PNG bytes exactly unchanged.
   text=body.decode();text=text.replace('res://work/map001/assets/','res://'+assetroot+'/');body=text.encode()
  q.write_bytes(body)
# Deliberate actual old pinned branch remote-only cold host. Do not fill missing resources from original archive in this negative.
with tempfile.TemporaryDirectory(prefix='masonry-branch-only-old-')as td:
 root=Path(td);env=init(root);source_stage(root,'work/map001/assets',True);shutil.copyfile(P/'author/negative_branch.gd',root/'negative.gd');im=call(root,env,['--editor','--import','--quit']);v=call(root,env,['--script','res://negative.gd']);stdout=v.stdout
 assert 'MASONRY_NEGATIVE 'in stdout,(v.returncode,(stdout+v.stderr)[-3500:]);j=json.loads(next(x.removeprefix('MASONRY_NEGATIVE ')for x in stdout.splitlines()if x.startswith('MASONRY_NEGATIVE ')));assert all(not q['actual_usable'] and q['missing_runtime_original_resource_paths']for q in j['actual_native_components']);j.update({'original_remote_snapshot':pins['branch_ref'],'native_editor_exit':im.returncode,'native_probe_exit':v.returncode,'native_editor_stderr':im.stderr[-5000:],'native_load_stderr':v.stderr[-9000:],'scope':'Deliberate native negative instantiates only actual remote exact byte-matched subset from pinned historical commit. Actual original missing paths remain absent. All expected source gaps reproduced; not current-after-publish claim.'});(P/'proof/native-old-branch-only-negative.json').write_text(json.dumps(j,indent=2)+'\n');print('old pinned branch-native missing body controls',[(x['asset_id'],len(x['missing_runtime_original_resource_paths']),x['actual_usable'])for x in j['actual_native_components']],flush=True)
import sys
if "--negative-only" in sys.argv:raise SystemExit(0)
for lab,a in [('canonical','work/map001/assets'),('relocated','independent/moved/hierarchy/assets')]:
 for use in [False,True]:
  name=lab+('-receiver'if use else'-flat');
  with tempfile.TemporaryDirectory(prefix='masonry-positive-full-')as td:
   root=Path(td);env=init(root);source_stage(root,a);loc=a+'/assemblies/masonry-pair-001/production';shutil.copytree(P/'production',root/loc);shutil.copyfile(P/'author/verify.gd',root/'verify.gd');
   if use:shutil.copytree(receiver/'threshold',root/'host');shutil.copytree(receiver/'donors',root,dirs_exist_ok=True)
   env.update(MASONRY_ASSET_ROOT='res://'+a,MASONRY_ASSEMBLY='res://'+loc,MASONRY_RECEIVER='1'if use else'0');im=call(root,env,['--editor','--import','--quit']);assert im.returncode==0 and 'ERROR:'not in im.stderr,(im.returncode,(im.stdout+im.stderr)[-4000:]);v=call(root,env,['--script','res://verify.gd']);
   if 'MASONRY_RESULT ' not in v.stdout:print(v.returncode,(v.stdout+v.stderr)[-4500:]);raise SystemExit(3)
   j=json.loads(next(x.removeprefix('MASONRY_RESULT ')for x in v.stdout.splitlines()if x.startswith('MASONRY_RESULT ')));j['staged_original_source_runtime_bodies_sha256']={r['path']:r['sha256']for r in pins['files']if r['runtime_required']};(P/'proof'/f'{name}.json').write_text(json.dumps(j,indent=2)+'\n');print(name,j['count'],j['failed'],flush=True)
   if v.returncode!=0 or 'ERROR:'in v.stderr:print(v.returncode,(v.stdout+v.stderr)[-3500:]);raise SystemExit(4)
