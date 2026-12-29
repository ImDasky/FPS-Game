"""Preserve correct actual raw supplier normal orientation and confirm exact native imported level zero in independently nested hosts."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,tempfile,shutil,os,subprocess
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';files=['Asphalt023S_1K-JPG_Color.jpg','Asphalt023S_1K-JPG_NormalGL.jpg','Asphalt023S_1K-JPG_Roughness.jpg','Asphalt023S_1K-JPG_AmbientOcclusion.jpg','TEX_Halewick_ResidualNormalGL.png'];proof=json.loads((E/'official-photography.json').read_text());assert all(hashlib.sha256((P/v['file']).read_bytes()).hexdigest()==v['sha256']for v in proof['files'].values());srcdata={x:hashlib.sha256(Image.open(P/x).convert('RGB').tobytes()).hexdigest()for x in files};record={'source_original_photographic_bodies_byte_exact':True,'source_decoded_rgb_sha256':srcdata,'hosts':[]}
for k,rel in enumerate(['reopen/halewick','different/deep/receiver/source']):
 with tempfile.TemporaryDirectory()as temp:
  root=Path(temp);f=root/rel;f.mkdir(parents=True)
  for name in files:
   shutil.copyfile(P/name,f/name);shutil.copyfile(P/(name+'.import'),f/(name+'.import'))
  shutil.copyfile(r/'source/audit_native_texture_orientation.gd',root/'audit.gd');(root/'expected-texture.json').write_text(json.dumps(srcdata));(root/'project.godot').write_text('[application]\nconfig/name="Halewick level zero check"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{x:str(root/'roots'/x)for x in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def run(cmd):return subprocess.run(['godot','--headless','--path',str(root),*cmd],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,text=True,timeout=100)
  n=run(['--editor','--import','--quit']);assert n.returncode==0,n.stdout[-3000:]
  for a in f.glob('*.import'):a.write_text(a.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0'))
  n=run(['--editor','--import','--quit']);assert n.returncode==0,n.stdout[-3000:]
  n=run(['-s','res://audit.gd','--','res://'+rel]);print(n.stdout[-1500:]);data=json.loads((root/'actual-texture-report.json').read_text());record['hosts'].append(data);assert n.returncode==0,n.stdout[-3000:]
(E/'actual-native-texture-level-zero.json').write_text(json.dumps(record,indent=2)+'\n')
