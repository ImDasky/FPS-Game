"""Beryl, a 180×68 mm finite metal finish. Original contact/brush treatment and a registered continuous licensed exterior-alloy stock patch."""
import pathlib,json,hashlib,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
r=pathlib.Path(__file__).resolve().parents[1]; src=r/'provider'; P=r/'production'; E=r/'evidence'; P.mkdir(exist_ok=True);(src/'registered').mkdir(exist_ok=True)
# Low-frequency body response retained from a single exterior surface. No mirrored or random-fill sources.
box=(326*8,30*8,614*8,140*8); W,H=776,2048
mask=Image.open(E/'supplier-UV-outer.png').crop(tuple(v//8 for v in box))
metal=Image.open(src/'brass_pot_02_metal_1k.png').convert('L').crop(tuple(v//8 for v in box))
assert mask.getextrema()==(255,255) and metal.getextrema()==(255,255)
maps={}
for k in ['diff','rough','nor_gl']:
 f=src/('brass_pot_02_'+k+'_8k.jpg'); crop=Image.open(f).crop(box).transpose(Image.Transpose.ROTATE_90)
 dst=src/'registered'/('ExteriorAlloy_'+k+'.png');crop.save(dst)
 maps[k]=np.asarray(crop.resize((W,H),Image.Resampling.LANCZOS),dtype=np.float32)/255
metadata=json.loads((src/'metadata.json').read_text())
metric=np.array([box[3]-box[1],box[2]-box[0]])/metadata['texel_density']*1e3
y,x=np.mgrid[:H,:W].astype(np.float32);x=(x+.5)/W*68-34;y=(.5-(y+.5)/H)*180
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def lng(a):return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
def dsp(a):return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,0)**(1/2.4)-.055)
def u8(a):return np.uint8(np.rint(np.clip(a,0,1)*255))
def rgb01(name,a):Image.fromarray(u8(a)).save(P/(name+'.png'))
def pin(p):return {'n':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
D=maps['diff'];R=maps['rough'];R=R if R.ndim==2 else R[...,0]
surface=lng(D); ystock=surface@np.array([.2126,.7152,.0722],dtype=np.float32)
# A short group of directional rub strokes (offset locations, differing spans and strengths), not random field noise.
sweeps=[(-9,-21,41,39,-.18,.74),(-1,14,36,38,-.10,.64),(7,-10,40,29,.17,.54),(14,-30,24,27,.34,.19),(-5,40,28,21,.06,.26)]
contact=np.zeros_like(x)
for cx,cy,rx,ry,shear,a in sweeps:
 u=((x-cx)-(y-cy)*shear)/rx;v=(y-cy)/ry;contact=1-(1-contact)*(1-a*np.exp(-1.9*(u*u+v*v)**1.37))
# Outside borders and sheltered fastening shoulders must never exhibit the unimpeded contact of the palm rest.
contact*=smooth((34-np.abs(x)-1.1)/9.)*smooth((90-np.abs(y)-1.4)/12.)
for cx in (-25,25):
 for cy in (-75,75):contact*=smooth((np.hypot(x-cx,y-cy)-3.7)/6.)
# Genuine stock grain changes how much handling burnishes protruding high-grain brass.
rhi=np.clip((R-gaussian_filter(R,12))/.16,-1,1)
contact=np.clip(contact*(.95-.08*rhi),0,.97)
# Correct original supplier color to represent a cleaned/rebrushed contemporary yellow alloy. The input surface remains spatially registered.
alloy=np.array([.855,.702,.353],np.float32)
t=(surface/np.maximum(ystock[...,None],.01))
t=t/np.mean(t,axis=(0,1));t=np.clip(t,.75,1.23)
shade=np.clip(ystock/np.median(ystock),.41,1.48)
oxide=np.clip(.41+.24*(1-shade)+.2*(R-np.median(R)),.19,.65)*(1-.86*contact)
tarnish=np.array([.45,.305,.125],np.float32)
al=alloy*(1-oxide[...,None])+tarnish*oxide[...,None];al*=np.power(shade[...,None],.30*(1-contact[...,None])+.06)*np.power(t,.28*(1-contact[...,None])+.07)
# Fine brush comb cut explicitly by longitudinal abrasive passes. Pitch is just above sampled Nyquist; broad passes do not color the surface.
relief=np.zeros_like(x)
for pitch,bend,shift,width,depth,taper in [(.36,.12,.07,.048,.0061,.40),(.58,.23,.31,.065,.0053,.55),(.81,.31,.14,.055,.0034,.26)]:
 phase=np.mod(x+bend*np.sin(y/73+shift)+.0011*y+shift+pitch/2,pitch)-pitch/2
 drag=.83+taper*.3*np.cos(y/44+shift);relief-=depth*np.exp(-(.5*(phase/width)**2))*drag
# Four deliberate shallow maintenance scratches, terminating and diminishing naturally, not stamped uniformly.
for cx,cy,span,ang,depth in [(-17,39,31,.18,.0095),(18,-44,22,-.39,.0079),(-10,-56,16,.7,.0059),(23,7,11,.36,.0046)]:
 along=(y-cy);dist=x-cx-along*ang-.00086*along**2
 relief-=depth*np.exp(-.5*(dist/.073)**2)*np.exp(-2*(along/span)**4)
relief*=.78+.22*(1-contact)
w=maps['nor_gl']*2-1
# Physical 90° CCW chart rotation: old +T becomes new +B; old +B becomes new -T.
nx=-w[...,1];ny=w[...,0]; nx-=gaussian_filter(nx,13);ny-=gaussian_filter(ny,13)
dy,dx=np.gradient(relief,180/H,68/W)
tx=.16*nx*(1-.37*contact)-dx;ty=.16*ny*(1-.37*contact)+dy
normal=np.stack([tx,ty,np.ones_like(tx)],axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
rough=np.clip(.405+.21*(R-.5)+.115*oxide-.195*contact+.07*np.clip(-relief/.018,0,1),.20,.57)
metallic=np.clip(.99-.12*oxide,0,1);ao=np.ones_like(x)
rgb01('Beryl_AlloyBase',dsp(al));rgb01('Beryl_GLMicro',normal*.5+.5);rgb01('Beryl_PackedORM',np.stack([ao,rough,metallic],axis=-1));rgb01('Beryl_HandSweep',contact)
# Height source, biased 0.02 mm at zero; explicit mapping recorded below.
Image.fromarray(np.uint16(np.rint(np.clip((relief+.02)/.02,0,1)*65535))).save(P/'Beryl_AbrasionHeight16.png')
assert np.min(metallic)>.90 and np.max(contact)>.70 and np.min(rough)>.16
cent=(np.abs(x)<12)&(np.abs(y)<24);edge=(np.abs(x)>28)&(np.abs(y)<78)
f={'id':'K-METAL-006 Beryl','status':'SOURCE, ungraded','input_license':'CC0 https://polyhaven.com/license','source':'https://polyhaven.com/a/brass_pot_02','attribution':'Rico Cilliers, Poly Haven. Source textures only; no supplier geometry is delivered. Supplier does not provide a calibrated Cu/Zn spectrum; new tone, metalness and brush are authored, not measured/scanned alloy claims.','source_receiver_geometry':'source/survey_uv.py reconstructs the donor glTF exterior UV coverage with outward radial side normal; every selected texel at 1K lies in outward-facing metal and fully metallic source mask. No wood, copper interior, UV filler or triangle seam included.','crop_rect_px_8k':box,'raw_source_crop_mm_from_vendor_density':metric.tolist(),'output_pixels':[W,H],'authored_face_mm':[68,180],'lic_source':{k:pin(src/('brass_pot_02_'+k+'_8k.jpg'))for k in maps},'registered_lossless_input':[pin(p)for p in sorted((src/'registered').glob('*.png'))],'authored_outputs':[pin(p)for p in sorted(P.glob('Beryl_*.png'))],'statistics':{'rough_median_center':float(np.median(rough[cent])),'rough_median_sheltered_edge':float(np.median(rough[edge])),'contact_mean_center':float(np.mean(contact[cent])),'contact_mean_edge':float(np.mean(contact[edge])),'max_groove_depth_mm':float(-relief.min()),'metal_range':[float(metallic.min()),float(metallic.max())],'height_encoding':'0 = -0.020 mm; 65535 = 0 mm. No physical fixture/depth approval by photos alone.'}}
(E/'registered-brass-and-contact.json').write_text(json.dumps(f,indent=2)+'\n');print(json.dumps(f['statistics']))
