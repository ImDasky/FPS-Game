"""Original role-specific PBR atlas for Marin display frame. Wood is an external verified existing shared-FPS dependency."""
import numpy as np,json,hashlib
from PIL import Image
from pathlib import Path
R=Path(__file__).resolve().parents[1];T=R/'production/Map001/Props/C-SHELVING-002/textures';T.mkdir(exist_ok=True,parents=True)
W,H=512,256;Y,X=np.mgrid[0:H,0:W];C=np.zeros((H*3,W,3),'uint8');Nr=np.zeros_like(C);Rg=np.zeros((H*3,W),'uint8');Me=Rg.copy()
for j,label in enumerate(['enamel','zinc','phenolic']):
 # Original OBJ has bottom-origin UV, as does Blender. PNG row0 receives top atlas role.
 S=slice((2-j)*H,(3-j)*H);u=(X+.5)/W;v=(Y+.5)/H
 if label=='enamel':
  # Well-kept municipal shelving: two weak orange-peel length scales, no random chips.
  flow=.44*np.sin(2*np.pi*(7*u+3*v+.15*np.sin(2*np.pi*2*v)))*np.sin(2*np.pi*(4*u-7*v))
  stip=.29*np.cos(2*np.pi*(41*u+6*v+.12*np.sin(2*np.pi*17*v)))*np.cos(2*np.pi*(7*u+29*v))
  base=np.array([65,81,75]);pig=.76*flow;rough=.46+.028*flow+.012*stip;h=.18*stip;metal=0
 elif label=='zinc':
  # Fine straight roll marks, slight lateral sheen; section ends are real geometry.
  rolls=np.zeros_like(u)
  for k in range(42):
   lk=(k+.4*np.sin(k*1.8+1.0))/42;rolls+=(.5+.5*np.sin(k*1.31)**2)*np.exp(-((v-lk-.0008*np.sin(u*17+k))/.0022)**2)
  base=np.array([143,149,139]);pig=-4.2*rolls+.9*np.sin(2*np.pi*u);rough=.36+.12*rolls;h=.17*rolls;metal=.91
 else:
  # Molded foot and thin setting strip; subdued directionality along the actual extrusion.
  trace=.64*np.sin(2*np.pi*(13*v+.22*np.sin(2*np.pi*2*u)))+.20*np.cos(2*np.pi*(35*v+.15*np.sin(2*np.pi*2*u)))
  base=np.array([47,48,43]);pig=.70*trace;rough=.69+.028*trace;h=.095*trace;metal=0
 C[S]=np.clip(base+pig[:,:,None]*np.array([1,.9,.84]),0,255).astype('uint8');Rg[S]=np.uint8(np.round(255*np.clip(rough,0,1)));Me[S]=round(255*metal)
 vy,vx=np.gradient(h);normal=np.stack([-vx,vy,np.ones_like(vx)],axis=2);normal/=np.linalg.norm(normal,axis=2)[:,:,None];Nr[S]=np.uint8(np.round(127.5+normal*127.5))
for k,a in [('BaseColor',C),('NormalGL',Nr),('Roughness',Rg),('Metallic',Me)]:Image.fromarray(a).save(T/f'Marin_Frame_{k}.png',optimize=True)
j={'own':{},'material_roles':['Satin dark-green painted steel frames and ledgers: dielectric, roughness ~.46, fine formed paint.','Separately formed zinc ticket strip/keepers: .91 metallic; fine directional roll.','Phenolic feet/setting strips: slightly warm, dry .69 roughness, discrete extruder traces.'],'wood':'See C-TABLE-003 real licensed Wood092 face original and separate new endcut; no new donor texture cost/duplication in this prefab.'}
for p in sorted(T.glob('*.png')):j['own'][p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'resolution':[512,768]}
(R/'proof/original-materials-and-reuse.json').write_text(json.dumps(j,indent=2)+'\n')
