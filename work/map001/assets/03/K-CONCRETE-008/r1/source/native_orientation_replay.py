"""Preserve correct actual raw supplier normal orientation and confirm exact native imported level zero in independently nested hosts."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,tempfile,shutil,os,subprocess
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';files=['TEX_Westmere_FineConcreteAlbedo.jpg','TEX_Westmere_FullNormalGL.png','TEX_Westmere_ORM.png','TEX_Westmere_ResidualNormalGL.png'];a=np.asarray(Image.open(P/files[1]).convert('RGB'));proof=json.loads((E/'official-photography.json').read_text());o=np.asarray(Image.open(r/'licensed'/proof['files']['nor_gl']['file']).convert('RGB'));assert np.array_equal(a[...,0],255-o[...,0]) and np.array_equal(a[...,1:],o[...,1:]);srcdata={x:hashlib.sha256(Image.open(P/x).convert('RGB').tobytes()).hexdigest()for x in files};record={'source_full_normal_x_correction':{'pixel_count':int(a.shape[0]*a.shape[1]),'red_channel_exact_inversion':True,'green_blue_byte_exact':True,'original_full_supplier_sha256':proof['files']['nor_gl']['sha256'],'corrected_decoded_rgb_sha256':srcdata[files[1]]},'hosts':[]}
for k,rel in enumerate(['reopen/westmere','different/deep/receiver/source']):
 with tempfile.TemporaryDirectory()as temp:
  root=Path(temp);f=root/rel;f.mkdir(parents=True)
  for name in files:
   shutil.copyfile(P/name,f/name);shutil.copyfile(P/(name+'.import'),f/(name+'.import'))
  shutil.copyfile(r/'source/audit_native_texture_orientation.gd',root/'audit.gd');(root/'expected-texture.json').write_text(json.dumps(srcdata));(root/'project.godot').write_text('[application]\nconfig/name="Westmere level zero check"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{x:str(root/'roots'/x)for x in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def run(cmd):return subprocess.run(['godot','--headless','--path',str(root),*cmd],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,text=True,timeout=100)
  n=run(['--editor','--import','--quit']);assert n.returncode==0,n.stdout[-3000:]
  for a in f.glob('*.import'):a.write_text(a.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0'))
  n=run(['--editor','--import','--quit']);assert n.returncode==0,n.stdout[-3000:]
  n=run(['-s','res://audit.gd','--','res://'+rel]);print(n.stdout[-1500:]);data=json.loads((root/'actual-texture-report.json').read_text());record['hosts'].append(data);assert n.returncode==0,n.stdout[-3000:]
(E/'actual-native-texture-orientation-level-zero.json').write_text(json.dumps(record,indent=2)+'\n')
