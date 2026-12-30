"""Cold existing dependency source checkout/receiver/native assembly validation; no new donor bodies."""
from pathlib import Path
import tempfile,shutil,subprocess,json,os,hashlib
p=Path(__file__).resolve().parents[1]; checkout=Path(os.environ['HEDGEMILL_EXACT_CHECKOUT']);receiver=Path(os.environ['HEDGEMILL_RECEIVER_DIR']); pins=json.loads((p/'author/dependency-pins.json').read_text())
def exact(f,r):
 raw=f.read_bytes();assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['git_blob'],f
 return raw
for label,a in [('canonical','work/map001/assets'),('relocated','cold/independent/pilot/elsewhere/assets')]:
 for use in [False,True]:
  name=label+('-receiver'if use else '-neutral')
  with tempfile.TemporaryDirectory(prefix='hedgemill-exact-')as td:
   root=Path(td);home=root/'home';home.mkdir();loc=a+'/04/F-MIXED_GARBAGE-001/r1/production'
   (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Hedgemill actual detached source"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
   for r in pins['component_files']:
    path=r['path'];f=checkout/path;raw=exact(f,r)
    if '/production/'not in path and '/author/stock/'not in path:continue
    if f.suffix=='.import' or f.name=='project.godot':continue
    q=root/a/path.split('/assets/')[1];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
    if q.suffix=='.png':
     locpath=q.relative_to(root).as_posix();q.with_suffix('.png.import').write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\nsource_file="res://'+locpath+'"\n\n[params]\ncompress/mode=0\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n')
   for r in pins['exact_receiver_files']:exact(receiver/r['fixture'],r)
   if use:
    shutil.copytree(receiver/'threshold',root/'host');shutil.copytree(receiver/'donors',root,dirs_exist_ok=True)
   shutil.copytree(p/'production',root/loc)
   for f in ['verify.gd','layout.json']:shutil.copyfile(p/'author'/f,root/f)
   export=use and label=='canonical'
   e=dict(os.environ,HEDGEMILL_PATH='res://'+loc,HEDGEMILL_ASSETS='res://'+a,HEDGEMILL_RECEIVER='1'if use else '0',HEDGEMILL_EXPORT='1'if export else '0',HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1')
   for cmd in [['--editor','--import','--quit'],['--script','res://verify.gd']]:
    r=subprocess.run(['godot','--headless','--path',str(root),*cmd],env=e,capture_output=True,text=True,timeout=240)
    if 'HEDGEMILL_RESULT 'in r.stdout:
     j=json.loads(next(x.removeprefix('HEDGEMILL_RESULT ')for x in r.stdout.splitlines()if x.startswith('HEDGEMILL_RESULT ')))
     if export:
      b=(root/'receiver-export.json').read_bytes();j['exact_receiver_mesh_export_sha256']=hashlib.sha256(b).hexdigest();Path(os.environ['HEDGEMILL_EXPORT_PATH']).write_bytes(b)
     (p/'proof'/(name+'.json')).write_text(json.dumps(j,indent=2)+'\n');print(name,j['count'],j['failed'],flush=True)
    if r.returncode or 'ERROR:'in r.stderr:print(r.returncode,(r.stdout+r.stderr)[-6500:]);raise SystemExit(3)
