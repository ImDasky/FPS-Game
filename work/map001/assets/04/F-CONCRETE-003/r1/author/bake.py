"""Registered genuine CC0 concrete and natural stone photographic fields, selected into an original atlas. Individual fracture-stone masks use the exact shape functions, not independently scattered speckles. Source photos stay as immutable already-present ordinary Git source bodies."""
from pathlib import Path
import os,io,hashlib,subprocess,json
from PIL import Image
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from build import P,D,DONOR,S,charts,domains,stones,core,sm
REPO=Path(os.environ['FPS_REPO']).resolve();foreign='work/map001/assets/03/K-STONE-001/donor/originals/worn_rock_natural_01_';head=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip();records={}
def fetch(path):
 b=subprocess.check_output(['git','-C',str(REPO),'show',head+':'+path]);im=Image.open(io.BytesIO(b));records[path]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'resolution':list(im.size)};return im.copy()
C={k:fetch(DONOR+k+'.png')for k in ('BaseColor','NormalGL','Roughness','AO','HeightSource16')};R={k:fetch(foreign+k+'_2k.png')for k in ['diff','nor_gl','rough','ao','disp']}
def read(im,u,v,off,w,h):
 a=np.asarray(im,dtype=np.float32);a/=65535 if a.max()>255 else 255
 if a.ndim==2:a=a[:,:,None]
 y=off[1]+(1-v)*h;x=off[0]+u*w;return np.stack([map_coordinates(a[:,:,i],[y,x],order=1,prefilter=False,mode='nearest')for i in range(a.shape[2])],axis=-1)
canvas={'BaseColor':np.tile(np.array([.49,.48,.45],np.float32),(S,S,1)), 'NormalGL':np.tile(np.array([.5,.5,1.],np.float32),(S,S,1)), 'Roughness':np.full((S,S,1),.83,np.float32),'AO':np.ones((S,S,1),np.float32),'HeightSource16':np.full((S,S,1),.5,np.float32)}
offs=[(122,715),(697,361),(388,112),(1140,1430),(420,1480),(1711,356),(1400,910)];ros=[(115,290),(410,1030),(1200,380),(190,595),(1020,206),(330,1350),(1494,732)];rt={'BaseColor':'diff','NormalGL':'nor_gl','Roughness':'rough','AO':'ao','HeightSource16':'disp'}
statistics=[]
for k,(name,(a,b,d,e)) in enumerate(charts):
 sh=max(0,int(S*(1-e))-6);eh=min(S,int(S*(1-b))+7);sx=max(0,int(S*a)-6);ex=min(S,int(S*d)+7);y,x=np.mgrid[sh:eh,sx:ex];u=np.clip(((x+.5)/S-a)/(d-a),0,1);v=np.clip(((1-(y+.5)/S)-b)/(e-b),0,1);w,h=domains[k];pix=(w/.68359375,h/.68359375)
 cf={key:read(im,u,v,offs[k],*pix)for key,im in C.items()};rel,covered,clast,occlusion,rim=core(u,v,k);stone={key:read(R[other],u,v,ros[k],w*3.3,h*3.3)for key,other in rt.items()}
 for maps in [cf,stone]:
  for scalar in ('AO','Roughness','HeightSource16'):maps[scalar]=maps[scalar][:,:,:1]
 # Original fracture surface is cement matrix with an exposed coarse mineral bed. Its registered relief has hard islands in genuine rock color; do not fake random noise.
 if k<3:
  base=cf['BaseColor']*np.array([1.045,1.039,1.016]);rough=np.clip(cf['Roughness']*.93+.062,.3,.99);norm=cf['NormalGL'];ao=cf['AO']*.98+.02;hh=.5+(cf['HeightSource16']-.5)*.19
 else:
  # Cast skin is a real continuous thin shoulder at the precise closure; backside rocks do not paint over the strip.
  if k==3:skin=sm((v-.03)/.095)*(1-sm((v-.19)/.15));skin=1-sm((v-.01)/.12)
  elif k==4:skin=sm((v-.92)/.08)*.45
  else:skin=np.clip(np.maximum(1-sm((u-.025)/.085),sm((v-.86)/.09))*.65,0,1)
  cov=np.clip(covered*(1-skin),0,1);mix=cov[...,None];c=cf['BaseColor'];photo=stone['BaseColor'];tone=np.mean(photo,axis=-1,keepdims=True);stone_col=clast*.83+photo*.17+np.clip(tone-.46,-.11,.12)*.22
  matrix=c*.69+photo*.31;matrix=matrix*.89+np.array([.065,.056,.045]);base=matrix*(1-mix)+stone_col*mix;base=base*(1-skin[...,None])+c*skin[...,None]
  rough=cf['Roughness']*.22+stone['Roughness']*.37+.37;rough=rough*(1-mix)+(stone['Roughness']*.62+.26)*mix;norm=cf['NormalGL']*(.23-mix*.12)+stone['NormalGL']*(.77+mix*.12)
  norm=norm*(1-skin[...,None])+cf['NormalGL']*skin[...,None];nv=norm*2-1;nv[:,:,:2]*=.73;nv/=np.clip(np.linalg.norm(nv,axis=-1,keepdims=True),1e-6,None);norm=nv*.5+.5
  ao=(cf['AO']*.48+stone['AO']*.52)*occlusion[...,None];ao*=1-.09*rim[...,None];ao=ao*(1-skin[...,None])+cf['AO']*skin[...,None]
  hh=.5+(stone['HeightSource16']-.5)*.25+(cf['HeightSource16']-.5)*.08+rel[...,None]*.027
 rgb=np.array(base);canvas['BaseColor'][sh:eh,sx:ex]=rgb;canvas['Roughness'][sh:eh,sx:ex]=rough;canvas['AO'][sh:eh,sx:ex]=ao;canvas['NormalGL'][sh:eh,sx:ex]=norm;canvas['HeightSource16'][sh:eh,sx:ex]=hh
 statistics.append({'chart':name,'concrete_original_px_origin':list(offs[k]),'concrete_px_footprint':list(pix),'rock_original_px_origin':list(ros[k]),'exposed_clast_count':len(stones.get(k,[])),'canvas_rect':[sx,sh,ex,eh],'physical_uv':list(charts[k][1])})
for n,a in canvas.items():
 bits=65535 if n=='HeightSource16'else 255;bb=np.rint(np.clip(a,0,1)*bits).astype('uint16'if bits==65535 else'uint8');Image.fromarray(bb[:,:,0]if bb.shape[2]==1 else bb).save(D/'maps'/('Fallow_'+n+'.png'),optimize=True)
(P/'author/donor-pins.json').write_text(json.dumps({'commit':head,'files':records,'license':['ambientCG Concrete040 – CC0 1.0, original official photo-scan retained, https://ambientcg.com/view?id=Concrete040','Poly Haven Worn Rock Natural 01 – CC0 photo data; original project donor, https://polyhaven.com/a/worn_rock_natural_01; no claim of exact mineral species.'],'charts':statistics},indent=2)+'\n');print('atlas',S,'physical charts',statistics,flush=True)
