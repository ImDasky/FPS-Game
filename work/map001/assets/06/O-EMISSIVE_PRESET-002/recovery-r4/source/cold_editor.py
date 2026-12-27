"""Headless cold-open authoring assembly; conventional editor start plus pre-tree inspection. No framebuffer claim."""
from pathlib import Path
import json,tempfile,subprocess,os,shutil
r=Path(__file__).resolve().parents[1]
for tag,pref in [('primary','work/map001/assets/06/O-EMISSIVE_PRESET-002/recovery-r4/production'),('relocated','other/site/assets/sign04')]:
 with tempfile.TemporaryDirectory() as tmp:
  d=Path(tmp);h=d/pref;shutil.copytree(r/'production',h);shutil.copyfile(r/'inspection/check_editor_assembly.gd',d/'editor_probe.gd'); (d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Native editor open: Varris"\n[threading]\nworker_pool/max_threads=2\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  out=r/'evidence'/(tag+'-editor.json');env=os.environ.copy()
  for k in ('CACHE','CONFIG','DATA','RUNTIME'):
   dest=d/('private-'+k.lower());dest.mkdir(mode=0o700);env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(dest)
  env|={'VARRIS_HOME':'res://'+pref,'VARRIS_OUT':str(out)}
  for args in [['--editor','--import'],['--editor','--quit-after','90','res://'+pref+'/editor/PF_URB_VarrisIndex04_EditorReady_002.tscn'],['--fixed-fps','60','--quit-after','200','--script','res://editor_probe.gd']]:
   z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(d),*args],env=env,capture_output=True,text=True,timeout=60);log=z.stdout+z.stderr
   if z.returncode or 'ERROR:' in log:raise RuntimeError(log[-7000:])
  data=json.loads(out.read_text());assert not data['failures'];print(tag,data['checks'],data['actual_five_channel_geometry_sha256'],flush=True)
assert (r/'evidence/primary-editor.json').read_bytes()==(r/'evidence/relocated-editor.json').read_bytes()
