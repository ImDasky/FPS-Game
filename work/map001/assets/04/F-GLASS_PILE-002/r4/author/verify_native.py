from pathlib import Path
import json,tempfile,subprocess,shutil,os,sys
P=Path(__file__).resolve().parents[1];host=Path(sys.argv[1]).resolve()
for name in ['frozen-a','frozen-b']:
 with tempfile.TemporaryDirectory(prefix='native-Comber2_')as td:
  d=Path(td);home=d/'home';home.mkdir();env=dict(os.environ,HOME=str(home),GODOT_SILENCE_ROOT_WARNING='1',XDG_CACHE_HOME=str(home/'cache'),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'));[q.mkdir()for q in [home/'cache',home/'config',home/'data']]
  (d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Comber native recovery"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');shutil.copytree(P/'production',d/'library',ignore=shutil.ignore_patterns('*.b64part'));shutil.copytree(host/'threshold',d/'host',ignore=shutil.ignore_patterns('*.b64part'));shutil.copytree(host/'donors',d,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.b64part'));shutil.copyfile(P/'author/verify.gd',d/'verify.gd')
  for q in ['sections.json','form-metrics.json']:shutil.copyfile(P/'proof'/q,d/q)
  for typ,args in [('import',['--editor','--import','--quit']),('checks',['--script','res://verify.gd'])]:
   res=subprocess.run(['godot','--headless','--path',str(d),*args],env=env,capture_output=True,text=True,timeout=180);b=res.stdout+'\n'+res.stderr;(P/'proof'/(name+'-'+typ+'.log')).write_text(b)
   if res.returncode or 'ERROR:' in res.stderr:
    print(res.stderr[-2400:],res.stdout[-430:]);raise SystemExit(2)
  r=next(s for s in res.stdout.splitlines()if s.startswith('COMBER_RESULT '));data=json.loads(r.split(' ',1)[1]);(P/'proof'/(name+'-native.json')).write_text(json.dumps(data,indent=2)+'\n');print(name,data['count'],data['failed'])
