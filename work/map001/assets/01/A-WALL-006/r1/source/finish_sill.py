"""Polish only the three existing sill profiles: real relief from the archived Concrete040
height, restrained to exposed weather surfaces. One small handling nibble on the central
nose is local, and both bearing ears and the two 6mm construction joints stay intact.
python -B finish_sill.py EXACT_HEIGHT_PNG OUTPUT
"""
import sys,math,json,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
from make_ribbon import Mesh
from build_glazing import caps
import make_ribbon
src,out=Path(sys.argv[1]),Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True);make_ribbon.OUT=out
lock=json.loads((Path(__file__).parent/'cast-height.lock.json').read_text());b=src.read_bytes();assert len(b)==lock['bytes'] and hashlib.sha256(b).hexdigest()==lock['sha256']
arr=np.asarray(Image.open(src),dtype='float32');assert arr.shape==(2048,2048)
filt=gaussian_filter(arr,9.6,mode='wrap');center=float(np.median(filt));scale=float(np.percentile(filt,92)-np.percentile(filt,8));field=np.clip((filt-center)/scale,-.85,.85)
def terrain(x,z):
 u=(x/1.4)%1*2048;v=(z/1.4)%1*2048;i=int(u)%2048;j=int(v)%2048;fx=u%1;fy=v%1
 return float((1-fx)*(1-fy)*field[j,i]+fx*(1-fy)*field[j,(i+1)%2048]+(1-fx)*fy*field[(j+1)%2048,i]+fx*fy*field[(j+1)%2048,(i+1)%2048])
def smooth(x):
 s=min(1,max(0,x));return s*s*(3-2*s)
def deflect(x,y,z,left,right):
 exposed=smooth((z-.147)/.052)*smooth((y-1.354)/.022)
 # Fully preserve end planes, breeding surfaces and the drip kerf; only the upper weather face is disturbed.
 h=terrain(x,z)*.0015*exposed*smooth((min(x-left,right-x)-.012)/.031)
 w=math.pow(max(0,1-((x-1.596)/.021)**2),2)*smooth((y-1.357)/.013)*smooth((z-.300)/.018)
 return (x,y+h-.0033*w,z-.0038*w)
BASE=[(.105,1.307),(.182,1.306),(.244,1.306),(.272,1.302),(.289,1.301),(.292,1.314),(.300,1.314),(.303,1.300),(.314,1.300),(.319,1.302),(.322,1.306),(.322,1.370),(.321,1.373),(.318,1.375),(.286,1.379),(.170,1.391),(.142,1.394),(.140,1.397),(.140,1.403),(.083,1.403),(.083,1.327),(.105,1.324)]
def emit(far):
 m=Mesh();base=BASE if not far else [BASE[k] for k in (0,2,3,4,5,6,7,8,10,11,13,15,18,19,20,21)]
 prof=[];start=[]
 for i,(z,y) in enumerate(base):
  zz,yy=base[(i+1)%len(base)];start.append(len(prof));n=1 if far else (max(1,math.ceil(math.hypot(zz-z,yy-y)/.026)) if min(y,yy)>1.365 and max(z,zz)>.15 else 1)
  for q in range(n):
   t=q/n;prof.append((z+(zz-z)*t,y+(yy-y)*t))
 outlines=[]
 for l,r in [(.215,1.370),(1.376,2.624),(2.630,3.785)]:
  n=math.ceil((r-l)/(.19 if far else .035)); stations=[l+(r-l)*i/n for i in range(n+1)]
  if l<1.596<r:stations+=([1.575,1.596,1.617] if far else [1.575,1.579,1.583,1.588,1.592,1.596,1.600,1.605,1.610,1.614,1.617])
  # Real tiny relief in the *Near* skin; at distance remove scan detail but keep the larger damaged nose landmark.
  stations=sorted(set(round(x,8) for x in stations))
  rings=[[deflect(x,y,z,l,r) for z,y in prof] for x in stations]
  # Ear clipping the actual subdivided section can lose collinear edges. Use unchanged original
  # end cap with all intermediate boundary vertices via a simple convex subtriangle fan for
  # each old ear triangles (extra points on boundary inherited explicitly, no T-junction).
  T=caps(base);K=len(prof)
  for cap,fl in ((rings[0],False),(rings[-1],True)):
   for i,j,k in T:
    contour=[]
    for a,b in ((i,j),(j,k),(k,i)):
     contour.append(cap[start[a]])
     if b==(a+1)%len(base):contour.extend(cap[t%K] for t in range(start[a]+1,(start[b] if start[b]>start[a] else start[b]+K)))
     elif a==(b+1)%len(base):contour.extend(cap[t%K] for t in range((start[a] if start[a]>start[b] else start[a]+K)-1,start[b],-1))
    center=tuple(sum(cap[start[ii]][d] for ii in (i,j,k))/3 for d in range(3))
    if fl:contour=contour[::-1]
    for z in range(len(contour)):m.tri(contour[z],contour[(z+1)%len(contour)],center)
  for i in range(len(rings)-1):
   p,q=rings[i],rings[i+1]
   for j in range(K):
    k=(j+1)%K;m.quad(p[j],q[j],q[k],p[k])
  outlines.append({'length_m':r-l,'stations':len(stations),'section_nodes':K})
 return m,outlines
o=[]
for far in (False,True):
 m,r=emit(far);o.append({'mesh':m.save('SM_URB_ThreeCastWeatherSills'+('_LOD1' if far else '')+'_006.obj'),'segments':r})
print(json.dumps(o,indent=2))
