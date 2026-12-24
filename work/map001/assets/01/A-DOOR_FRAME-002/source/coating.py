"""Original close-range powder finish for this fictional painted steel frame. Cured droplet domains and larger coalesced flow, not a scan, random RGB grit, rusty metal or a new inventory material."""
import numpy as np,json,sys
from scipy.ndimage import gaussian_filter
from pathlib import Path
from PIL import Image
P=Path(sys.argv[1]);P.mkdir(parents=True,exist_ok=True);N=512;tile_m=.064;px_m=tile_m/N;rng=np.random.default_rng(481695)
# Multiple overlapping scale-restricted deposits; periodic coverage at all edges.
# Smooth compact quartic splat creates hills with continuous slopes at footprint boundaries.
def field(pitch_px,n,spread):
 out=np.zeros((N,N)); xy=rng.uniform(0,N,(n,2)); sizes=np.clip(rng.lognormal(np.log(pitch_px),.25,n),pitch_px*.60,pitch_px*1.6);g=rng.uniform(.72,1.25,n)
 for (x,y),rad,v in zip(xy,sizes,g):
  k=int(np.ceil(rad));xs=np.arange(int(x)-k,int(x)+k+2);ys=np.arange(int(y)-k,int(y)+k+2);xx,yy=np.meshgrid(xs,ys);r2=((xx-x)/rad)**2+((yy-y)/(rad*spread))**2
  z=np.maximum(0,1-r2)**3;np.add.at(out,(yy%N,xx%N),z*v)
 out=gaussian_filter(out,sigma=pitch_px*.18,mode='wrap');return (out-out.mean())/(out.std()+1.e-12)
skin=field(4.8,12800,.96);bead=field(11,2450,1.02);body=field(24,430,.98)
# Height is ±~8 µm across a 64 mm tile. No black specks or fake chipped edges.
h=(2.5e-6*np.tanh(skin*.72)+3.5e-6*np.tanh(bead*.75)+2.1e-6*np.tanh(body*.7))
dx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px_m);dy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px_m)
n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1)[:,:,None]
# 8-bit tangent normal is insufficient at subtle slopes. Retain 16-bit PNG using standard PNG writers.
import zlib,struct
def rgb16(path,x):
 a=np.clip(np.rint(x*65535),0,65535).astype('>u2')
 def chunk(typ,bs):return struct.pack('!I',len(bs))+typ+bs+struct.pack('!I',zlib.crc32(typ+bs)&0xffffffff)
 # Horizontal differences (PNG sub) compress this smooth, physical height field losslessly.
 rs=a.tobytes();st=a.shape[1]*6; rows=bytearray()
 for y in range(a.shape[0]):
  b=np.frombuffer(rs[y*st:(y+1)*st],dtype=np.uint8).copy();b[6:]=b[6:]-b[:-6];rows.extend(b'\x01'+b.tobytes())
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',a.shape[1],a.shape[0],16,2,0,0,0))+chunk(b'IDAT',zlib.compress(bytes(rows),9))+chunk(b'IEND',b''))
# Runtime RG8-ish compression is measured separately; retain source channels. The tiny surface is not geometric casting damage.
# Amplify the encoded slopes 8x, then scale them 1/8 in the material. This preserves
# subtle micro-normal precision in a small ordinary RG8-ready runtime map.
encoded=np.stack([-8*dx,8*dy,np.ones_like(h)],-1);encoded/=np.linalg.norm(encoded,axis=-1)[:,:,None]
im=np.rint((.5+.5*encoded)*255).astype('uint8');Image.fromarray(im).save(P/'TEX_Frame_Powder_NormalGL.png',optimize=True)
# 8bit normal uses (r,g)*2−1; computing z from xy is also valid after RG compression.
dd=im.astype(float)/255*2-1;slope=(dd[:,:,:2]/np.maximum(dd[:,:,2:3],.001))*.125
err=np.sqrt(((slope-n[:,:,:2]/n[:,:,2:3])**2).sum(2))

rough=.445+.020*np.tanh(bead*.73)+.011*np.tanh(skin*.63)+.006*np.tanh(body*.75)
Image.fromarray(np.rint(rough*255).astype('uint8')).save(P/'TEX_Frame_Powder_Roughness.png',optimize=True)
# Bonded opaque pigment should have almost constant albedo, as opposed to colored photographic grain.
base=np.array([79,87,84.]);ton=.48*np.tanh(body*.67)+.21*np.tanh(bead*.6)
Image.fromarray(np.rint(np.clip(base[None,None,:]+ton[:,:,None],0,255)).astype('uint8')).save(P/'TEX_Frame_Powder_BaseColor.png',optimize=True)
r={'author':'Original synthetic bonded, low-relief powder finish from coded fused domains. Pigment and roughness, not measured industrial/sample provenance.','tile_metres':tile_m,'texture_size':N,'height_um':[float(1e6*h.min()),float(1e6*h.max())],'height_rms_um':float(1e6*h.std()),'roughness_percentiles':np.percentile(rough,[1,50,99]).tolist(),'native_normal_scale':.125,'encoded_slope_error_degrees_p95':float(np.degrees(np.percentile(err,95))),'actual_normal_tilt_degrees_p95':float(np.degrees(np.percentile(np.arccos(n[:,:,2]),95))),'metallic':0.0,'files':{x.name:x.stat().st_size for x in sorted(P.glob('*.png'))}}
if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+'\n')
print(r)
