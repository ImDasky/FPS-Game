"""Two fresh receiver hosts; pass the exact original Rowan native host directory. No graphics framebuffer requested."""
from pathlib import Path
import os,sys,tempfile,hashlib,json,shutil,subprocess
r=Path(__file__).resolve().parents[1];source=Path(sys.argv[1]).resolve();pins={}
for label,loc in [('primary','work/map001/assets/06/M-FLOATING_DUST-003/r1'),('relocated','another/independent/urban/ternwell')]:
 with tempfile.TemporaryDirectory() as tmp:
  h=Path(tmp)
  roots=['assets/map001/architecture/A-FLOOR-001','assets/map001/shared/materials/RowanParquet','textures']
  for folder in roots:
   for f in sorted((source/folder).iterdir()):
    if not f.is_file() or f.suffix not in ['.tres','.tscn','.res','.png','.jpg','.import']:continue
    if folder=='textures'and not f.name.startswith('TEX_URB_Concrete_Cast_001'):continue
    d=h/f.relative_to(source);d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,d);pins[d.relative_to(h).as_posix()]={'bytes':d.stat().st_size,'sha256':hashlib.sha256(d.read_bytes()).hexdigest()}
  shutil.copyfile(source/'MAT_URB_Concrete_Cast_001.tres',h/'MAT_URB_Concrete_Cast_001.tres')
  shutil.copytree(r/'production',h/loc/'production');shutil.copyfile(r/'inspection/probe.gd',h/'probe.gd')
  (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Detached Ternwell original Rowan floor contact"\n[threading]\nworker_pool/max_threads=2\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env=os.environ.copy()
  for k in ['CACHE','DATA','CONFIG','RUNTIME']:
   f=h/('p-'+k);f.mkdir(0o700);env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(f)
  env.update({'TERN_HOME':'res://'+loc,'TERN_SOURCE':str(r/'source/registered-mote-origins.json'),'TERN_OUT':str(r/'evidence'/(label+'-native.json'))})
  for a in [['--editor','--import'],['--fixed-fps','60','--script','res://probe.gd','--quit-after','160']]:
   x=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*a],env=env,capture_output=True,text=True,timeout=180);s=x.stdout+x.stderr
   if x.returncode or 'ERROR:' in s:raise RuntimeError(s[-4500:])
  print(label,Path(env['TERN_OUT']).read_text(),flush=True)
(r/'evidence/original-native-rowan-dependency-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
