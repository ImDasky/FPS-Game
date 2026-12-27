"""Independent native detached hosts; no live project modification. No graphical driver implied."""
from pathlib import Path
import json,tempfile,subprocess,os,shutil
r=Path(__file__).resolve().parents[1]
for tag,pref in [('primary','work/map001/assets/06/M-HAZE-001/r1/production'),('relocated','optional/another/scene/local_air')]:
 with tempfile.TemporaryDirectory() as tmp:
  d=Path(tmp);h=d/pref;shutil.copytree(r/'production',h);shutil.copyfile(r/'inspection/native_gate.gd',d/'probe.gd');(d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Detached local courtyard optical profile"\n[threading]\nworker_pool/max_threads=2\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env=os.environ.copy();out=r/'evidence'/(tag+'-native.json')
  for k in ('CACHE','CONFIG','DATA','RUNTIME'):
   dest=d/('private-'+k.lower());dest.mkdir(mode=0o700);env['XDG_'+k+('_DIR' if k=='RUNTIME'else '_HOME')]=str(dest)
  env|={'HAZE_HOME':'res://'+pref,'HAZE_OUT':str(out)}
  for args in [['--editor','--import'],['--fixed-fps','60','--quit-after','700','--script','res://probe.gd']]:
   z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(d),*args],env=env,capture_output=True,text=True,timeout=45);log=z.stdout+z.stderr
   if z.returncode or 'ERROR:'in log:raise RuntimeError(log[-6500:])
  j=json.loads(out.read_text());assert not j['failures'];print(tag,j['checks'],j['global_environment_unchanged_fields'],j['largest_numeric_integral_error_m'],j['declared_shader_uniforms_native_headless'],flush=True)
assert (r/'evidence/primary-native.json').read_bytes()==(r/'evidence/relocated-native.json').read_bytes()
