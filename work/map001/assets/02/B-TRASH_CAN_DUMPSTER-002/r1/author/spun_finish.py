"""R1.1 bounded material variant for the spun/rolled lid only. Retain donor zinc metallic/base/normal with calibrated satin roughness and an authored spun circumferential tool response. No global new material, edge damage, random grunge, or superficial tint. Works from the verified native donor, and emits reproducible, mip-ready source."""
from pathlib import Path
from PIL import Image 
from scipy.ndimage import gaussian_filter1d
import numpy as np,json,sys,hashlib
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-002';B=A/'textures';cfg=json.loads((R/'proof/finish-roles.json').read_text());z=cfg['zinc'];src='Map001/Shared/RegisteredFinishes/K-METAL-001/TEX_URB_Zinc_Weathered_001_Roughness.png'
real=np.asarray(Image.open(P/src).resize((1024,1024),Image.Resampling.LANCZOS),dtype=float)/255.
nx=1024
u=np.arange(nx)[None,:]/nx;v=np.arange(nx)[:,None]/nx
# Spun tool runout values are tied to the radius/elevation UV from geometry.py. The 0.16m V period
# has 211 principal tool witness lines (0.76mm nominal with modest movement as dies rotate).
# Milled crest count is deliberately not added to dot-scale color. Roughness/true normals only.
phase=211*v+.43*np.sin(2*np.pi*(7*v+.032*np.sin(2*np.pi*u)))+.07*np.sin(2*np.pi*(12*v+3*u))
narrow=np.exp(-((np.mod(phase+.5,1.)-.5)/.15)**2)
rtex=np.clip(.39+.18*(real-.48)+.072*narrow+.018*np.sin(2*np.pi*(19*v+.18*np.sin(2*np.pi*u))),0,1)
# Effective optical finish only: 1.4 μm tool witness, not fabricated real photogrammetry/displacement.
height_um=1.4*narrow+0.25*np.sin(2*np.pi*(19*v+.18*np.sin(2*np.pi*u)))
gradx=(np.roll(height_um,-1,1)-np.roll(height_um,1,1))/(2*.16/nx*1e6)
grady=(np.roll(height_um,-1,0)-np.roll(height_um,1,0))/(2*.16/nx*1e6)
g=np.stack((-gradx,grady,np.ones_like(gradx)),axis=-1);g/=np.linalg.norm(g,axis=-1,keepdims=True)
name='Fenwick_ReturnedZinc_';prefix='Map001/Props/B-TRASH_CAN_DUMPSTER-002/textures/'
chunks={'Roughness':np.uint8(np.rint(rtex*255)),'NormalGL':np.uint8(np.rint((g*.5+.5)*255))}
for k,arr in chunks.items():Image.fromarray(arr).save(B/(name+k+'.png'),compress_level=8)
m=A/'materials/MAT_Fenwick_zinc.tres';s=m.read_text()
for k in chunks:
 old='Map001/Shared/RegisteredFinishes/K-METAL-001/TEX_URB_Zinc_Weathered_001_'+k+'.png';new=prefix+name+k+'.png';s=s.replace(old,new);z['texture_paths'][k]=new
m.write_text(s);z['description']='Original returned zinc crown: retained registered shared base color, metallic, AO; authored satin spun radius witness and controlled roughness after forming.';cfg['zinc']=z;(R/'proof/finish-roles.json').write_text(json.dumps(cfg,indent=2)+'\n')
(R/'proof/formed-finish.json').write_text(json.dumps({'asset':'B-TRASH_CAN_DUMPSTER-002','only':'zinc role / crown and small frame','roughness_input_repo':'original registered K-METAL-001 metallic/weathered Zinc, original RGB and metalness unchanged','source_roughness_sha256':hashlib.sha256((P/src).read_bytes()).hexdigest(),'design_scale_note':'160mm profile period; 211 nominal return-tool lines; 1.4 micrometre optical height. Not measured scanner data.','normal_convention':'Y positive tangent, PNG RGB neutral~(128,128,255)','roughness_p01_p50_p99':np.percentile(rtex,[1,50,99]).tolist(),'change':'Bounded machined/satin response instead of loose aggregate-like bright spangles on the lid. Unchanged cast housing, enamel, badge, pose, silhouette, light, exposure and cameras for comparison.'},indent=2)+'\n')
