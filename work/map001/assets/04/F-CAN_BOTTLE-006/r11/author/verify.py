"""Actual detached Godot cold native source tests, two neutral and two exact original street receivers.
Shared original materials staged test-only to original sibling lane paths/hashes; no copies in production new asset.
"""
from pathlib import Path
import os,shutil,json,subprocess,tempfile,hashlib
p=Path(__file__).resolve().parents[1];base=p.parent/'r1';shared=Path(os.environ['ALDERKIN_SHARED_SOURCE']).resolve();receiver=Path(os.environ['ALDERKIN_RECEIVER']).resolve();pins=json.loads((base/'author/shared-source-pins.json').read_text())
sources=[]
for row in pins['files']:
 f=receiver/'donors/textures'/Path(row['path']).name if row.get('materialized_from_exact_existing_receiver') else shared/row['path']
 raw=f.read_bytes();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 sources.append((f,row['path'].split('/assets/')[1]))
for a,b in [('canonical','work/map001/assets'),('reloc','nested/independent/scene/deep/assets')]:
 for use in [False,True]:
  name=a+('-receiver'if use else '');loc=b+'/04/F-CAN_BOTTLE-006/r11/production';dep=b+'/03'
  with tempfile.TemporaryDirectory(prefix='alderkin-actual-')as td:
   root=Path(td);home=root/'home';home.mkdir()
   env=dict(os.environ,ALDERKIN_PATH='res://'+loc,ALDERKIN_MATERIALS='res://'+dep,ALDERKIN_METAL='res://'+b+'/04/F-TWISTED_METAL-003/r2/author/stock',ALDERKIN_RECEIVER_FLAG='1'if use else '0',HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1')
   (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Alderkin actual native folded film"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
   shutil.copytree(base/'production',root/(b+'/04/F-CAN_BOTTLE-006/r1/production'),ignore=shutil.ignore_patterns('interchange'));shutil.copytree(p/'production',root/loc)
   # Reference material resource bodies as source pins only; some original reference material files would require other unrelated assets.
   for f,r in sources:
    if f.suffix not in ('.png',):continue
    q=root/b/r;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,q)
   (root/'proof').mkdir();shutil.copytree(base/'proof/controls',root/'proof/controls')
   for q in ['source-geometry.json','actual-source-probes.json']:shutil.copyfile(base/'proof'/q,root/'proof'/q)
   shutil.copyfile(p/'author/verify.gd',root/'verify.gd')
   if use:
    shutil.copytree(receiver/'threshold',root/'host');shutil.copytree(receiver/'donors',root,dirs_exist_ok=True)
   for d in [root/(b+'/04/F-CAN_BOTTLE-006/r1/production/maps'),root/dep,root/(b+'/04/F-TWISTED_METAL-003/r2/author/stock')]:
    for f in d.rglob('*.png'):
     locpath=f.relative_to(root).as_posix()
     f.with_suffix('.png.import').write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\nsource_file="res://'+locpath+'"\n\n[params]\ncompress/mode=0\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n')
   for tag,args in [('import',['--editor','--import','--quit']),('verify',['--script','res://verify.gd'])]:
    r=subprocess.run(['godot','--headless','--path',str(root),*args],env=env,capture_output=True,text=True,timeout=180)
    if tag=='import'and name=='canonical':
     pass
    if tag=='verify'and 'ALDERKIN_RESULT 'in r.stdout:
     j=json.loads(next(l.removeprefix('ALDERKIN_RESULT ')for l in r.stdout.splitlines()if l.startswith('ALDERKIN_RESULT ')));(p/'proof'/(name+'-native.json')).write_text(json.dumps(j,indent=2)+'\n');print(name,j['count'],j['failed'],flush=True)
    if r.returncode or 'ERROR:'in r.stderr:
     print(tag,r.returncode,(r.stdout+r.stderr)[-2400:]);raise SystemExit(2)
