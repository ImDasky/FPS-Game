"""Four original woven textiles. Construct actual crossed warp & weft reliefs and alternating over/under; no random RGB speckle. A few long fibre slubs run along threads. Linear ARH=occlusion,roughness,positive-height preview. NormalGL is derived metrically in millimetres. Separate Wood092 scans reused unaltered in specimen scene."""
from pathlib import Path
import numpy as np,math,json,hashlib
from PIL import Image
r=Path(__file__).resolve().parents[1];out=r/'production/Map001/Props/C-BED_MATTRESS-001/textures';out.mkdir(exist_ok=True,parents=True)
N=768;i,j=np.mgrid[0:N,0:N];u=(j+.5)/N;v=(i+.5)/N;tc=2*math.pi
# Each upload is UV resolved and finite; distinct fibres rather than four tint edits.
definitions=[
 ('ticking',112,124,120.,.15,(201,195,173),.80,'cotton ticking with paired, sparse indigo woven pinstripes'),
 ('welt',38,44,120.,.20,(164,154,127),.73,'biased two-ply natural braided piping cord'),
 ('linen',96,104,120.,.17,(211,204,180),.82,'unbleached plain-weave pillow linen with yarn-local slubs'),
 ('blanket',82,90,180.,.43,(145,82,57),.86,'muted brick/russet herringbone throw, alternate raised twill directions and binding'),
]
imgs=[[],[],[]];summary=[]
def wave(q):return .5+.5*np.cos(tc*q)
for n,wu,wv,mms,amp,col,rr,desc in definitions:
 x=u*wu+.07*np.sin(tc*v*2.)+.04*np.sin(tc*(v*3+u));y=v*wv+.06*np.sin(tc*(u*3-v))
 if n=='welt':x=(u+v)*wu;y=(v-u)*wv
 ix=np.floor(x).astype(int);iy=np.floor(y).astype(int)
 if n=='blanket':
  # Herringbone chevrons with three-up/three-down float. Reverses every twelve warp threads, not a diagonal colored print.
  phase=np.where((ix//12)%2==0,ix,-ix);over=(np.mod(phase+iy,6)<3);palette=np.where((iy%6)<3,1.052,.948)
 elif n=='welt':over=np.mod(ix+iy,3)<2;palette=1+.02*np.cos(tc*(v-u)*14)
 else:over=((ix+iy)%2)==0;palette=np.ones_like(u)
 warp=np.exp(-np.abs((np.mod(x,1.)-.50)/(.40 if n=='blanket'else .365))**2.8)
 weft=np.exp(-np.abs((np.mod(y,1.)-.50)/(.405 if n=='blanket'else .350))**2.6)
 # Raised top yarn and its tucked neighbour. Alternation is kept in height, roughness and pigment, not noise.
 height=amp*np.maximum(warp*(.46+.52*over),weft*(.98-.52*over))
 fiber_w=.016*np.sin(tc*(6*x+.13*np.sin(tc*v*4)));fiber_f=.014*np.sin(tc*(6*y+.14*np.sin(tc*u*3)));height+=amp*(fiber_w*warp*over+fiber_f*weft*~over)
 irregular=.5+.5*np.cos(tc*(ix*7/max(wu,1)+v*2.));slub=np.exp(-((irregular-.06)/.09)**2)*warp*.14
 if n in ['ticking','linen']:height+=amp*slub
 occlusion=np.clip(.76+.20*np.minimum(warp+weft,1.0)+.036*(height/amp),0,1);rough=np.clip(rr+.052*(1-height/amp)+.014*(weft-warp),.04,.99)
 pigment=(.965+.055*height/amp+.027*slub)*palette
 rgb=np.array(col)[None,None,:]*pigment[:,:,None]
 if n=='ticking':
  # 120mm physical repeat, a pair of blue-grey threads in each repeating stripe family. Correct distinct warp strands.
  stripe=np.isin(np.mod(ix,wu),[19,20,26]);st=np.clip(warp*(.40+.58*over)*stripe,0,1);rgb=rgb*(1-st[:,:,None])+(np.array([109,127,128])[None,None,:]*pigment[:,:,None])*st[:,:,None]
 if n=='blanket':
  warpcol=np.array([137.,74,54]);weftcol=np.array([157.,97,66]);st=np.clip(warp*(.48+.45*over),0,1);rgb=(weftcol+(warpcol-weftcol)*st[:,:,None])*pigment[:,:,None]
 dhx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.5/(mms/N);dhy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*.5/(mms/N);nn=np.stack((-dhx,dhy,np.ones_like(u)),axis=-1);nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
 def byte(a):return np.uint8(np.clip(np.rint(a),0,255))
 imgs[0].append(byte(rgb));imgs[1].append(byte(np.stack([occlusion,rough,np.clip(height/(amp*1.28),0,1)],axis=-1)*255));imgs[2].append(byte((nn*.5+.5)*255))
 summary.append({'role':n,'method':desc,'tile_mm':mms,'vertical_height_range_mm':[float(height.min()),float(height.max())],'authored_yarns':[wu,wv],'roughness_range':[float(rough.min()),float(rough.max())]})
files=[]
for nm,stack in zip(['BaseColor','ARH','NormalGL'],imgs):
 p=out/f'Mere_WovenRoles_{nm}.png';Image.fromarray(np.concatenate(stack,axis=0)).save(p,optimize=True);files.append({'role':nm,'path':'textures/'+p.name,'size':list(Image.open(p).size),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(r/'proof/textile-provenance.json').write_text(json.dumps({'source':'Original digital yarn-structure art authored expressly for C-BED_MATTRESS-001; not photographs or photogrammetry. Linear red ambient occlusion, green Roughness, blue positive local height; nonmetal (0) except none. Actual Wood092 end/face finish remains a separate existing CC0 project dependency.','roles':summary,'files':files},indent=2)+'\n');print([(x['role'],x['bytes']) for x in files])
