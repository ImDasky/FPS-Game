from pathlib import Path
import os,shutil,subprocess,tempfile
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence'
for i,rel in enumerate(['sourcekit/bramwell','independent/repacked/deep/materials/repair']):
 with tempfile.TemporaryDirectory()as td:
  h=Path(td);p=h/rel;shutil.copytree(P,p);shutil.copyfile(E/'physical-repair-construction.json',h/'expected.json');shutil.copyfile(r/'source/verify_bramwell.gd',h/'verify.gd');shutil.copyfile(r/'source/actual_planar_reference.obj',h/'planar.obj');(h/'project.godot').write_text('[application]\nconfig/name="Bramwell native check"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{k:str(h/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def go(args):return subprocess.run(['godot','--headless','--path',str(h),*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,text=True,timeout=100)
  x=go(['--editor','--import','--quit']);assert x.returncode==0,x.stdout[-5000:]
  for f in list(p.glob('*.import'))+list(h.glob('planar.obj.import')):
   f.write_text(f.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0'))
   if i==0 and f.parent==p:shutil.copyfile(f,P/f.name)
  x=go(['--editor','--import','--quit']);assert x.returncode==0,x.stdout[-5000:]
  x=go(['-s','res://verify.gd','--','res://'+rel]);print(x.stdout[-6000:],flush=True)
  if (h/'checked.json').exists():shutil.copyfile(h/'checked.json',E/f'native-host-{i+1}.json')
  assert x.returncode==0,x.stdout[-3000:]
