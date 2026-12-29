"""Four actual cold Godot native imports (two neutral and two exact original shared street receivers).
Shared source pinned actual bytes from existing Git; test-only dependency copied beside relocated new asset.
"""
from pathlib import Path
import os,shutil,json,subprocess,tempfile,hashlib
p=Path(__file__).resolve().parents[1];shared=Path(os.environ['HARTHFEN_SHARED_SOURCE']).resolve();receiver=Path(os.environ['HARTHFEN_RECEIVER']).resolve();pins=json.loads((p/'author/shared-source-pins.json').read_text())
for row in pins['files']:
 raw=(shared/row['path']).read_bytes();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
base='work/map001/assets/04/F-GLASS_PILE-002/r4/production'
for a,b in [('canonical','work/map001/assets/04'),('reloc','nested/independent/scene/deep/lane')]:
 for use in [False,True]:
  name=a+('-receiver'if use else '');loc=b+'/F-GLASS_PILE-003/r1/production';dep=b+'/F-GLASS_PILE-002/r4/production'
  with tempfile.TemporaryDirectory(prefix='harthfen-actual-')as td:
   root=Path(td);home=root/'home';home.mkdir()
   env=dict(os.environ,HARTHFEN_PATH='res://'+loc,HARTHFEN_SHARED='res://'+dep,HARTHFEN_USE_RECEIVER='1'if use else '0',HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1')
   (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Harthfen native actual geometry"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
   shutil.copytree(p/'production',root/loc,ignore=shutil.ignore_patterns('interchange'))
   shutil.copytree(shared/base,root/dep)
   (root/'proof').mkdir();shutil.copytree(p/'proof/controls',root/'proof/controls')
   for q in ['source-geometry.json','caliper-from-real-mesh.json']:shutil.copyfile(p/'proof'/q,root/'proof'/q)
   shutil.copyfile(p/'author/verify.gd',root/'verify.gd')
   if use:
    shutil.copytree(receiver/'threshold',root/'host');shutil.copytree(receiver/'donors',root,dirs_exist_ok=True)
   for v in [loc,dep]:
    for f in (root/v/'maps').glob('*.png'):
     f.with_suffix('.png.import').write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\nsource_file="res://'+v+'/maps/'+f.name+'"\n\n[params]\ncompress/mode=0\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n')
   for tag,args in [('import',['--editor','--import','--quit']),('verify',['--script','res://verify.gd'])]:
    r=subprocess.run(['godot','--headless','--path',str(root),*args],env=env,capture_output=True,text=True,timeout=150)
    if tag=='import'and name=='canonical':
     for f in (root/loc/'maps').glob('*.png.import'):shutil.copyfile(f,p/'production/maps'/f.name)
    if tag=='verify'and 'HARTHFEN_RESULT 'in r.stdout:
     j=json.loads(next(l.removeprefix('HARTHFEN_RESULT ')for l in r.stdout.splitlines()if l.startswith('HARTHFEN_RESULT ')));(p/'proof'/(name+'-native.json')).write_text(json.dumps(j,indent=2)+'\n');print(name,j['count'],j['failed'],flush=True)
    if r.returncode or 'ERROR:'in r.stderr:
     print(tag,r.returncode,(r.stdout+r.stderr)[-2600:]);raise SystemExit(2)
