"""Exact stock source stage, no donor duplication in current project deliverables."""
from pathlib import Path
import os,json,hashlib,tempfile,subprocess,time,shutil
D=Path(__file__).resolve().parents[1];pins=json.load(open(D/'author/source-pins.json'));sha=lambda b:hashlib.sha256(b).hexdigest()
def stage(name,roots=()):
 h=Path(tempfile.mkdtemp(prefix=name+'-'));home=h/'home';home.mkdir();(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Fictional native merchant sign exact original facade and hardscape"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 mapping=json.loads(Path(os.environ['SIGN_ORIGINAL_RUNTIME_MAP']).read_text())if os.environ.get('SIGN_ORIGINAL_RUNTIME_MAP')else {}
 for r in pins['original_runtime_source_rows']:
  b=Path(mapping.get(r['runtime_path'],r['source_path'])).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'];q=h/r['runtime_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 for src in roots:
  for p in src.rglob('*'):
   if p.is_file():q=h/p.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
 e=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1');return h,e
def cold(h,e):
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(h),'--editor','--import','--quit'],env=e,capture_output=True,text=True,timeout=240);d=time.monotonic()-t;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-3000:]);return d
def run(h,e,p):
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(h),'--script','res://'+p],env=e,capture_output=True,text=True,timeout=180);d=time.monotonic()-t;print(p,d,r.returncode,r.stdout[-3000:],r.stderr[-3000:],flush=True);return r,d
