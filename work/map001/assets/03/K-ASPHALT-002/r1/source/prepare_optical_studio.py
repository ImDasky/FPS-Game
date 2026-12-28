"""Evaluate the same authored shader's color/roughness/IOR inputs in linear light for an independent Cycles CPU lightbox. Not native GPU output."""
from pathlib import Path
from PIL import Image
import numpy as np,json,sys,hashlib
h=Path(sys.argv[1]);target=Path(sys.argv[2]);target.mkdir(parents=True,exist_ok=True)
t=h/'textures';d=h/'Map001/Materials/K-ASPHALT-002';q=json.loads((h/'native-retained-rain.json').read_text());assert not q['errors']
def img(f):return np.asarray(Image.open(f).convert('RGB')).astype('f')/255.
rr=img(d/'Serein_RainRetention.png');rgb=img(t/'TEX_URB_Asphalt_Dry_001_BaseColor.png');rough=img(t/'TEX_URB_Asphalt_Dry_001_Roughness.png')[:,:,0];ao=img(t/'TEX_URB_Asphalt_Dry_001_AO.png')[:,:,0]
linear=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);gamma=lambda a:np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def sv(n,a):Image.fromarray(np.uint8(np.rint(255*np.clip(a,0,1)))).save(target/n,compress_level=4)
wet,pool=rr[:,:,1],rr[:,:,0];wcolor=gamma(linear(rgb)*(1.-.29*wet-.15*pool)[:,:,None]);rw=(rough*(1.-.2*wet))*(1.-pool)+(.085+.045*rough)*pool;spec=.5*(1.-pool)+.3565*pool;ior=(1+.4*spec)/(1-.4*spec);awo=ao*(1.-.65*pool)+.65*pool
sv('WetColor.png',wcolor);sv('WetOptics.png',np.stack([rw,(ior-1.30)/.25,awo],axis=2))
e={'scope':'CPU studio optical mirror of authored native shader. Computed from actual current native resource sources; local working images only. Not a game render or vendor true rainfall capture.','pool_cells':int((pool>.8).sum()),'native_shader_parameter_reference':'serein_rain.gdshader','rough_medians_pooled_and_dry':list(map(float,[np.median(rw[pool>.8]),np.median(rw[pool<.02])])),'ior_medians_pooled_and_dry':list(map(float,[np.median(ior[pool>.8]),np.median(ior[pool<.02])])),'same_site_unfilled_rough_median_in_pooled_region':float(np.median(rough[pool>.8]))}
(target/'evaluation.json').write_text(json.dumps(e,indent=2)+'\n');print(e,flush=True)
