"""Two clean no-game Godot fixtures: no network, project mutation or rendering."""
from pathlib import Path
import tempfile,sys,subprocess,argparse,shutil,os,json
p=argparse.ArgumentParser();p.add_argument('--visual-export',type=Path);a=p.parse_args();r=Path(__file__).resolve().parents[1]
if a.visual_export:a.visual_export.mkdir(exist_ok=True,parents=True)
for lab,prefix in [('primary','work/map001/assets/06/M-WATER_LEAK-001'),('relocated','independent/urban/fixture/neris')]:
 with tempfile.TemporaryDirectory() as t:
  h=Path(t);dst=h/prefix;shutil.copytree(r/'production',dst/'production');shutil.copyfile(r/'inspection/neris_gate.gd',h/'check.gd')
  (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Neris isolated validation"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n');env=os.environ|{'NERIS_HOME':'res://'+prefix,'NERIS_RECEIPT':str(h/'native.json'),'NERIS_EXPORT':str(a.visual_export.resolve())if a.visual_export and lab=='primary'else''}
  for k in ['CACHE','CONFIG','DATA','RUNTIME']:
   u=h/('local-'+k.lower());u.mkdir();env['XDG_'+k+('_DIR'if k=='RUNTIME'else'_HOME')]=str(u)
  for flags in [['--editor','--import'],['--fixed-fps','60','--quit-after','450','--script','res://check.gd']]:
   z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*flags],capture_output=True,text=True,env=env,timeout=90)
   if z.returncode or 'ERROR:'in z.stdout+z.stderr:
    print((z.stdout+z.stderr)[-5000:],flush=True);print((h/'native.json').read_text()if(h/'native.json').exists()else'No receipt',flush=True);raise SystemExit(z.returncode or 2)
  j=json.loads((h/'native.json').read_text());assert not j['failures'];shutil.copyfile(h/'native.json',r/'evidence'/(lab+'-native.json'));print(lab,j['checks'],j['triangles_pendant_falling_wave'],j['actual_drop_duration_s'],j['visible_states_gather_air_wave'],flush=True)
assert (r/'evidence/primary-native.json').read_bytes()==(r/'evidence/relocated-native.json').read_bytes()
