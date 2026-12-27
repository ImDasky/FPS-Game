"""Generate new vector-authored opal numeral/control atlas. Geometry, not extracted type or historical pixels.
Run in source tree with Python + NumPy/Pillow. The runtime plate's original design uses a restrained 04,
locator ring and non-emitting keyline. Four independent samples in each pixel axis; deterministic."""
import numpy as np
from PIL import Image
from pathlib import Path
import hashlib
p=Path(__file__).resolve().parents[1]/'production';p.mkdir(exist_ok=True,parents=True);W,H=1024,512
def poly(x,y,points):
 a=np.zeros_like(x,dtype=bool)
 for (x0,y0),(x1,y1) in zip(points,points[1:]+points[:1]):
  a^=((y0>y)!=(y1>y))&(x < (x1-x0)*(y-y0)/(y1-y0+1e-30)+x0)
 return a
def masks(x,y):
 # Physical plaque is 0.418m × 0.150m; ratio-correct circles and stroke widths.
 X=x*.418;Y=y*.150
 def oval(cx,cy,rx,ry,n):return (np.abs((X-cx)/rx)**n+np.abs((Y-cy)/ry)**n)<1
 outer=oval(.195,.076,.0318,.0459,2.28);counter=oval(.195,.0762,.0206,.0354,2.24)
 zero=outer&~counter
 # Bespoke open-top four, with a continuous relieved crossbar and a real triangular counter.
 four=poly(X,Y,[(.290,.031),(.303,.031),(.303,.086),(.3165,.086),(.3165,.097),(.303,.097),(.303,.122),(.2914,.122),(.2914,.097),(.2495,.097),(.2495,.087)])&~poly(X,Y,[(.2908,.047),(.2908,.086),(.2604,.086)])
 r=np.hypot(X-.070,Y-.0778);ring=(r>.0194)&(r<.0242);dot=r<.00615
 stack=zero|four|ring|dot
 rule1=(np.abs(X-.1132)<.00076)&(Y>.038)&(Y<.115)
 rule2=(X>.041)&(X<.370)&(np.abs(Y-.134)<.00052)
 key=rule1|rule2
 # Registration blocks are printer alignment marks only, never emissive.
 reg=(X>.352)&(X<.368)&(Y>.119)&(Y<.121)
 return stack,key|reg,(zero|four)
pix=np.zeros((H,W,3),np.uint16)
for i in range(4):
 for k in range(4):
  y,x=np.mgrid[0:H,0:W];x=(x+(i+.5)/4)/W;y=(y+(k+.5)/4)/H
  for c,a in enumerate(masks(x,y)):pix[:,:,c]+=a
im=Image.fromarray(np.rint(pix*255/16).astype('uint8'),'RGB');f=p/'TX_URB_VarrisStairIndex04_Control.png';im.save(f,compress_level=9,optimize=False);print(f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest())
