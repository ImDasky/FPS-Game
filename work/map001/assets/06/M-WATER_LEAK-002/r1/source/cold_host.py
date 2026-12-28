"""Validate in new detached Godot 4.8 hosts. Pass exact 4-file neutral stock texture folder."""
from pathlib import Path
import json,sys,tempfile,shutil,subprocess,os
r=Path(__file__).resolve().parents[1]; src=Path(sys.argv[1]).resolve()
for label,loc in [('primary','work/map001/assets'),('relocated','alternate/urban-kit')]:
 with tempfile.TemporaryDirectory() as t:
  root=Path(t);p=root/loc/'06/M-WATER_LEAK-002/r1';shutil.copytree(r/'production',p/'production');shutil.copyfile(r/'inspection/verify_trace.gd',root/'gate.gd')
  tex=root/loc/'03/K-CONCRETE-001/revision/production/textures';tex.mkdir(parents=True)
  for k in ['BaseColor','Roughness','NormalGL','AO']:
   f=src/('TEX_URB_Concrete_Cast_001_'+k+'.png');assert f.exists();shutil.copy2(f,tex/f.name)
  (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Rillwell independent cold native test"\n[threading]\nworker_pool/max_threads=2\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env=os.environ.copy()
  for k in ('CACHE','CONFIG','DATA','RUNTIME'):
   f=root/('private-'+k);f.mkdir(mode=0o700);env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(f)
  env|={'RILL_JSON':str(r/'source/registered-surface.json'),'RILL_HOME':'res://'+loc+'/06/M-WATER_LEAK-002/r1','RILL_OUT':str(r/'evidence'/(label+'-native.json'))}
  for args in [['--editor','--import'],['--fixed-fps','60','--quit-after','400','--script','res://gate.gd']]:
   ret=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(root),*args],env=env,capture_output=True,text=True,timeout=60);d=ret.stdout+ret.stderr
   if ret.returncode or 'ERROR:' in d:
    print(d[-17000:]);sys.exit(2)
  data=json.loads(Path(env['RILL_OUT']).read_text());assert not data['failures'];print(label,data['checks'],data['vtx'],data['triangles'],data['native_rest_height_m'],flush=True)
