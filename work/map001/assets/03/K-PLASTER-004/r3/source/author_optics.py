"""Two different actual optical sets at 192x144 mm: original thin paint film plus lime render.
Existing CC0 painted plaster optical data supports low-/mid-frequency pigment and roughness only. Native
form is not claimed as a scan. No pixel-noise field: individual deposited rollers grains, pinholes and lime grains."""
from pathlib import Path
import sys,json,hashlib,numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
from registered16 import load_crop
from profile import W,H
src,raw,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);meta=json.loads((src/'evidence/licensed-source.json').read_text())
N,Y=1024,768;b=36;step=W/N;assert abs(H/Y-step)<1e-12;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();xx=(690+(np.arange(N+b)+.5)*step)*2048/2000-.5;yy=(1250+(np.arange(Y+b)+.5)*step)*2048/2000-.5;x0=int(xx.min());x1=int(np.ceil(xx.max()))+1;y0=int(yy.min());y1=int(np.ceil(yy.max()))+1;y,x=np.meshgrid(yy-y0,xx-x0,indexing='ij');co=np.array([y,x]);photo={}
for role in ['Diffuse','Rough','AO']:
 spec=meta[role];p=raw/spec['file'];assert p.stat().st_size==spec['size'] and sha(p)==spec['sha256'];k=load_crop(p,x0,y0,x1,y1)/65535.;k=k[:,:,:-1] if k.shape[2] in [2,4] else k;photo[role]=np.stack([map_coordinates(k[:,:,i],co,order=1,mode='nearest') for i in range(k.shape[2])],axis=2)
def stitch(data,wrapwidth):
 z=data['Diffuse'].mean(2);rr=data['Rough'][:,:,0];m=np.abs(z[:,:b]-z[:,wrapwidth:wrapwidth+b])+.4*np.abs(rr[:,:b]-rr[:,wrapwidth:wrapwidth+b]);rows,cols=m.shape
 cost=m[0].copy();cost[:3]=1000;cost[-3:]=1000;track=np.zeros(m.shape,dtype='i1')
 for j in range(1,rows):
  opt=np.array([np.r_[1000,cost[:-1]]+.001,cost,np.r_[cost[1:],1000]+.001]);v=opt.argmin(0);track[j]=v-1;cost=m[j]+opt.min(0);cost[:3]=1000;cost[-3:]=1000
 cut=np.zeros(rows,'i');cut[-1]=np.argmin(cost)
 for j in range(rows-1,0,-1):cut[j-1]=cut[j]+track[j,cut[j]]
 blend=np.clip((cut[:,None]+2-np.arange(b)[None,:])/4.,0,1)[:,:,None];res={}
 for role,q in data.items():
  v=q[:,:wrapwidth].copy();v[:,:b]=v[:,:b]*(1-blend)+q[:,wrapwidth:wrapwidth+b]*blend;res[role]=v
 return res
photo=stitch(photo,N);photo=stitch({k:v.transpose(1,0,2) for k,v in photo.items()},Y);photo={k:v.transpose(1,0,2).copy() for k,v in photo.items()}
rng=np.random.default_rng(811073)
def populate(particles,material):
 h=np.zeros((Y,N),'f');mask=h.copy();dark=h.copy();summary={}
 for label,qty,rr,amp,polarity in particles:
  for _ in range(qty):
   cx=rng.uniform(0,N);cy=rng.uniform(0,Y);r=rng.uniform(*rr);rx=r/step;ry=rx*rng.uniform(.60,1.36);a=rng.uniform(0,6.28);ca,sa=np.cos(a),np.sin(a);n=int(np.ceil(max(rx,ry)))+1
   xx=np.arange(int(cx)-n,int(cx)+n+1);yy=np.arange(int(cy)-n,int(cy)+n+1);U,V=np.meshgrid(xx+.5-cx,yy+.5-cy);R=((U*ca+V*sa)/rx)**2+((-U*sa+V*ca)/ry)**2;D=np.clip(1-R,0,1);core=D**(1.3 if material=='film' else .8);m=core*rng.uniform(*amp);I=np.ix_(yy%Y,xx%N);h[I]+=polarity*m;mask[I]=np.maximum(mask[I],core*(.55 if polarity<0 else 1.));dark[I]=np.maximum(dark[I],core*(1. if polarity<0 else .2))
  summary[label]={'deposits':qty,'radii_mm':rr,'signed_height_mm':amp,'sign':polarity}
 return h,mask,dark,summary
hp,pm,pid,ps=populate([('embodied closed roller stipple',9800,(.14,.46),(.005,.024),1),('burst micro-eye',405,(.13,.33),(.005,.019),-1)],'film')
hm,gm,gid,gs=populate([('finite fine sand grains',17300,(.15,.59),(.015,.073),1),('lime blisters',960,(.21,.94),(.022,.118),1),('individual lime pore',2030,(.17,.61),(.016,.083),-1)],'lime')
high=lambda a:(a-gaussian_filter(a,4,mode='wrap'));recenter=lambda a:a-np.median(a)
color=photo['Diffuse'];l=photo['Diffuse'].mean(2);rough=photo['Rough'][:,:,0];ao=photo['AO'][:,:,0]
def save(k,a):Image.fromarray(a).save(out/k,compress_level=8)
def b8(a):return np.uint8(np.clip(np.rint(a*255),0,255))
def normals(z):
 X=(np.roll(z,-1,1)-np.roll(z,1,1))*.5/step;Y_=(np.roll(z,-1,0)-np.roll(z,1,0))*.5/step
 v=np.stack((-X,Y_,np.ones_like(z)),2);v/=np.sqrt((v*v).sum(2))[:,:,None];return b8(.5+.5*v)
def make(role,base,rough,baked,mask,z):
 save('Leda_'+role+'_BaseColor.png',b8(base));save('Leda_'+role+'_AO_Rough_Transfer.png',b8(np.stack((baked,rough,mask),2)));save('Leda_'+role+'_NormalGL.png',normals(z))
# The licensed paint scan's photo contributes moderate low-frequency optics, not the delamination shape.
c=np.array([.548,.622,.579]);body=np.clip(c+(recenter(l)*.31)[:,:,None]+high(l)[:,:,None]*.06+(pm*.006-pid*.013)[:,:,None],0.,1.)
make('Film',body,np.clip(.67+.38*recenter(rough)+.047*pid-.035*pm,.47,.87),np.clip(.97+.14*recenter(ao)-.09*pid,.69,1.),np.clip(pid,0,1),hp)
# Separate unpainted lime finish. Grain color, pore occlusion and response are coupled with material events.
q=np.array([.690,.666,.598]);mineral=q+(recenter(gaussian_filter(l,10,mode='wrap'))*.16+gm*.041-gid*.053)[:,:,None]+np.stack([(.013*gm),np.zeros_like(gm),-.012*gm],axis=2)
make('Lime',mineral,np.clip(.855+.025*gm+.055*gid+.07*recenter(rough),.71,.98),np.clip(.986-.20*gid-.038*gm,.68,1.),np.clip(gid,0,1),hm)
ans={'id':'K-PLASTER-004 / Leda','basis':['Original registered physical film/sand populations: geometry, color and roughness are coupled to physical deposition and pore construction, not uncorrelated noise.','Painted Plaster Wall by Amal Kumar / Poly Haven CC0, actual recovered registered Diffuse, Rough, AO 2K maps. Source sheet 2m across by existing project convention; selected optical region starts at [690,1250] mm. Tiled material size 192x144mm. No claim of an original scan or measured absolute strength.','Original native Geo roles: separate lime, primer and 0.14-0.20mm colored film. Macro geometry is not double-counted in normals.'], 'texel_mm':step,'fields':{'film':ps,'mineral':gs},'roles_source_pins':{k:v['sha256'] for k,v in meta.items() if k in ['Diffuse','Rough','AO']},'outputs':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(out.glob('Leda_*.png'))}}
(src/'evidence/original-optical-fields.json').write_text(json.dumps(ans,indent=2)+'\n');print(len(ans['outputs']),sum(x['bytes'] for x in ans['outputs'].values()))
