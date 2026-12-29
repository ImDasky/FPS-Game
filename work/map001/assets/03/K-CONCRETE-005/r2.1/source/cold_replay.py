from pathlib import Path
import os,tempfile,shutil,subprocess
r=Path(__file__).resolve().parents[1]
for idx,rel in enumerate(['mat/revision','deep/cold/renamed/art']):
 with tempfile.TemporaryDirectory()as td:
  h=Path(td);p=h/rel;shutil.copytree(r/'production',p);shutil.copyfile(r/'source/verify_material.gd',h/'verify.gd');(h/'project.godot').write_text('[application]\nconfig/name="Bramwell R21 standalone actual checks"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{n:str(h/'roots'/n)for n in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def go(args):return subprocess.run(['godot','--headless','--path',str(h),*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env,timeout=90)
  q=go(['--editor','--import','--quit']);assert q.returncode==0,q.stdout[-2400:]
  for f in p.glob('*.import'):
   t=f.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0');f.write_text(t)
   if idx==0:shutil.copyfile(f,r/'production'/f.name)
  q=go(['--editor','--import','--quit']);assert q.returncode==0,q.stdout[-2400:]
  q=go(['-s','res://verify.gd','--','res://'+rel]);print(q.stdout[-3000:],flush=True)
  if (h/'checked.json').exists():shutil.copyfile(h/'checked.json',r/'evidence'/f'native-host-{idx+1}.json')
  assert q.returncode==0,q.stdout[-2400:]
