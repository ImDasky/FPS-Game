"""Original stoneware material for Ostra rendered source, not a claimed scan. Registered seam and semantic surface fields."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];D=R/'production/Map001/Props/B-PLANTER-003/textures';D.mkdir(exist_ok=True,parents=True)
W,H=1024,256;Y,X=np.mgrid[0:H,0:W];U=((X+.5)/W-.016)/.968;V=np.clip((1.-(Y+.5)/H-.04)/.92,0,1);t=U*2*np.pi
def smooth(a,b,x):
 k=np.clip((x-a)/(b-a),0,1);return k*k*(3-2*k)
def arc(q,w):return np.exp(-(np.arctan2(np.sin(t-q),np.cos(t-q))/w)**2)
# Five intentional glaze run locations on original vessel, rather than indiscriminate speckles or damage.
stops=[(.40,.093,.018),(1.80,.058,.024),(2.14,.093,.020),(3.80,.128,.034),(5.08,.078,.026)]
glaze_edge=.118+.014*np.sin(t*2+.2)+.006*np.sin(t*5+.32)
for phase,wide,amp in stops:glaze_edge-=arc(phase,wide)*amp
C=np.zeros((1024,1024,3),'uint8');N=np.zeros_like(C);Sh=np.zeros((1024,1024),'uint8')
for role in range(4):
 sl=slice((3-role)*H,(4-role)*H)
 if role==0:
  glaze=smooth(glaze_edge-.007,glaze_edge+.007,V);fired=np.array([167,119,87]);pool=np.exp(-((V-glaze_edge-.012)/.023)**2)
  # The gallery dries the high collar first. Accumulation remains almost imperceptible in three deep spots.
  seam=np.sin(2*t+1.1)+.42*np.sin(5*t+.8)
  mineral=(.59*np.sin(V*9+t*.0+.28*seam)+.29*np.sin(3*t-.8)*np.sin(V*6))*.8
  thrown=np.sin(2*np.pi*(36*V+.12*np.sin(2*t)+.11*np.sin(4*t+.7)));tiny=(.27*np.cos(2*np.pi*(79*V+.10*np.sin(3*t))))+(.10*np.sin(2*np.pi*(151*V+.15*np.sin(6*t))))
  # Broader rim/fire-break only on projected upper extent.
  lip=smooth(.968,.998,V)*(.58+.22*np.cos(2*t+.82));g=np.array([80,103,94])+np.array([3.6,4.3,4.7])[None,None,:]*mineral[:,:,None]-pool[:,:,None]*np.array([9.4,7.6,5.4])+lip[:,:,None]*np.array([22.,16.,9.])
  rgb=fired[None,None,:]+np.array([2.4,2.4,2.2])[None,None,:]*thrown[:,:,None];rgb=rgb*(1-glaze[:,:,None])+g*glaze[:,:,None]
  rough=.70*(1-glaze)+(.29+.028*mineral+.014*thrown-.045*pool+.049*lip)*glaze
  # Glaze fills tiny throwing marks but preserves a few physical horizontal turn traces, localized to formed body.
  height=((1-glaze)*.27+glaze*.19)*(thrown+.40*tiny)
 elif role==1:
  fall=smooth(.035,.31,V);ring=.66*np.sin(2*np.pi*(43*V+.17*np.sin(t)))+.27*np.cos(2*np.pi*(92*V+.1*np.cos(2*t)))
  flow=.65*np.cos(2*t-.2)*(.5+.5*np.sin(V*5))+.55*np.sin(V*8+.18*np.sin(3*t))
  rgb=np.array([109,125,107])+np.array([4.,5.,4.])[None,None,:]*flow[:,:,None]+(1-fall)[:,:,None]*np.array([-13.,-15.,-12.])
  rough=.37+.045*(1-fall)+.025*flow+.008*ring;height=.125*ring
 elif role==2:
  # Saucer shows its own less saturated glaze, stepped pooling only near its modeled lower return.
  bands=np.sin(2*np.pi*(9*V+.13*np.sin(2*t)));gl=smooth(.30+.035*np.cos(2*t),.37+.035*np.cos(2*t),V);pool=np.exp(-((V-.54)/.095)**2)
  raw=np.array([151,107,81]);g=np.array([92,110,99])+np.sin(t*2+.52)[:,:,None]*np.array([2.2,3.2,2.8])-pool[:,:,None]*np.array([7.,8.,6.])
  rgb=(1-gl[:,:,None])*raw[None,None,:]+gl[:,:,None]*g;rough=(1-gl)*.67+gl*(.34+.014*bands-.043*pool);height=.17*bands
 else:
  # Dry kiln foot and underside. Sparse local inclusions, not tile-wide directional fake damage.
  bands=.57*np.sin(2*np.pi*(70*V+.11*np.sin(3*t)))+.25*np.cos(2*np.pi*(152*V+.17*np.sin(2*t)))
  pinch=np.zeros_like(V)
  for i,(a,b) in enumerate([(1.83,.48),(2.04,.42),(4.83,.69),(.76,.36),(5.71,.31),(4.03,.8),(3.66,.65),(2.92,.78)]):
   pinch+=arc(a,.006+(i%3)*.002)*np.exp(-((V-b)/(.006+(i%2)*.003))**2)
  rgb=np.array([158,112,82])+bands[:,:,None]*np.array([3.3,3.,2.3])-pinch[:,:,None]*np.array([18.,16.,12.])
  rough=.725+.026*bands+.055*pinch;height=.23*bands-.20*pinch
 C[sl]=np.uint8(np.clip(np.round(rgb),0,255));Sh[sl]=np.uint8(np.clip(np.round(255*rough),0,255));sy,sx=np.gradient(height);nn=np.stack([-sx,sy,np.ones_like(sx)],2);nn/=np.linalg.norm(nn,axis=2)[:,:,None];N[sl]=np.uint8(np.round(127.5+nn*127.5))
for k,ar in [('BaseColor',C),('Roughness',Sh),('NormalGL',N)]:Image.fromarray(ar).save(D/f'Ostra_Ceramic_{k}.png',optimize=True)
rr={'owner':'Map001 original procedural glaze and fired clay authoring; no downloaded or reference-game imagery, no scan claims. Geometry physically models rolled rim, foot, drain, saucer return. Exterior/inner/saucer/dry band artwork intentionally distinct.','sRGB':'BaseColor only','linear':['Roughness','NormalGL'],'metallic':'0, nonmetal stoneware; no wasteful flat texture','roles':{},'source':{}}
for role in range(4):
 box=Sh[(3-role)*H:(4-role)*H];rr['roles'][str(role)]={'roughness_code_range':[int(box.min()),int(box.max())]}
for f in sorted(D.glob('*.png')):rr['source'][f.name]={'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'pixels':[1024,1024]}
(R/'proof/material-source-and-provenance.json').write_text(json.dumps(rr,indent=2)+'\n')
