"""Replay actual native, warm/cool/return and ownership behavior on two relocated clean hosts.
Run: python source/cold_fixture.py --repo path-to-root. Source fixture is opt-in:
unmodified, hash-pinned existing original assets, not duplicated runtime deliverables.
"""
from pathlib import Path
import hashlib,subprocess,json,tempfile,os,shutil,argparse
r=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('--repo',required=True,type=Path);repo=p.parse_args().repo
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins=json.loads((r/'evidence/inspection-inputs.json').read_text());ev=r/'evidence';ev.mkdir(exist_ok=True)
for row in pins:
 src=repo/row['repo'];assert src.is_file() and sha(src)==row['sha256'],row['repo']
for label,prefix in [('primary','work/map001/assets'),('relocated','demo/independent/lighting/selection')]:
 with tempfile.TemporaryDirectory() as tmp:
  host=Path(tmp);kit=host/prefix;ctrl=kit/'06/O-FLICKER-003/production';ctrl.mkdir(parents=True)
  for row in pins:
   d=kit/row['fixture'];d.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(repo/row['repo'],d)
  for f in (r/'production').glob('*'):
   if f.suffix in ('.gd','.tres','.tscn'):shutil.copyfile(f,ctrl/f.name)
  shutil.copyfile(r/'inspection/verify.gd',host/'verify.gd')
  (host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Sorel service white / isolated receiver"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  env=os.environ|{'DRIFT_HOME':'res://'+prefix,'DRIFT_EVIDENCE':str(ev/(label+'-native.json'))}
  for k in ('CACHE','DATA','CONFIG','RUNTIME'):
   path=host/('.env-'+k.lower());path.mkdir();env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(path)
  for phase,flags in [('import',['--editor','--import']),('runtime',['--fixed-fps','60','--script','res://verify.gd'])]:
   q=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(host),*flags],env=env,text=True,capture_output=True,timeout=150);log=q.stdout+'\n'+q.stderr
   if q.returncode or 'SCRIPT ERROR' in log or 'ERROR:' in log:raise RuntimeError(log[-3500:])
  d=json.loads((ev/(label+'-native.json')).read_text());assert not d['failures'];print(label,d['checks'],d['actual_frames_active'],d['max_actual_lamp_Y_delta'],d['max_abs_per_frame_source_srgb_delta'],flush=True)
assert json.loads((ev/'primary-native.json').read_text())==json.loads((ev/'relocated-native.json').read_text())
