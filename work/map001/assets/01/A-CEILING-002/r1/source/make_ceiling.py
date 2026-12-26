"""Original Merrin A-CEILING-002: 4 x 4m civic service soffit. Room -Y, plenum +Y;
single physical 116mm nominal clear throat, 17mm visibly returned collar, wider opening above;
closed outer surfaces and 4m floor-socket borders. Decorative static game art only.
Default fixture position (2,0,2), not an alteration of an earlier uncut ceiling or a lighting asset.
"""
from pathlib import Path
import sys,math,json
from math import pi,sin,cos,hypot,atan2
from part_io import Mesh
import part_io
CENTRE=(2.,2.)
def angles(n,cornerboxes=()):
 a=set(round(j*2*pi/n,12) for j in range(n))
 for box in cornerboxes:
  for x in (box[0],box[1]):
   for z in (box[2],box[3]):
    t=atan2(z-2,x-2)%(2*pi);a.add(round(t,12))
 return sorted(a)
def radius_rect(t,b):
 u,w=cos(t),sin(t);dx=(b[1]-2 if u>0 else 2-b[0])/max(abs(u),1e-14);dz=(b[3]-2 if w>0 else 2-b[2])/max(abs(w),1e-14)
 return min(dx,dz)
def lathe_sections(m,xsec,ang,levelmode=None,reverse=False):
 # Section entries use either a fixed radius or a metric rectangle, sheet height at each station.
 cs=[]
 for rr,y in xsec:cs.append([(2.+(rr if isinstance(rr,(float,int)) else radius_rect(t,rr))*cos(t),y,2.+(rr if isinstance(rr,(float,int)) else radius_rect(t,rr))*sin(t)) for t in ang])
 N=len(ang);arc=0.
 for i in range(len(cs)):
  A,B=cs[i],cs[(i+1)%len(cs)];mode=levelmode[i] if levelmode else 'metric'
  d=hypot(A[0][0]-B[0][0],A[0][1]-B[0][1])
  for j in range(N):
   k=(j+1)%N;p=[A[j],A[k],B[k],B[j]]
   if mode=='sheet':
    # continuous angular chart on the spun return, wrap once on a straight grain seam
    ta=ang[j];tb=ang[k] if k else 2*pi;u=(ta*.068/.18,tb*.068/.18);v=(arc/.18,(arc+d)/.18);uv=[(u[0],v[0]),(u[1],v[0]),(u[1],v[1]),(u[0],v[1])]
   elif mode=='flat':uv=[(.5*q[0]+.287,.5*q[2]-.173) for q in p]
   else:uv=None
   if reverse:p=list(reversed(p));uv=None if uv is None else list(reversed(uv))
   for tri in ((0,1,2),(0,2,3)):m.tri(*(p[q] for q in tri),2.,None if uv is None else [uv[q] for q in tri])
  arc+=d
 return m
FULL=(0,4,0,4);IN=(.082,3.918,.082,3.918);CENT=(1.373,2.627,.086,3.914)
def core(far):
 a=angles(40 if far else 112,[FULL]);sect=[(FULL,.019),(.0815,.019),(.0799,.0207),(.0785,.024),(.0785,.154),(.0794,.157),(.082,.160),(FULL,.160)]
 return lathe_sections(Mesh(),sect,a)
def edge(far):
 # The continuous 82mm perimeter bearing face always hits y=0 at the modular boundary.
 # A real cut-back on its inside edge stops the reveal from reading as a painted black line.
 xsec=[(FULL,0.),(IN,0.),((.083,3.917,.083,3.917),.0011),((.0834,3.9166,.0834,3.9166),.0030),((.082,3.918,.082,3.918),.009),((.082,3.918,.082,3.918),.019),(FULL,.019)]
 if far:xsec=[xsec[i] for i in (0,1,3,5,6)]
 return lathe_sections(Mesh(),xsec,angles(12,[FULL,IN]),['flat']+['metric']*(len(xsec)-1))
def cap_tris(poly):
 index=list(range(len(poly)))
 def ar(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(poly,poly[1:]+poly[:1]))<0:index.reverse()
 res=[]
 while len(index)>3:
  for j,n in enumerate(index):
   a=index[j-1];b=index[(j+1)%len(index)]
   if ar(poly[a],poly[n],poly[b])<=1e-13:continue
   if any(m not in (a,n,b) and min(ar(poly[a],poly[n],poly[m]),ar(poly[n],poly[b],poly[m]),ar(poly[b],poly[a],poly[m]))>=-1e-13 for m in index):continue
   res.append((a,n,b));index.remove(n);break
  else:raise ValueError('bad panel section')
 return res+[tuple(index)]
def fields(far):
 m=Mesh()
 for side in ('west','east'):
  a,b=.086,1.365
  # Flat y=.0045 field; drawn bevel and small reverse shadow return before the real backed 8mm strip joint.
  sec=[(a,.0055),(a+.001,.0045),(b-.0041,.0045),(b-.0022,.0048),(b-.0008,.0059),(b,.0075),(b,.0125),(b-.0017,.014),(b-.0017,.019),(a,.019)]
  if far:sec=[sec[i] for i in (0,1,2,4,5,7,8,9)]
  if side=='east':sec=[(4-x,y) for x,y in sec][::-1]
  Q=cap_tris(sec);p=[(x,y,.086) for x,y in sec];q=[(x,y,3.914) for x,y in sec]
  for i,j,k in Q:m.tri(p[k],p[j],p[i],2.);m.tri(q[i],q[j],q[k],2.)
  for i in range(len(p)):
   j=(i+1)%len(p);pts=[p[i],p[j],q[j],q[i]];uv=[(.5*x+.287,.5*z-.173) for x,y,z in pts] if abs(sec[i][1]-sec[j][1])<1e-8 else None
   for tri in ((0,1,2),(0,2,3)):m.tri(*(pts[q] for q in tri),2.,[uv[q] for q in tri] if uv else None)
 return m
def middle(far):
 # No closed backing beneath the light. The central cassette itself has a 139mm precut;
 # the spun rolled piece below returns to the 116mm useful section. Structural bore is again wider.
 q=[(CENT,.0015),(.0695,.0015),(.0695,.0140),(.0703,.0160),(.0715,.019),(CENT,.019)]
 return lathe_sections(Mesh(),q,angles(32 if far else 96,[CENT]),['flat','metric','metric','metric','flat','metric'])
def rim(far):
 # Closed folded profile: genuine annular face with known y=0 lamp seat (59.6–73.3mm radii).
 # Front edge glances into the exposed plaster, but the upper shell is only ~1.35 mm thick.
 S=[(.0580,.0016),(.05818,.00092),(.05854,.00040),(.0590,.00011),(.0596,0.),(.0733,0.),(.07435,.00020),(.0751,.00060),(.07565,.00115),(.07575,.0015),(.0695,.0015),(.06005,.0015),(.05970,.00172),(.05944,.00203),(.05935,.00242),(.05935,.01595),(.05958,.01642),(.0600,.01660),(.0635,.01660),(.0640,.01680),(.06422,.01725),(.06405,.01773),(.06370,.01800),(.05923,.01800),(.05850,.01760),(.05813,.01720),(.0580,.01680)]
 if far:S=[S[i] for i in (0,2,4,5,7,9,10,11,14,15,17,18,20,22,23,24,26)]
 return lathe_sections(Mesh(),S,angles(40 if far else 112),['sheet']*len(S),True)
if __name__=='__main__':
 part_io.OUT=Path(sys.argv[1]);part_io.OUT.mkdir(parents=True,exist_ok=True);j=[]
 for far in (False,True):
  for n,f in [('ServiceCeilingSubstrate',core),('CeilingPerimeterSeat',edge),('SteppedDoubleSoffitFields',fields),('PiercedCentralServiceCassette',middle),('SpunServiceSocketReturn',rim)]:j.append(f(far).save('SM_URB_'+n+('_LOD1' if far else '')+'_002.obj'))
 print(json.dumps(j,indent=2))
