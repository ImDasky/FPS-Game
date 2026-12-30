from pathlib import Path
import tempfile,shutil,subprocess,json,os,hashlib
p=Path(__file__).resolve().parents[1];checkout=Path(os.environ['KARSWELL_STOCK_ROOT']);receiver=Path(os.environ['KARSWELL_RECEIVER_DIR']);pins=json.load(open(p/'author/source-pins.json'))['shared_files'];rp=json.load(open(p/'author/receiver-pins.json'))['files']
def exact(f,r):
 b=f.read_bytes();assert len(b)==r['bytes']and hashlib.sha256(b).hexdigest()==r['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'],f
 return b
for lab,a in [('canonical','work/map001/assets'),('reloc','test/cold/another/assets')]:
 for use in [False,True]:
  name=lab+('-receiver'if use else'-flat')
  with tempfile.TemporaryDirectory(prefix='karswell-native-')as td:
   root=Path(td);home=root/'home';home.mkdir();loc=a+'/04/F-TWISTED_METAL-005/r1/production';(root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Karswell original source fragment"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
   for r in pins:
    path=r['path'];f=receiver/'donors/textures'/Path(path).name if r.get('materialized_from_exact_existing_receiver') else checkout/path;data=exact(f,r);target=root/a/path.split('/assets/')[1];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);rel=target.relative_to(root).as_posix();target.with_suffix(target.suffix+'.import').write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\nsource_file="res://'+rel+'"\n\n[params]\ncompress/mode=0\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n')
   if use:
    for r in rp:exact(receiver/r['fixture'],r)
    shutil.copytree(receiver/'threshold',root/'host');shutil.copytree(receiver/'donors',root,dirs_exist_ok=True)
   shutil.copytree(p/'production',root/loc);shutil.copyfile(p/'author/verify.gd',root/'verify.gd');env=dict(os.environ,KARSWELL_PATH='res://'+loc,KARSWELL_RECEIVER='1'if use else'0',HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1')
   for cmd in [['--editor','--import','--quit'],['--script','res://verify.gd']]:
    z=subprocess.run(['godot','--headless','--path',str(root),*cmd],env=env,capture_output=True,text=True,timeout=240)
    if 'KARSWELL_RESULT 'in z.stdout:
     j=json.loads(next(x.removeprefix('KARSWELL_RESULT ')for x in z.stdout.splitlines()if x.startswith('KARSWELL_RESULT ')));(p/'proof'/f'{name}.json').write_text(json.dumps(j,indent=2)+'\n');print(name,j['count'],j['failed'],flush=True)
    if z.returncode or 'ERROR:'in z.stderr:print(z.returncode,(z.stdout+z.stderr)[-4500:]);raise SystemExit(3)
