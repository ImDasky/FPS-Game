from pathlib import Path
import subprocess,os,shutil,tempfile,hashlib,json
from PIL import Image
r=Path(__file__).resolve().parents[1];a=r.parent;old=a/'crowhurst-rust-r1';T=a/'narrow-seam-r1';C=a/'repair-mortar-r2/receiver'
d=json.loads((old/'evidence/actual-live-canonical-source-and-receiver-hashes.json').read_text())
for q in d['actual_files']:
 pth=q['path'];name=Path(pth).name
 if '/K-CONCRETE-007/r1/licensed/'in pth:p=T/'licensed'/name
 elif '/K-CONCRETE-007/r1/production/'in pth:p=T/'production'/name
 else:p=C/name
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['local_source_sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['sha']
results=[]
for i,rel in enumerate(['canonical/actual/urbanwall','independent/deep/vertical/assetkit']):
 with tempfile.TemporaryDirectory(prefix='crowhurst-cold-native-')as td:
  root=Path(td);base=root/rel;p=base/'L-RUST_STAIN-001/r1/production';shutil.copytree(old/'production',p);shutil.copytree(r/'production',base/'L-RUST_STAIN-001/r11/production');shutil.copytree(T/'production',base/'K-CONCRETE-007/r1/production');shutil.copytree(C,base/'K-CONCRETE-001/revision/production/textures')
  hashes={k:hashlib.sha256(Image.open(p/n).convert(m).tobytes()).hexdigest()for k,n,m in [('rgba','TEX_Crowhurst_ActualOchreStreak_AlbedoAlpha.png','RGBA'),('orm','TEX_Crowhurst_ActualOchreStreak_ORM.png','RGB')]}
  (root/'expected.json').write_text(json.dumps(hashes));shutil.copyfile(r/'source/verify_native_absorption.gd',root/'verify.gd');(root/'project.godot').write_text('[application]\nconfig/name="Crowhurst true vertical residue native"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def go(x):return subprocess.run(['godot','--headless','--path',str(root),*x],capture_output=True,text=True,env=env,timeout=120)
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-3000:]
  for imp in p.glob('*.png.import'):
   imp.write_text(imp.read_text().replace('process/fix_alpha_border=true','process/fix_alpha_border=false').replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0'))
   if i==0:pass
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-2500:]
  g=go(['--quit-after','90','-s','res://verify.gd','--','res://'+rel]);log=g.stdout+g.stderr;print(log[:2500],flush=True);(r/'evidence'/f'native-host-{i+1}.log').write_text(log);assert (root/'crowhurst-r11-result.json').exists(),log[:2500];results.append(json.loads((root/'crowhurst-r11-result.json').read_text()));(r/'evidence/actual-native-absorption-hosts.json').write_text(json.dumps({'hosts':results,'scope':'Native resource, transform, real same geometry and actual texture bytes/shader binding checked on two independent relocated Godot 4.8 GL compatibility diagnostic hosts. No GPU pixel claim.'},indent=2)+'\n');assert g.returncode==0,log[:2000]
