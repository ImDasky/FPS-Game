"""Confirm that the native inherited packed scene actually loads, uses authoritative nine-knot data and
changes neither the R1 parent nor another instance. Geometry/registration already validated in R1."""
import tempfile,os,shutil,hashlib,sys,json,subprocess
from pathlib import Path
r=Path(__file__).resolve().parents[1];r1=r.parent/'r1'
for tag,base in [('primary','work/map001/assets/06/M-HAZE-002'),('relocated','independent/bundles/courtyard')]:
 with tempfile.TemporaryDirectory() as td:
  h=Path(td);shutil.copytree(r1/'production',h/base/'r1/production');shutil.copytree(r/'production',h/base/'r2/production');shutil.copy(r/'inspection/read_native.gd',h/'verify.gd');shutil.copy(r/'source/measured-overcourt-airlight.json',h/'measurement.json')
  (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Marshbank cold registered revision"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');e=os.environ.copy();e.update({'RADIANCE_ROOT':'res://'+base,'RADIANCE_OUT':str(r/'evidence'/(tag+'-native.json'))})
  for k in ['CACHE','CONFIG','RUNTIME','DATA']:
   d=h/k;d.mkdir(0o700);e['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(d)
  for opt in [['--editor','--import'],['--script','res://verify.gd','--quit-after','90']]:
   z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',td,*opt],env=e,capture_output=True,text=True,timeout=120);log=z.stdout+z.stderr
   if z.returncode or 'ERROR:' in log:raise RuntimeError(log[-6000:])
  j=json.loads(Path(e['RADIANCE_OUT']).read_text());assert not j['failures'];print(tag,j['checks'],len(j['engine_readback_scene_linear']),flush=True)
