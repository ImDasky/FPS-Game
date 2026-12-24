"""Author a dedicated 31-cord directional jute atlas. All feature directions expressed in strand-local mm; no fake opacity holes, repeated all-over dirt, or stock imagery."""
from pathlib import Path
import os,numpy as np,json,hashlib
from PIL import Image
from weave import left,right,weft_bounds,NW,NF
D=Path(os.environ.get('WREN_STAGE',Path(__file__).resolve().parents[1]));out=D/'production/textures';out.mkdir(parents=True,exist_ok=True)
S=512;N=NW+NF;yy,xx=np.indices((S,S));u=np.clip(((xx+.5)/S-.008)/.984,0,1);l=(1-(yy+.5)/S)*N;lane=np.clip(l.astype(int),0,N-1)
circ=np.clip(((l-lane)-.08)/.84,0,1);U=2*np.pi
rgb=np.zeros((S,S,3));height=np.zeros((S,S));rough=np.zeros((S,S))
for j in range(N):
 warp=j<NW;k=j if warp else j-NW
 lo,hi=((left[k],right[k]) if warp else weft_bounds(k));length=hi-lo;s=u*length
 phase=.20*j+1.13*np.sin(j*.83);twist=U*(s/(4.6+.23*np.sin(j*.77))+.083*np.sin(s*.23+phase)+circ+phase)
 # Two spun strands wrap each other, exposed staple tufts follow the same axial twist. Ridge width and sheen differ between warp and cross picks.
 p=(1+np.cos(twist))*0.5;plateau=p**1.35
 thin=np.zeros((S,S));strand=np.zeros_like(thin)
 for n in range(5):
  drift=(.07+.02*np.cos(n+j))*np.sin(.145*s+.83*n+phase)
  dist=(circ+n*.211+phase+.021*s+drift)%1.;dist=np.minimum(dist,1-dist)
  envelope=(.50+.50*np.cos(.16*s+n*1.72+.51*j))**3.2
  strand+=np.exp(-(dist/(.045+.007*(n%2)))**2)*envelope
 for n in range(4):
  ct=.09+.81*((.754877666*(j+3)*(n+2)+.31)%1);lengthmm=4.5+3.2*np.sin(phase+n)**2
  axial=np.exp(-((s-ct*length)/lengthmm)**6);w0=.02+.019*(n%3)
  dd=(circ-(.17+.223*n+.021*(s-ct*length)+.053*np.sin(.21*s+phase)))%1;dd=np.minimum(dd,1-dd)
  thin+=axial*np.exp(-(dd/w0)**2)
 pale=4.2*np.sin(j*1.67)+1.4*np.sin(.23*s+phase)
 tone=(8.4*(plateau-.49)+8.5*(strand-.39)+8.2*thin+pale)
 if warp and j in (1,2,8):
  base=np.array([57,70,61]) if j in (1,2) else np.array([83,85,65]);tone*=.60
 else:base=np.array([136,115,86]) if warp else np.array([151,132,104])
 color=base+np.stack([tone,tone*.89,tone*.69],-1);R=np.clip(.87-.049*plateau-.027*strand+.021*np.sin(.078*s+phase),.775,.92)
 H=.016*(plateau-.45)+.024*(strand-.3)+.014*thin
 m=lane==j;rgb[m]=color[m];rough[m]=R[m];height[m]=H[m]
du=np.gradient(height,axis=1);dv=np.gradient(height,axis=0)
# No derivative across unrelated yarn rows/gutters.
pad=((l-lane)<.09)|((l-lane)>.91);dv[pad]=0
norm=np.dstack([-du/.125,dv/.215,np.ones_like(dv)]);norm/=np.linalg.norm(norm,axis=2)[:,:,None]
for s,a in [('BaseColor',np.clip(rgb,0,255)),('Roughness',rough*255),('NormalGL',(norm*.5+.5)*255)]:
 im=Image.fromarray(np.rint(a).astype('uint8'));im.save(out/('TEX_URB_WrenJuteWebbing_003_'+s+'.png'),optimize=True)
print([(p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(out.glob('*.png'))])
