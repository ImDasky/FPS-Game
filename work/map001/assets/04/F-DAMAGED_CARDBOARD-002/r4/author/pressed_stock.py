"""Local calendered score polish + raised pale paper fibers at the single tear. Rest of the stock is exact R2."""
from pathlib import Path
import os
import numpy as np
from PIL import Image
from form import seam_tear,tip
P=Path(__file__).resolve().parents[1];D=P/'production/maps';N=512; yy,xx=np.mgrid[0:N,0:N]
u=((xx+.5)/N*2-.02)/.96; v=(((1-(yy+.5)/N)*2)-.02)/.96
t=np.where(v<=.60,v/.60,1+(v-.60)/.40)
sel=(u>=0)&(u<=1)&(v>=0)&(v<=1)
# Both fields follow an actual die roll or an actual sheared/peeled material edge.
press=np.exp(-((u-.745)/.18)**2)*np.exp(-((t-.995)/.018)**2)*sel
rr=np.array([seam_tear(float(x)) for x in u[0]])[None,:]
tl=np.array([tip(0,float(x)) for x in u[0]])[None,:];b=(2-t)*tl-rr
margin=np.exp(-((b-.0007)/.0016)**2)*(rr>.0003)*sel*np.clip(.68+.30*np.sin(u*480+np.sin(u*89)),.29,.99)
for ch in ('Color','Rough','Normal'):
 src=np.asarray(Image.open(D/f'Inner_{ch}.png')).astype(float);arr=src.copy()
 if ch=='Color':arr=src+press[:,:,None]*np.array([12,11,8])+margin[:,:,None]*np.array([27,25,19])
 elif ch=='Rough':arr=src-press*23+margin*14
 else:
  # Base micro-normal strength diminishes only over compressed stock; crease itself belongs in geometry.
  arr[:,:,:2]=127.5+(src[:,:,:2]-127.5)*(1-.42*press[:,:,None])
 out=np.uint8(np.clip(np.rint(arr),0,255));dst=D/f'PressedInner_{ch}.png';tmp=D/f'PressedInner_{ch}.pending';Image.fromarray(out).save(tmp,format='PNG',optimize=True);os.replace(tmp,dst)
 print(ch,'altered texels',int(np.any(out!=src,axis=2).sum() if out.ndim==3 else (out!=src).sum()))
