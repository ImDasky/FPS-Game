from pathlib import Path
import os,json,shutil,sys,subprocess,tempfile
r=Path(__file__).resolve().parents[1];P=r/'production';art=Path(sys.argv[1]).resolve();E=r/'evidence';relpaths=['receiver/coat','deeper/renamed/settlement-layer']
for idx,rel in enumerate(relpaths):
 with tempfile.TemporaryDirectory()as td:
  host=Path(td);dst=host/rel;shutil.copytree(P,dst);(host/'original').mkdir()
  for kind in ['SteppedBlindPartition','GlazedUpperReturn']:
   for lod in ['','_LOD1']:shutil.copyfile(art/('SM_URB_Alderwick'+kind+lod+'_007.obj'),host/'original'/('SM_URB_Alderwick'+kind+lod+'_007.obj'))
  for k,v in [('calibrated-native-geometry.json','reference.json')]:shutil.copyfile(E/k,host/v)
  shutil.copyfile(r/'source/verify_skin.gd',host/'verify.gd')
  (host/'project.godot').write_text('[application]\nconfig/name="Heathwyn independent native tests"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,'GODOT_SILENCE_ROOT_WARNING':'1',**{k:str(host/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def go(args):return subprocess.run(['godot','--headless','--path',str(host)]+args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env,timeout=100)
  run=go(['--editor','--import','--quit']); assert run.returncode==0,run.stdout[-1600:]
  for f in list((host/'original').glob('*.import'))+list(dst.glob('*.import')):
   text=f.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0')
   f.write_text(text)
   if idx==0 and f.parent==dst:shutil.copyfile(f,P/f.name)
  run=go(['--editor','--import','--quit']);assert run.returncode==0,run.stdout[-1600:]
  run=go(['-s','res://verify.gd','--','res://'+rel]);print(run.stdout[-2800:],flush=True)
  if (host/'checks.json').exists():shutil.copyfile(host/'checks.json',E/('native-host-'+str(idx+1)+'.json'))
  assert run.returncode==0,run.stdout[-1600:]
