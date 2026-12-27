"""Original Tressa R2 game-art finish; physical-role atlas assembled without borrowed imagery. No random pixel RGB grain.
512x512 source tile per role. Pressed/sprayed steel, tubular powdercoat, drawn zinc and moulded shoe surfaces differ."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'production/Map001/Props/C-TABLE-004/textures';Q=ROOT/'proof';D.mkdir(parents=True,exist_ok=True);Q.mkdir(exist_ok=True);n=512;y,x=np.mgrid[0:n,0:n];u=(x+.5)/n;v=(y+.5)/n;tw=np.pi*2
def periodic(seed,size):
 rng=np.random.default_rng(seed);acc=np.zeros((n,n),float)
 for _ in range(size):
  i,j=rng.uniform(0,n,2);sx,sy=rng.uniform(1.1,4.5,2);sk=rng.uniform(-.23,.23);a=rng.uniform(.25,.75);reach=int(np.ceil(3.4*max(sx,sy)));xx,yy=np.meshgrid(np.arange(int(i)-reach,int(i)+reach+1),np.arange(int(j)-reach,int(j)+reach+1));dy=(yy+.5-j)/sy;dx=(xx+.5-i)/sx+sk*dy;acc[np.ix_(yy[:,0]%n,xx[0]%n)]+=a*np.exp(-(dx**2+dy**2)*1.3)
 return acc
rows=[];report=[]
for k,(base,rough,mm,seed) in enumerate([((77,100,99),.43,175,5102),((52,61,59),.48,120,6127),((158,160,151),.292,45,7359),((44,44,41),.67,55,8003)]):
 if k<2:
  # Surface reflects coalescing wet droplets baked into a smooth sprayed film; simulate droplet support over a finite repeat.
  f=gaussian_filter(periodic(seed,4400 if k==0 else 6100),1.10,mode='wrap');f=np.tanh(f*1.13);broad=gaussian_filter(f,9.3,mode='wrap');broad-=broad.mean();fn=f-f.mean()
  h=(.017 if k==0 else .024)*fn;shade=fn*(1.55 if k==0 else 1.0)+5*broad;rr=rough-.042*fn-.12*broad
 elif k==2:
  # Separately milled plated fastener face has the directional runout of a finishing pass, no painted chipped-edge mask.
  draw=np.sin(tw*(u*63+.21*np.sin(tw*v*2)))+.42*np.sin(tw*(u*88+.065*np.cos(tw*v*7)));h=.0028*draw;shade=.95*draw;rr=rough+.024*draw
 else:
  # Fine parallel cavity witness tracks turn slowly across the rubber surface, not fixed speckle in albedo.
  flow=np.sin(tw*(u*31+.34*np.sin(tw*v)))**6;f=gaussian_filter(periodic(seed,2100),1.0,mode='wrap');h=.006*flow+.007*f;shade=.45*flow+.35*f;rr=rough-.019*flow-.008*f
 # Height in physical mm/texel; normal derivatives sampled in a wrapped patch.
 hx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*mm/n);hy=-(np.roll(h,-1,0)-np.roll(h,1,0))/(2*mm/n)
 normal=np.stack([-hx,-hy,np.ones_like(h)],2);normal/=np.linalg.norm(normal,axis=2)[:,:,None];rgb=np.rint(np.clip(np.array(base)+shade[:,:,None],0,255)).astype(np.uint8);rop=np.rint(np.clip(rr,0,1)*255).astype(np.uint8);norm=np.rint((normal*.5+.5)*255).astype(np.uint8);rows.append((rgb,rop,norm));report.append({'row':k,'role':['enamel_tray','graphite_tube','plated_fastener','moulded_sole'][k],'repeat_mm':mm,'roughness':list(map(float,[rr.min(),rr.max()])),'height_mm':list(map(float,[h.min(),h.max()]))})
files={}
for idx,nm in enumerate(['BaseColor','Roughness','NormalGL']):
 a=np.concatenate([q[idx] for q in rows],axis=0);p=D/('Tressa_FinishRoles_'+nm+'.png');Image.fromarray(a).save(p,compress_level=9);files[p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'resolution':[512,2048]}
(Q/'original-material-provenance.json').write_text(json.dumps({'asset':'C-TABLE-004 R2','origin':'Original authored physically interpreted game-art source; no photography, supplier scan, fabricated photos, commercial game extraction or external image dependency.','rows':report,'files':files},indent=2)+'\n')
