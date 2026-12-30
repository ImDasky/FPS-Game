from pathlib import Path
import tempfile,hashlib,shutil,subprocess,os,json
from PIL import Image
r=Path(__file__).resolve().parents[1];a=r.parent;S=a/'terracotta-r1';con=a/'repair-mortar-r2/receiver';proof={};tree=json.loads((a.parent/'tree-fdad222-lane-03.json').read_text());expected={e['path']:e for e in tree}
for p in con.glob('*.png'):
 b=p.read_bytes();blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();dst='work/map001/assets/03/K-CONCRETE-001/revision/production/textures/'+p.name;assert expected[dst]['sha']==blob;proof[p.name]={'ordinary_git_blob':blob,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
(r/'evidence/actual-canonical-concrete-receiver-source.json').write_text(json.dumps({'scope':'Actual local copied source bytes exactly match retained private ordinary-Git file tree by Git blob SHA1; previous canonical Concrete040 source identity. No new stock duplicate saved or uploaded.','base':'work/map001/assets/03/K-CONCRETE-001/revision/production/textures/','resources':proof},indent=2)+'\n')
result=[]
for i,rel in enumerate(['canonical/actual/materials03','isolated/floor/reusable/decals03']):
 with tempfile.TemporaryDirectory(prefix='hartward-cold-native-')as temp:
  h=Path(temp);base=h/rel;p=base/'L-DIRT_STAIN-001/r1/production';shutil.copytree(r/'production',p);shutil.copytree(S/'production',base/'K-CERAMIC_TILE-002/r1/production');shutil.copytree(con,base/'K-CONCRETE-001/revision/production/textures')
  for name in ['TEX_Hartward_PartialDirtFootprint_AlbedoAlpha.png','TEX_Hartward_PartialDirtFootprint_ORM.png']:assert (p/name).is_file()
  hashes={k:hashlib.sha256(Image.open(p/n).convert(mode).tobytes()).hexdigest()for k,n,mode in [('rgba','TEX_Hartward_PartialDirtFootprint_AlbedoAlpha.png','RGBA'),('orm','TEX_Hartward_PartialDirtFootprint_ORM.png','RGB')]}
  (h/'expected.json').write_text(json.dumps(hashes));shutil.copyfile(r/'source/verify_native_decal.gd',h/'verify.gd');(h/'project.godot').write_text('[application]\nconfig/name="Hartward native decal and bound surfaces"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{k:str(h/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def go(args):return subprocess.run(['godot','--headless','--path',str(h),*args],env=env,capture_output=True,text=True,timeout=120)
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-2000:]
  for imp in p.glob('*.png.import'):
   imp.write_text(imp.read_text().replace('process/fix_alpha_border=true','process/fix_alpha_border=false').replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0'))
   if i==0:shutil.copyfile(imp,r/'production'/imp.name)
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-2000:]
  g=go(['--quit-after','90','-s','res://verify.gd','--','res://'+rel]);log=g.stdout+g.stderr;(r/'evidence'/f'native-host-{i+1}.log').write_text(log);print(log[:2200],flush=True);assert (h/'decal-result.json').exists(),log[:2500];result.append(json.loads((h/'decal-result.json').read_text()));(r/'evidence/actual-native-decal-readback.json').write_text(json.dumps({'hosts':result,'scope':'Real independent Godot 4.8 headless actual standalone Decal resource and shader-based compatible alternative data; no GPU pixels.'},indent=2)+'\n');assert g.returncode==0,log[:2000]
