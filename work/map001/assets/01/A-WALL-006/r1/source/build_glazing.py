"""Ashcombe frontage: complete original returned window band, hollow perimeter extrusions,
paired glazed mullions, compressed seal seating and actual laminated panes. Visual game components.
Nothing functional outside the game is described or required. Godot metre axes, +Z exterior."""
from pathlib import Path
from math import sin,cos,hypot,sqrt,pi
from make_ribbon import Mesh
import sys,json
OUT=Path(sys.argv[1]) if __name__=="__main__" and len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'native'
import make_ribbon
make_ribbon.OUT=OUT
L,R=.344,3.656
B,T=1.403,2.544
F=.041
M1,M2=1.128,2.827
def ccw(poly):
 return list(poly) if sum(x[0]*poly[(i+1)%len(poly)][1]-x[1]*poly[(i+1)%len(poly)][0] for i,x in enumerate(poly))>0 else list(reversed(poly))
def rounded(poly,r,ns):
 poly=ccw(poly);out=[]
 for i,b in enumerate(poly):
  a=poly[i-1];c=poly[(i+1)%len(poly)];ab=hypot(a[0]-b[0],a[1]-b[1]);bc=hypot(c[0]-b[0],c[1]-b[1]);t=min(r,ab*.30,bc*.30)
  p=(b[0]+(a[0]-b[0])*t/ab,b[1]+(a[1]-b[1])*t/ab);q=(b[0]+(c[0]-b[0])*t/bc,b[1]+(c[1]-b[1])*t/bc)
  for j in range(ns+1):
   v=j/ns;out.append(tuple((1-v)**2*p[k]+2*v*(1-v)*b[k]+v*v*q[k] for k in [0,1]))
 return out
def caps(poly):
 poly=ccw(poly);ix=list(range(len(poly)));out=[]
 def area(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 while len(ix)>3:
  for pos,j in enumerate(ix):
   i=ix[pos-1];k=ix[(pos+1)%len(ix)];a,b,c=poly[i],poly[j],poly[k]
   if area(a,b,c)<=1e-12:continue
   if any(h not in (i,j,k) and min(area(a,b,poly[h]),area(b,c,poly[h]),area(c,a,poly[h]))>=-1e-12 for h in ix):continue
   out.append([i,j,k]);ix.remove(j);break
  else:raise ValueError(('invalid polygon',poly,ix))
 return out+[ix]
def solid(m,poly,fun,z=1.,inner=None):
 poly=ccw(poly);N=len(poly);verts=[fun(u,v,w) for w in (0,1) for u,v in poly]
 faces=[]
 for i in range(N):
  j=(i+1)%N;faces.append([i,N+i,N+j,j])
 if inner is not None:
  inner=ccw(inner);assert len(inner)==N;verts += [fun(u,v,w) for w in (0,1) for u,v in inner]
  for i in range(N):
   j=(i+1)%N;faces.extend([[2*N+i,2*N+j,3*N+j,3*N+i],[i,j,2*N+j,2*N+i],[N+i,3*N+i,3*N+j,N+j]])
 else:
  for tri in caps(poly):faces.append(tri);faces.append([N+i for i in tri[::-1]])
 def det(a,b,c):
  return a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0])
 signed=sum(det(verts[f[0]],verts[f[j]],verts[f[j+1]])/6. for f in faces for j in range(1,len(f)-1));assert abs(signed)>1e-11
 for f in faces:
  if signed<0:f=f[::-1]
  for j in range(1,len(f)-1):m.tri(verts[f[0]],verts[f[j]],verts[f[j+1]],z)
def perimeter(which):
 # True matching diagonals. Each paired extrusion stops 0.35mm shy of its ideal sharing
 # plane, leaving a tiny assembly line; a continuous recessed rubber frame covers the rear.
 e=.00035
 if which=='lower':return lambda u,z,t:((R-u-e) if t else L+u+e,B+u,z)
 if which=='upper':return lambda u,z,t:((R-u-e) if t else L+u+e,T-u,z)
 if which=='west':return lambda u,z,t:(L+u,(T-u-e) if t else B+u+e,z)
 return lambda u,z,t:(R-u,(T-u-e) if t else B+u+e,z)
def mullion(x):return lambda u,z,t:(x+u,(T-F-.0004) if t else B+F+.0004,z)
def frame(far):
 m=Mesh();n=1 if far else 3
 pp=[(0.,.078),(.033,.078),(.038,.083),(.038,.121),(.041,.126),(.041,.1445),(.037,.148),(0.002,.148),(0.,.146)]
 inn=[(.002,.080),(.032,.080),(.036,.084),(.036,.122),(.039,.127),(.039,.1437),(.036,.146),(.0028,.146),(.002,.1449)]
 p=rounded(pp,.0015,n);i=rounded(inn,.0008,n)
 for where in ('lower','upper','west','east'):solid(m,p,perimeter(where),.18,i)
 # Asymmetric 3-light rhythm; mullions sit behind front plane of perimeter, with a
 # depressed shadow line on either side of the visible pressure cap.
 pc=[(-.0205,.0835),(.0205,.0835),(.0222,.086),(.0222,.128),(.018,.133),(.018,.1385),(.014,.1425),(-.014,.1425),(-.018,.1385),(-.018,.133),(-.0222,.128),(-.0222,.086)]
 ic=[(-.0189,.0853),(.0189,.0853),(.0204,.087),(.0204,.1273),(.0163,.1323),(.0163,.1378),(.0133,.1408),(-.0133,.1408),(-.0163,.1378),(-.0163,.1323),(-.0204,.1273),(-.0204,.087)]
 for x in (M1,M2):solid(m,rounded(pc,.0010,n),mullion(x),.18,rounded(ic,.0007,n))
 return m
def gaskets(far):
 m=Mesh();n=1 if far else 2
 # The dark weather crease is separate geometry, not a painted black flat line.
 pg=[(.035,.127),(.043,.127),(.047,.1318),(.049,.1368),(.048,.1389),(.045,.1413),(.0408,.1413),(.0395,.1374),(.035,.1366)]
 for k in ('lower','upper','west','east'):solid(m,rounded(pg,.0007,n),perimeter(k),.18)
 # Back bedding uses actual whole perimeter behind the miter seam; visibly recessed at joins.
 for side in (-1,1):
  pc=[(side*(u-.041+.018),z-.0058) for u,z in pg]
  for x in (M1,M2):solid(m,rounded(pc,.00065,n),mullion(x),.18)
 return m
def panes(far):
 m=Mesh()
 for i,(a,b) in enumerate([(L+.045,M1-.022),(M1+.022,M2-.022),(M2+.022,R-.045)]):
  # Inert 7.0mm sheet, correctly seated under visible gaskets with original shallow chamfer.
  yy0=B+.044;yy1=T-.044;be=.0011;pt=[(a+be,yy0),(b-be,yy0),(b,yy0+be),(b,yy1-be),(b-be,yy1),(a+be,yy1),(a,yy1-be),(a,yy0+be)]
  solid(m,pt,lambda x,y,t:(x,y,.1350 if t else .1280),1.)
 return m
def feet(far):
 # Two real compressed seal beds at the exposed stone-to-stone joints. Slightly set down
 # from the stone top so the eye sees a construction gap without looking through the façade.
 m=Mesh();prof=[(.104,1.313),(.282,1.308),(.311,1.307),(.317,1.309),(.317,1.370),(.292,1.372),(.170,1.383),(.104,1.390)]
 for a,b in [(1.370,1.376),(2.624,2.630)]:solid(m,prof,lambda z,y,t:(b if t else a,y,z),1.)
 return m
if __name__=='__main__':
 result=[]
 for far in (False,True):
  for name,fun in [('HollowRibbonFrames',frame),('RecessedGlazingSeals',gaskets),('ThreeSeatedGlassLights',panes),('InsetSillJointBeds',feet)]:
   m=fun(far);result.append(m.save('SM_URB_'+name+('_LOD1' if far else '')+'_006.obj'))
 print(json.dumps(result,indent=2))
