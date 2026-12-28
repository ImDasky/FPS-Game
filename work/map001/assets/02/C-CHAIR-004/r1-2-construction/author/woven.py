"""Same independently verified photographic K-FABRIC-001; larger registered UV repeat, two related yarn colors derived from the actual oriented scanned picks, and matte fiber specular. No added noise, synthetic weave, extra dirt, or new awarded material ID."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
r=Path(__file__).resolve().parents[1];src=Path(sys.argv[1]);p=r/'production';a=p/'Map001/Props/C-CHAIR-004';q=json.loads((r/'proof/finish-roles.json').read_text());sources=json.loads((r/'proof/registered-donors.json').read_text());prefix='work/map001/assets/03/K-FABRIC-001/production/textures/TEX_URB_RoughLinen_001_';D={}
def get(k):
 f=src/(prefix+k+'.png');b=f.read_bytes();assert next(v for v in sources if v['repo_path']==prefix+k+'.png')['sha256']==hashlib.sha256(b).hexdigest();return Image.open(f)
for k in ['BaseColor','Roughness','AO','NormalGL']:D[k]=get(k).resize((2048,2048),Image.Resampling.LANCZOS)
rgb=np.asarray(D['BaseColor'],np.float32)/255.;lum=rgb@np.array([.2126,.7152,.0722],np.float32);med=np.median(lum)
# A Gauss derivative of the registered yarn brightness separates crosswise ridges from lengthwise ones. It does not overlay new weave.
horizontal=gaussian_filter(lum,(.65,2.9),mode='wrap');vertical=gaussian_filter(lum,(2.3,.65),mode='wrap');dir_field=horizontal-vertical;norm=max(.003,np.percentile(abs(dir_field),94));sig=np.tanh(dir_field/norm)
shade=np.clip((lum/med)**1.15,.60,1.45);base=np.array([100.,57.,59.],np.float32);directional=np.array([12.,13.,13.],np.float32);dyed=np.clip(base[None,None,:]*shade[...,None]+directional[None,None,:]*sig[...,None],0,255)
def save(ch,im):
 name=q['cloth']['images'][ch];im.save(p/name,compress_level=7)
save('BaseColor',Image.fromarray(np.rint(dyed).astype('uint8')))
rn=np.asarray(D['Roughness'].convert('L'),dtype=np.float32)/255.;rough=np.clip(.65+.29*(rn**1.28)-.018*sig,.68,.951);save('Roughness',Image.fromarray(np.uint8(np.rint(255.*rough))))
save('AO',D['AO']);save('NormalGL',D['NormalGL'])
a1=q['cloth'];a1.update(normal_strength=.46,specular_level=.245,uv_scale=.420,description='Oxblood contract upholstery: actual registered crosswise and lengthwise yarns from project RoughLinen, independently dyed; diffuse fiber response');(r/'proof/finish-roles.json').write_text(json.dumps(q,indent=2)+'\n')
f=a/'materials/MAT_Atley_cloth.tres';lines=[line for line in f.read_text().splitlines() if not any(line.startswith(s) for s in ['resource_name =','normal_scale = ','metallic_specular = ','uv1_scale = '])];lines+=[f'resource_name = "{a1["description"]}"','normal_scale = 0.46','metallic_specular = 0.245','uv1_scale = Vector3(0.42,0.42,1)'];f.write_text('\n'.join(lines)+'\n')
(r/'proof/woven-response.json').write_text(json.dumps({'scope':'Same registered photographic stock, not a new photogrammetry session or a new counted material; measured source brightness modes 489/184 across original image. Realizable surface microfacet approximation, not a measured BRDF.','source_pixel_dimensions':[2048,2052],'runtime':[2048,2048],'registered_uv_world_repeat_m':.33/.420,'approx_source_brightness_period_mm_warp_and_fill':[.33/.42*1000/489,.33/.42*1000/184],'roughness_observed_p1_and_p99':np.percentile(rough,[1,99]).tolist(),'structure_orientation_signal_std':float(sig.std()),'no_new_random_field':True},indent=2)+'\n')
