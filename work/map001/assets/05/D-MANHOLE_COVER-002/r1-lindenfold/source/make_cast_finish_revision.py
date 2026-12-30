"""Fictional decorative casting material (not scanned iron). Explicit submillimetre foundry pore lenses and local heel/crown polishing. Does not move a vertex or modify original map donors."""
from pathlib import Path
import sys,json,math,hashlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
r,donor=map(lambda x:Path(x).resolve(),sys.argv[1:3]);rout=r/'production/finish-r11';rout.mkdir(parents=True,exist_ok=True);N=768;size=.70;px=size/N;y,x=np.mgrid[0:N,0:N];X=(x+.5)*px-size/2;Y=size/2-(y+.5)*px;s=np.maximum(abs(X),abs(Y))
def src(name,mode):
 return np.asarray(Image.open(donor/('TEX_URB_Zinc_Weathered_001_'+name+'.png')).convert(mode).resize((N,N),Image.Resampling.LANCZOS),float)/255.
B=src('BaseColor','L');R=src('Roughness','L');oldN=src('NormalGL','RGB');bf=(B-B.mean())/max(B.std(),.04);rf=(R-R.mean())/max(R.std(),.04)
rng=np.random.default_rng(21597301);height=np.zeros((N,N),float);depos=np.zeros_like(height);pcount=0
# Physical millimetre model of moderately rough sand-cast faces; each lens is bounded and shallow, not a random per-pixel texture. Slightly denser in remaining as-cast pockets than the worn crown.
for i in range(16500):
 cx,cy=rng.uniform(-.35,.35,2);rx=rng.uniform(.00060,.00192);ry=rx*rng.uniform(.74,1.17);depth=rng.uniform(.000036,.00017)*(rx/.0014)**.4
 # Bounded flaws: mostly depressed cast micro-pits; a smaller granular crown population. Rare wider lenses are shallow, never large rust craters.
 pos=bool(rng.uniform()<.18);rad=math.ceil(max(rx,ry)/px*1.3)+1;u=int((cx+.35)/px);v=int((.35-cy)/px);I=slice(max(0,v-rad),min(N,v+rad+1));J=slice(max(0,u-rad),min(N,u+rad+1));rr=((X[I,J]-cx)/rx)**2+((Y[I,J]-cy)/ry)**2;profile=np.maximum(1-rr,0)**1.7
 height[I,J]+=profile*depth*(.58 if pos else -1.);depos[I,J]+=profile*(.33 if pos else .83);pcount+=1
# Restrained directional foot/heel burnish; two sheltered corners age more strongly, not a full perimeter halo.
heel=np.exp(-((.94*X-.35*Y-.015)/.115)**2);margin=np.exp(-((s-.295)/.023)**2);w1=np.exp(-((X+.19)/.076)**2-((Y-.266)/.062)**2);w2=np.exp(-((X-.235)/.048)**2-((Y+.217)/.084)**2);shelter=np.clip(.10+.08*margin+.33*w1+.24*w2+.048*gaussian_filter(bf,14)-.055*heel,0,.59)
# Small finishing tracks are confined to the footpath. They are fine radius shallow rubs, not deep damage.
rubs=np.zeros_like(height)
for i in range(60):
 cx,cy=rng.uniform(-.22,.22,2);le=rng.uniform(.007,.052);ww=rng.uniform(.00027,.00068);th=rng.normal(.50,.23);ca,sa=np.cos(th),np.sin(th);u=(X-cx)*ca+(Y-cy)*sa;v=-(X-cx)*sa+(Y-cy)*ca;profile=np.exp(-(v/ww)**2)*np.clip(1-(2*u/le)**2,0,1)**1.7;rub=profile*heel;rubs+=rub;height-=rub*rng.uniform(.000014,.000046)
height*=1-.18*heel;dy,dx=np.gradient(gaussian_filter(height,.36),px);nx=-dx+(oldN[:,:,0]*2-1)*.42;ny=dy+(oldN[:,:,1]*2-1)*.42;nz=np.ones_like(nx);nn=np.stack((nx,ny,nz),axis=2);nn/=np.sqrt(np.sum(nn**2,axis=2,keepdims=True));normal=np.rint((nn*.5+.5)*255).astype('uint8')
# Cooled graphite, faint local rust caught toward the old unsealed border, and gentle highlights across crowns. Exposure is not used to disguise the comparison.
lum=82+5.3*heel-4.4*margin+np.clip(bf,-3,3)*3.9+np.clip(rf,-3,3)*1.8+gaussian_filter(bf,10)*3.5-np.clip(depos,0,2.1)*5.7+np.clip(rubs,0,1.2)*6.2
cold=np.stack((lum*.99,lum,lum*1.012),2);warm=np.stack((lum*1.02+14,lum*.85+4,lum*.69+1),2);base=np.clip(cold*(1-shelter[:,:,None])+warm*shelter[:,:,None],15,146).astype('uint8');rough=np.clip(.71+.13*shelter-.051*heel+rf*.035+np.clip(depos,0,2.2)*.039-np.clip(rubs,0,1)*.065,.52,.90)
Image.fromarray(base).save(rout/'Lindenfold_cast_base.jpg',quality=87,subsampling=0)
Image.fromarray(np.rint(rough*255).astype('uint8')).save(rout/'Lindenfold_cast_rough.jpg',quality=85)
Image.fromarray(normal).save(rout/'Lindenfold_cast_normal.jpg',quality=94,subsampling=0)
vals={'scope':'Purpose-authored physical scale and age distribution for the new cast-effect game material; not an iron capture. No original geometry or source photo replaced. Normal map only below macro model scale.','new_finish_dims_pixels':[N,N],'metal_area_m':[size,size],'bounded_lenses':pcount,'negative_dish_depth_authored_max_mm':.17,'realized_shallow_height_percentile_1_99_mm':[float(z*1000)for z in np.percentile(height,[1,99])],'new_normal_RG_std_DN':[float(z)for z in normal[:,:,:2].std(axis=(0,1))],'original_shared_normal_RG_std_DN':[float(z)for z in (np.asarray(Image.open(donor/'TEX_URB_Zinc_Weathered_001_NormalGL.png'))[:,:,:2]).std(axis=(0,1))],'worn_paths':60,'stored':{p.name:{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}for p in rout.glob('*.jpg')}};(r/'evidence/cast-finish-revision.json').write_text(json.dumps(vals,indent=2)+'\n');print(vals)
