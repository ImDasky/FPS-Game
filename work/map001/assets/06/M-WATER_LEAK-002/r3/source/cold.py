"""R2 genuine, detached runtime reimport in two unrelated hosts. Pass R1 directory and original four concrete texture directory."""
from pathlib import Path
import json,os,subprocess,shutil,tempfile,sys
r=Path(__file__).resolve().parents[1];r1=Path(sys.argv[1]).resolve();r2=Path(sys.argv[2]).resolve();tex=Path(sys.argv[3]).resolve();import hashlib
for lab,rootname in [('primary','work/map001/assets'),('relocated','urban/secondary/kit')]:
 with tempfile.TemporaryDirectory() as t:
  h=Path(t);e=h/rootname/'06/M-WATER_LEAK-002';shutil.copytree(r1/'production',e/'r1/production');shutil.copytree(r2/'production',e/'r2/production');shutil.copytree(r/'production',e/'r3/production');shutil.copyfile(r/'inspection/probe.gd',h/'probe.gd')
  tx=h/rootname/'03/K-CONCRETE-001/revision/production/textures';tx.mkdir(parents=True)
  for k in ['BaseColor','NormalGL','Roughness','AO']:f=tex/f'TEX_URB_Concrete_Cast_001_{k}.png';shutil.copyfile(f,tx/f.name)
  (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Rillwell lens native repeat"\n[threading]\nworker_pool/max_threads=2\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env=os.environ.copy()
  for k in ('CACHE','CONFIG','DATA','RUNTIME'):
   x=h/('private-'+k);x.mkdir(0o700);env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(x)
  env.update({'LENS_LOD_SOURCE':str(r/'source/registered-lens-lod-indices.json'),'LENS_PREFAB':'res://'+rootname+'/06/M-WATER_LEAK-002/r3/production/PF_URB_RillwellTransmissionSeep_002.tscn','LENS_SRC':str(r2/'source/lip-lens.json'),'LENS_OUT':str(r/'evidence'/(lab+'-native.json'))})
  for aa in [['--editor','--import'],['--fixed-fps','60','--script','res://probe.gd','--quit-after','250']]:
   b=subprocess.run(['godot','--headless','--path',str(h),*aa],env=env,capture_output=True,text=True,timeout=90);s=b.stdout+b.stderr
   if b.returncode or 'ERROR:' in s:raise RuntimeError(s[-3600:])
  print(lab,Path(env['LENS_OUT']).read_text(),flush=True)
