"""Two distinct clean Godot 4.8 projects; import real source, verify native mips, surfaces and actual receiver. Source fixture recovered by Comber R6 pin helper. No display or renderer fallback."""
from pathlib import Path
import os,shutil,sys,json,subprocess,tempfile
P=Path(__file__).resolve().parents[1];H=Path(os.environ['FALLOW_HOST']).resolve()
for label,loc in [('canonical','work/map001/assets/04/F-CONCRETE-003/r2-source-recovery/production'),('reloc','extra/another/isolated/production')]:
 with tempfile.TemporaryDirectory(prefix='fallow-native-')as q:
  root=Path(q);home=root/'home';home.mkdir();env=dict(os.environ,FALLOW_PATH='res://'+loc,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_CACHE_HOME=str(home/'cache'),XDG_DATA_HOME=str(home/'data'),GODOT_SILENCE_ROOT_WARNING='1')
  (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Fallow native"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  shutil.copytree(P/'production',root/loc,ignore=shutil.ignore_patterns('interchange','*.b64part'));shutil.copytree(H/'threshold',root/'host',ignore=shutil.ignore_patterns('*.b64part'));shutil.copytree(H/'donors',root,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.b64part'));shutil.copyfile(P/'author/verify.gd',root/'verify.gd')
  # Lossless, uncropped source, with linear-data maps not normal conversion by importer; shader interprets normal texture when sampled.
  for f in (root/loc/'maps').glob('*.png'):
   imp=f.with_suffix('.png.import')
   if not imp.exists():
    imp.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\nsource_file="res://'+loc+'/maps/'+f.name+'"\n\n[params]\ncompress/mode=0\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n')
  for tag,args in [('import',['--editor','--import','--quit']),('verify',['--script','res://verify.gd'])]:
   res=subprocess.run(['godot','--headless','--path',str(root),*args],env=env,capture_output=True,text=True,timeout=190)
   if res.returncode or 'ERROR:'in res.stderr:print(tag,res.returncode,(res.stdout+res.stderr)[-4000:]);raise SystemExit(2)
   if label=='canonical'and tag=='import':
    for f in(root/loc/'maps').glob('*.png.import'):shutil.copyfile(f,P/'production/maps'/f.name)
  r=json.loads(next(x for x in res.stdout.splitlines()if x.startswith('FALLOW_RESULT ')).split(' ',1)[1]);(P/'proof'/(label+'-native.json')).write_text(json.dumps(r,indent=2)+'\n');print(label,r['count'],r['failed'],flush=True)
