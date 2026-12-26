"""Run against an unmodified, byte-pinned copy of the actual Godot pilot scene.
Use: python source/cold_hosts.py --repo /path/to/FPS-Game
Root-only evidence directory; no writes to the receiver, user's engine config, or checkout.
"""
from pathlib import Path
import os,hashlib,shutil,tempfile,subprocess,json,argparse
r=Path(__file__).resolve().parents[1]; E=r/'evidence'; E.mkdir(exist_ok=True)
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);repo=p.parse_args().repo
host_src=repo/'work/godot/relay-receiver/game/scenes/relay_slice.tscn'
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert h(host_src)=='5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27'
for label,prefix in [('primary','map/light/urban'),('relocated','asset-library/rooms/inner-district/01/exposure')]:
 with tempfile.TemporaryDirectory() as tmp:
  host=Path(tmp);target=host/prefix;target.mkdir(parents=True)
  for f in (r/'production').iterdir():
   if f.suffix in ['.gd','.tres']:shutil.copyfile(f,target/f.name)
  shutil.copyfile(r/'inspection/project.godot',host/'project.godot');shutil.copyfile(r/'inspection/verify.gd',host/'verify.gd')
  (host/'fixture').mkdir();shutil.copyfile(host_src,host/'fixture/exact_relay_slice.tscn')
  env=os.environ|{'EXPOSURE_002_ROOT':'res://'+prefix,'EXPOSURE_002_RESULT':str(E/(label+'-native.json'))}
  for k in ('DATA','CACHE','CONFIG','RUNTIME'):
   d=host/('.local-'+k);d.mkdir();env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(d)
  for phase,flags in [('import',['--editor','--import']),('run',['--script','res://verify.gd'])]:
   q=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(host),*flags],env=env,text=True,capture_output=True,timeout=75)
   log=q.stdout+'\n'+q.stderr
   if q.returncode or 'ERROR:' in log or 'SCRIPT ERROR' in log:raise RuntimeError(log[-4500:])
  doc=json.loads((E/(label+'-native.json')).read_text());assert not doc['failures'];print(label,doc['checks'],doc['unaffected_properties'])
assert json.loads((E/'primary-native.json').read_text())==json.loads((E/'relocated-native.json').read_text())
