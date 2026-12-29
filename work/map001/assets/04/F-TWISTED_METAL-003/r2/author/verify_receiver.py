from pathlib import Path
import os,shutil,json,subprocess,tempfile
p=Path(__file__).resolve().parents[1];h=Path(os.environ['KELLSWICK_RECEIVER']).resolve()
for name,loc in [('canonical','work/map001/assets/04/F-TWISTED_METAL-003/r2/production'),('reloc','isolated/native/test/production')]:
 with tempfile.TemporaryDirectory(prefix='kellswick-actual-')as tmp:
  root=Path(tmp);home=root/'home';home.mkdir();env=dict(os.environ,KELLSWICK_PATH='res://'+loc,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1')
  (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Kellswick native validation"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  shutil.copytree(p/'production',root/loc,ignore=shutil.ignore_patterns('interchange'));(root/'proof').mkdir();shutil.copyfile(p/'author/verify_receiver.gd',root/'verify.gd');shutil.copytree(h/'threshold',root/'host');shutil.copytree(h/'donors',root,dirs_exist_ok=True)
  for f in ((p/'proof').glob('*')):
   if f.suffix in('.obj','.json'):shutil.copyfile(f,root/'proof'/f.name)
  for f in (root/loc/'maps').glob('*.png'):
   f.with_suffix('.png.import').write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\nsource_file="res://'+loc+'/maps/'+f.name+'"\n\n[params]\ncompress/mode=0\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n')
  for tag,args in [('import',['--editor','--import','--quit']),('verify',['--script','res://verify.gd'])]:
   res=subprocess.run(['godot','--headless','--path',str(root),*args],env=env,capture_output=True,text=True,timeout=120)
   if False:
    for f in (root/loc/'maps').glob('*.png.import'):shutil.copyfile(f,p/'production/maps'/f.name)
   if tag=='verify'and 'KELLSWICK_RESULT 'in res.stdout:
    j=json.loads(next(l.removeprefix('KELLSWICK_RESULT ')for l in res.stdout.splitlines()if l.startswith('KELLSWICK_RESULT ')));(p/'proof'/(name+'-receiver-native.json')).write_text(json.dumps(j,indent=2)+'\n');print(name+' receiver',j['count'],j['failed'],j['actual'],flush=True)
   if res.returncode or 'ERROR:'in res.stderr:print(tag,res.returncode,(res.stdout+res.stderr)[-1700:]);raise SystemExit(2)
