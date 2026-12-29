"""Two clean native Godot hosts use exact originally retained R1 sources and only local R2 source. Assert all original shared bodies before copy, native path/shape/material/seams/rays after import."""
from pathlib import Path
import os,shutil,subprocess,tempfile,json,sys,hashlib
r=Path(__file__).resolve().parents[1];R1=Path(sys.argv[1]).resolve()if len(sys.argv)>1 else r.parent/'buff-brick-r1';P=r/'production';E=r/'evidence';d=json.loads((E/'actual-native-r21-expected.json').read_text());p=json.loads((E/'actual-localized-optimized-lip-topology.json').read_text());sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for name,expected in p['all_shared_runtime_material_maps_unchanged'].items():assert sha(R1/'production'/name)==expected
for q in d['patches']:
 root=R1 if q['dependency'].startswith('r1/')else r;assert sha(root/'production'/q['mesh'])==q['sha256']
record=[]
for i,rel in enumerate(['sourcekit/localized-tallowick','independent/deep/wall/materials/receiver']):
 with tempfile.TemporaryDirectory()as td:
  h=Path(td);parent=h/rel;p1=parent/'r1/production';p2=parent/'r21/production';shutil.copytree(R1/'production',p1);shutil.copytree(P,p2);shutil.copyfile(E/'actual-native-r21-expected.json',h/'expected.json');shutil.copyfile(r/'source/verify_r21.gd',h/'verify.gd');(h/'project.godot').write_text('[application]\nconfig/name="Tallowick localized R2.1 native regression"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');env={**os.environ,**{k:str(h/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def go(args):return subprocess.run(['godot','--headless','--path',str(h),*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,text=True,timeout=100)
  x=go(['--editor','--import','--quit']);assert x.returncode==0,x.stdout[-3000:]
  for folder in [p1,p2]:
   for f in folder.glob('*.import'):
    f.write_text(f.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0'))
    if i==0 and folder==p2:shutil.copyfile(f,P/f.name)
  x=go(['--editor','--import','--quit']);assert x.returncode==0,x.stdout[-3000:]
  x=go(['-s','res://verify.gd','--','res://'+rel+'/r21/production']);print(x.stdout[-6000:],flush=True)
  if (h/'checked.json').exists():shutil.copyfile(h/'checked.json',E/f'native-host-{i+1}.json')
  assert x.returncode==0,x.stdout[-3000:]
