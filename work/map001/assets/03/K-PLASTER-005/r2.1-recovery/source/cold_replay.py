from pathlib import Path
import sys,json,tempfile,subprocess,shutil,os
r=Path(__file__).resolve().parents[1];orig=Path(sys.argv[1]).resolve()
for idx,rel in enumerate(['actual','receiver/alt']):
 with tempfile.TemporaryDirectory()as temp:
  t=Path(temp);p=t/rel;d=p/'r2.1-recovery/production';shutil.copytree(orig/'production',p/'r2-recovery/production');shutil.copytree(r/'production',d);shutil.copyfile(r/'source/verify_contact.gd',t/'review.gd');(t/'project.godot').write_text('[application]\nconfig/name="Heathwyn local physical trials"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,'GODOT_SILENCE_ROOT_WARNING':'1',**{k:str(t/'userdata'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}}
  def god(cmd):return subprocess.run(['godot','--headless','--path',str(t)]+cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=100,text=True)
  a=god(['--editor','--import','--quit']);assert a.returncode==0
  for f in d.glob('*.import'):
   s=f.read_text().replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true');f.write_text(s);shutil.copyfile(f,r/'production'/f.name)
  a=god(['--editor','--import','--quit']);assert a.returncode==0
  a=god(['-s','res://review.gd','--','res://'+rel]);print(a.stdout[-1400:],flush=True)
  if(t/'proof.json').exists():shutil.copyfile(t/'proof.json',r/'evidence'/('native-local-contact-'+str(idx+1)+'.json'))
  assert not a.returncode
