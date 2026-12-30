"""Exact original source stock and original A-INT003 native wall receiver fixture. Canonical current sidecar policies only; no original changes."""
from pathlib import Path
import os,json,hashlib,tempfile,shutil,subprocess,time
D=Path(__file__).resolve().parents[1];pins=json.load(open(D/'author/source-pins.json'));sha=lambda b:hashlib.sha256(b).hexdigest()
def make_host(name,extra_sources=()):
 host=Path(tempfile.mkdtemp(prefix=name+'-'));home=host/'home';home.mkdir()
 (host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Exact original Harecroft and A-INT003 native receiving bodies"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for r in pins['original_source_rows']:
  raw=(Path(os.environ["COUNTER_ORIGINAL_"+r['staging_role'].upper()])/r['runtime_path']).read_bytes();assert len(raw)==r['bytes'] and sha(raw)==r['sha256'];q=host/r['runtime_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
 cur=pins['current_canonical_normal_sidecar'];raw=cur['body'].encode();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==cur['git_blob'];(host/cur['runtime_path']).write_bytes(raw)
 for p in (host/'Map001/Props/C-TABLE-006/textures').glob('*.png.import'):raise ValueError(('Unexpected original canonical missing sidecar',p))
 for r in pins['wall_native_source_rows']:
  if r['staging_role']=='canonical-sidecar':raw=r['body'].encode()
  else:raw=(Path(os.environ['COUNTER_ORIGINAL_WALL'])/r['runtime_path']).read_bytes()
  assert len(raw)==r['bytes'] and sha(raw)==r['sha256'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['git_blob'];q=host/r['runtime_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
 for src in extra_sources:
  for f in src.rglob('*'):
   if f.is_file():q=host/f.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(f.read_bytes())
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1')
 return host,env
def cold(host,env):
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240);dt=time.monotonic()-t
 assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);return dt
def run(host,env,script):
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://'+script],env=env,capture_output=True,text=True,timeout=120);sec=time.monotonic()-t
 print(script,sec,r.returncode,r.stdout[-3000:],r.stderr[-2000:],flush=True);return r,sec
