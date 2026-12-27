"""Original, deterministic sheet-linoleum finish for Elsen. This is authored material, not a claimed photographic scan. A periodized profile of pressed cork/flour grains and intermittent torn pale fibres is shared consistently between color, roughness and shallow relief; no random-noise substitute for material construction."""
from pathlib import Path
from hashlib import sha256
from PIL import Image
import math,json
import numpy as np
from scipy.ndimage import gaussian_filter
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'production/Map001/Props/C-TABLE-005/textures';D.mkdir(parents=True,exist_ok=True)
R=1024;P=np.random.default_rng(9057701);grain=np.zeros((R,R),np.float32);tone=np.zeros_like(grain);fiber=np.zeros_like(grain);dust=np.zeros_like(grain)
def deposit(field,kind,count):
 f=np.zeros_like(field)
 for i in range(count):
  x,y=P.uniform(0,R,2);major=P.uniform(.85,3.2) if kind=='cork' else P.uniform(1.8,5.1);minor=major*P.uniform(.48,.88) if kind=='cork' else P.uniform(.3,.56);a=P.uniform(0,math.pi) if kind=='cork' else P.normal(.22,.35);ca,sa=np.cos(a),np.sin(a);amp=P.uniform(.32,1.);value=P.uniform(-1.,1.);r=math.ceil(major+1)
  xx=np.arange(math.floor(x)-r,math.floor(x)+r+1,dtype=int);yy=np.arange(math.floor(y)-r,math.floor(y)+r+1,dtype=int);u=xx[None,:]-x;v=yy[:,None]-y;p=(u*ca+v*sa)/major;q=(-u*sa+v*ca)/minor
  # Rounded irregular fleck sections, not a repeating procedural dot mask.
  sign=P.choice([-1,1]);s=p*p+(q+.16*sign*p*p)**2+P.uniform(-.1,.1)*p*p*p
  thick=np.clip(1.-s,0.,1.)**.65*amp
  yp=yy%R;xp=xx%R;idx=np.ix_(yp,xp);field[idx]=np.maximum(field[idx],thick);f[idx]+=thick*value
 return f
ctone=deposit(grain,'cork',36900);ftone=deposit(fiber,'fibre',890);gr=gaussian_filter(grain,.47,mode='wrap');ff=gaussian_filter(fiber,.38,mode='wrap');ct=gaussian_filter(ctone,.5,mode='wrap');ft=gaussian_filter(ftone,.45,mode='wrap')
# Calendar drum compresses fibre into sheet, so height is only tens of microns. Green pigment stays calm at room scale.
v=.68*ct+.32*gr
base=np.stack((101.+9.2*v+3.8*ff+2.1*ft,117.+7.9*v+3.1*ff+1.8*ft,101.+6.6*v+2.2*ff+1.5*ft),axis=-1)
rough=np.clip(.565+.045*gr+.016*ff-.022*np.maximum(ct,0),0,1);height=(22.*gr+7.*ff-6.*ct)*1.e-6;pitch=.420/R
nx=-(np.roll(height,-1,1)-np.roll(height,1,1))/(2*pitch);ny=(np.roll(height,-1,0)-np.roll(height,1,0))/(2*pitch);normal=np.stack((nx,ny,np.ones_like(nx)),axis=-1);normal/=np.linalg.norm(normal,axis=2,keepdims=True)
arr={'BaseColor':np.uint8(np.clip(np.rint(base),0,255)),'NormalGL':np.uint8(np.clip(np.rint((normal*.5+.5)*255),0,255)),'ARH':np.stack((np.uint8(np.clip(254.5-2.1*gr,0,255)),np.uint8(np.rint(rough*255)),np.uint8(np.clip(np.rint((height+6.e-6)/35.e-6*255),0,255))),axis=-1)}
maps={}
for k,u in arr.items():
 path=D/f'Elsen_PressedSheet_{k}.png';Image.fromarray(u).save(path,compress_level=9,optimize=False);maps[k]={'path':str(path.relative_to(ROOT)),'bytes':path.stat().st_size,'sha256':sha256(path.read_bytes()).hexdigest()}
rr={'scalar_physical_median_minmax_mm':[float(np.median(height)*1000),float(height.min()*1000),float(height.max()*1000)],'roughness_actual_range':[float(rough.min()),float(rough.max())]}
(ROOT/'proof/pressed-sheet-provenance.json').write_text(json.dumps({'source':'Original pressed-linoleum material authored for C-TABLE-005. Pigmented forest/sage binder, 36,900 periodized cork/flour impressions and 890 distributed short compressed fibre inclusions, not a scan. 0.420m tile at 1024. Real role-specific roughness and derivative normals from same measured-scale deposition rather than global noise, monochrome grunge or image generation. Existing real donor Wood092 and three existing separately authored original Tressa metal/thermoplastic finishes referenced separately.','channels':{'BaseColor':'sRGB','NormalGL':'OpenGL tangent; linear','ARH':'R cavity, G physical roughness, B local sub-0.035 mm relief; linear; nonmetal sheet'},'stats':rr,'outputs':maps},indent=2)+'\n')
print([(k,x['bytes'])for k,x in maps.items()],rr)
