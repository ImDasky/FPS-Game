from pathlib import Path
import os,json,sys,subprocess,shutil,tempfile
P=Path(__file__).resolve().parents[1];host=Path(sys.argv[1]).resolve()
canon='work/map001/assets/04/F-WOOD-003/r3/production'
for mode in ['one','two','three']:
 with tempfile.TemporaryDirectory(prefix='Avenwood-native-')as t:
  d=Path(t);hh=d/'userdata';hh.mkdir();env=dict(os.environ,HOME=str(hh),XDG_CACHE_HOME=str(hh/'cache'),XDG_CONFIG_HOME=str(hh/'config'),XDG_DATA_HOME=str(hh/'data'));(d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Avenwood native fixture"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  shutil.copytree(P/'production',d/canon,ignore=shutil.ignore_patterns('maps','MAT_Avenwood.tres'));shutil.copytree(P.parent/'Avenwood'/'production',d/canon.replace('/r3/','/r1/'));shutil.copytree(host/'threshold',d/'host',ignore=shutil.ignore_patterns('*.b64part'));shutil.copytree(host/'donors',d,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.b64part'));shutil.copyfile(P/'author/verify.gd',d/'verify.gd')
  for f in ['form-metrics','sections']:shutil.copyfile(P/'proof'/f'{f}.json',d/f'{f}.json')
  imp=subprocess.run(['godot','--headless','--path',str(d),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=180);(P/'proof'/f'{mode}-import.log').write_text(imp.stdout+'\n'+imp.stderr);assert imp.returncode==0 and 'ERROR:'not in imp.stderr,imp.stderr
  if mode=='one':
   for p in sorted((d/canon).rglob('*.import')):
    rel=p.relative_to(d/canon);s=p.read_text()
    if '.png.import' in p.name:s=s.replace('mipmaps/generate=false','mipmaps/generate=true').replace('compress/mode=2','compress/mode=0')
    if '.obj.import' in p.name:s=s.replace('generate_tangents=false','generate_tangents=true')
    (P/'production'/rel).write_text(s)
   # Remove first cache by using explicit second independent root.
   continue
  result=subprocess.run(['godot','--headless','--path',str(d),'--script','res://verify.gd'],env=env,capture_output=True,text=True,timeout=180);(P/'proof'/f'{mode}-test.log').write_text(result.stdout+'\n'+result.stderr)
  print(result.stdout[-12000:], result.stderr);row=next((l for l in result.stdout.splitlines()if l.startswith('AVENWOOD_RESULT ')),'');assert row,result.stderr
  data=json.loads(row.split(' ',1)[1]);(P/'proof'/f'{mode}-native.json').write_text(json.dumps(data,indent=2)+'\n');assert result.returncode==0,data['failed']
