"""Clean standalone native Godot cold imports + per-instance reversible install; original R1 tests and real D-SIDEWALK-005 R3 native fixture. No GPU, no speed/visual claim."""
from pathlib import Path
import sys,tempfile,json,os,shutil,subprocess,hashlib
base=Path(sys.argv[1]).resolve();fixture=Path(sys.argv[2]).resolve();r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';paths=['nativeA/soil','other/sub/path/soil']; env={**os.environ,'GODOT_SILENCE_ROOT_WARNING':'1'}
def run(cmd,env):
 v=subprocess.run(cmd,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
 if v.returncode: raise Exception(str(v.returncode)+':'+v.stdout[-2400:])
 return v
for i,relative in enumerate(paths):
 with tempfile.TemporaryDirectory() as t1:
  t=Path(t1); (t/'source').mkdir(); shutil.copytree(E,t/'evidence');shutil.copytree(P,t/'production')
  for n in ['cold_grade.py','validate_ashdown.gd']:shutil.copyfile(base/'source'/n,t/'source'/n)
  out=E/('native-standalone-'+str(i+1)+'.json')
  cmd=[sys.executable,str(t/'source/cold_grade.py'),str(fixture),relative,str(out)]
  if i==0:cmd+=['--seed']
  run(cmd,env)
  if i==0:
   for f in(t/'production').glob('*.import'):shutil.copyfile(f,P/f.name)
  print('Standalone',i+1,json.loads(out.read_text())['passed'],flush=True)
 with tempfile.TemporaryDirectory() as t1:
  t=Path(t1);shutil.copytree(fixture,t,dirs_exist_ok=True,ignore=shutil.ignore_patterns('.godot','*.uid','project.godot','eye.gd','exported-near.json','userdata'));d=t/relative;d.parent.mkdir(parents=True);shutil.copytree(P,d);shutil.copytree(base/'variants/settling-fan/fixture',t/'adapter')
  shutil.copyfile(base/'variants/settling-fan/source/validate_install.gd',t/'verify.gd')
  (t/'project.godot').write_text('[application]\nconfig/name="Ashdown physical native verification"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']:env[k]=str(t/'userdata'/k)
  for c in [['--headless','--editor','--path',str(t),'--import','--quit'],['--headless','--path',str(t),'-s','res://verify.gd','--','res://'+relative]]:run(['godot']+c,env)
  out=E/('reversible-bind-'+str(i+1)+'.json');shutil.copyfile(t/'actual-install-report.json',out);print('Binder',i+1,json.loads(out.read_text())['passed'],flush=True)
