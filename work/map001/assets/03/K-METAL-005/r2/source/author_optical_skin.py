"""Original physical-scale foundry-skin and oxide material. Explicitly deposited bound sand impressions,
independent finish of an accessible casting crest and secondary mold-flow patches; no white-noise,
screenshot-derived height, copied museum iconography or claim this is a PBR scan."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
import cast_profile as c
d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True);S=2048;span=128.;mm=span/S;rng=np.random.default_rng(974260627)
r=np.arange(S,dtype='f')+.5;X=(r*mm)[None,:];Y=(r*mm)[:,None];skin=np.zeros((S,S),'f');dense=np.zeros_like(skin);contact=np.zeros_like(skin);shelter=np.zeros_like(skin)
def s01(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def sub(x,y,axisLength):return (x-y+axisLength*.5)%axisLength-axisLength*.5
# Broad thermal packing changes, deliberately low in optical amplitude and localized by shape.
pack=np.full((S,S),.52,'f');flows=[]
for i in range(14):
 cx,cy=rng.uniform(0,span,2);a,b,phi,dep=rng.uniform(7,23),rng.uniform(4,12),rng.uniform(0,np.pi),rng.uniform(-.20,.20)
 u=sub(X,cx,span);v=sub(Y,cy,span);xx=u*np.cos(phi)+v*np.sin(phi);yy=-u*np.sin(phi)+v*np.cos(phi);pack+=dep*np.exp(-1.9*((xx/a)**2+(yy/b)**2));flows.append([cx,cy,a,b,phi,dep])
pack=np.clip(pack,.2,.81);counts={}
def grain_batch(total,rad,amp,name,fine):
 for _ in range(total):
  cx,cy=rng.uniform(0,span,2);aa=rng.uniform(*rad);bb=aa*rng.uniform(.55,1.);ang=rng.uniform(0,np.pi);sa,co=np.sin(ang),np.cos(ang);phase=rng.uniform(-np.pi,np.pi);amp0=rng.uniform(*amp);H=float(pack[int(cy/mm)%S,int(cx/mm)%S]);amp0*=.67+.63*H
  sz=int(np.ceil(aa*1.30/mm))+1;ix=int(cx/mm);iy=int(cy/mm);xx=np.arange(ix-sz,ix+sz+1);yy=np.arange(iy-sz,iy+sz+1);x=(xx[None,:]+.5)*mm-cx;y=(yy[:,None]+.5)*mm-cy;u=(x*co+y*sa)/aa;v=(-x*sa+y*co)/bb;th=np.arctan2(v,u);rr=np.sqrt(u*u+v*v)*(1.+.077*np.cos(3*th+phase)+.038*np.sin(5*th-phase));p=s01((1.-rr)/.79)
  # Many grains touch/overlap, so floors are not equally spaced pits. More angular face-to-face bonds remain at contacts.
  target=dense if fine else skin;YX=np.ix_(yy%S,xx%S);target[YX]=np.maximum(target[YX],(amp0*p).astype('f'));contact[YX]+=np.minimum(1.,p)*(.17 if fine else .58)
 counts[name]=total
grain_batch(38400,(.19,.55),(.012,.052),'main grains in molding face',False)
grain_batch(84500,(.065,.23),(.004,.016),'finer independently sorted fines',True)
# Sparse, much smaller low gas marks than the genuine geometric pinholes in the witness; no high-contrast black stipple.
for i in range(285):
 cx,cy=rng.uniform(0,span,2);a=rng.uniform(.09,.33);b=a*rng.uniform(.65,1.0);sx=int(np.ceil(a/mm))+1;xx=np.arange(int(cx/mm)-sx,int(cx/mm)+sx+1);yy=np.arange(int(cy/mm)-sx,int(cy/mm)+sx+1);rr=np.hypot(((xx[None,:]+.5)*mm-cx)/a,((yy[:,None]+.5)*mm-cy)/b);f=s01((1.-rr)/.8);YX=np.ix_(yy%S,xx%S);shelter[YX]=np.maximum(shelter[YX],f)
H=-(skin+.62*dense+.025*shelter);H-=H.mean(dtype='f');Xder=(np.roll(H,-1,1)-np.roll(H,1,1))/(2*mm);Yder=(np.roll(H,-1,0)-np.roll(H,1,0))/(2*mm);n=np.stack([-Xder,Yder,np.ones_like(H)],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
def du(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def to8(x):return np.uint8(np.clip(np.rint(x*255.),0,255))
def save(name,im,sz=None):
 i=Image.fromarray(im)
 if sz is not None:i=i.resize(sz,Image.Resampling.LANCZOS)
 i.save(d/name,compress_level=7)
AO=np.clip(1.-.08*shelter-.033*skin/.045,.84,1.);bond=np.clip(contact/1.7,0,1)
# Oxide color is deliberately quiet and cool-neutral; light response carries the sand pattern.
value=1.+.075*(pack-.5)+.018*(bond-.54)-.026*shelter;RGB=np.stack([(56./255)*value,(59./255)*value,(62./255)*value],2)
rough=np.clip(.68+.12*(pack-.5)+.11*(.58-bond)+.075*shelter,.49,.90);oxideMetal=np.clip(.03+.13*(bond-.23)-.03*shelter,.0,.22)
save('Merrow_Skin_BaseColor.png',to8(RGB),(768,768));save('Merrow_Skin_AO_Rough_Metal.png',to8(np.stack([AO,rough,oxideMetal],2)),(1024,1024));save('Merrow_Skin_NormalGL.png',to8(n*.5+.5))
lo,hi=float(H.min()),float(H.max());save('Merrow_Skin_Height16.png',np.uint16(np.rint(np.clip((H-lo)/(hi-lo),0,1)*65535)))
w,h=768,512;x,y=np.meshgrid((np.arange(w)+.5)*c.W/w,c.H-(np.arange(h)+.5)*c.H/h);D=c.inner(x,y);W=c.wear(x,y);protection=np.exp(-((D-9.95)/1.3)**2);P=np.clip(-c.pit_at(x,y)/.30,0,1);save('Merrow_Local_Crest_Shelter.png',to8(np.stack([W,protection,P],2)))
out={'id':'K-METAL-005 R1','resolution':{'normal_original_height':[S,S],'shared_material_width_mm':span,'basecolor':[768,768],'AO_rough_metal':[1024,1024],'local_trim_crest':[w,h]},'source':'Original authored optical maps. The Met collection PD photographs #3665 & #196886 are grayscale references only for the relationship between dark recess and polished/molded crest. No historic iconography, photo pixels, scale-height or PBR scan is copied/claimed. Cadence and radii are chosen art values.','seed':974260627,'physical_profiles':counts,'secondary_gas_contacts':285,'registered_local_geometry_pits':len(c.pits),'macro_mold_cohorts':flows,'physical_height_calibration_mm':[lo,hi],'shared_micro_angular_slope_deg_p50_p95_p99':np.rad2deg(np.arccos(n[:,:,2].clip(-1,1))).reshape(-1)[::4].astype('f').tolist()[:0],'baseline_bounds':{'rough_p1_p50_p99':np.percentile(rough,[1,50,99]).tolist(),'metallic_p1_p50_p99':np.percentile(oxideMetal,[1,50,99]).tolist(),'dense_p1_p50_p99':np.percentile(bond,[1,50,99]).tolist()},'maps':{f.name:{'bytes':f.stat().st_size,'sha256':du(f)} for f in sorted(d.glob('Merrow_*.png'))}}
out['shared_micro_angular_slope_deg_p50_p95_p99']=np.percentile(np.rad2deg(np.arccos(n[:,:,2].clip(-1,1))),[50,95,99]).tolist()
(d.parent/'evidence/original-optics.json').write_text(json.dumps(out,indent=2)+'\n');print(out['baseline_bounds'],out['maps'])
