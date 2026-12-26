#!/usr/bin/env python3
"""A-INT-004: original metric formed-plaster exhibition recess, repeatable author mesh.
Outputs Godot-axis metres (X along run, +Y up, +Z public wall). No Blender or third-party packages.
Both skinned surfaces and each modular edge have real geometry; do not substitute a plane.
"""
from math import sin,cos,pi,sqrt,atan2,hypot
from pathlib import Path
import sys,json
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'native';OUT.mkdir(parents=True,exist_ok=True)
W,H,D=2.,3.,.15
CX,CY=1.,1.41
HALF,SPRING,RISE,BOT,BOT_R=.513,1.767,.431,.766,.068
BACK=.044
SKIN=.012
def length(p): return sqrt(sum(t*t for t in p))
def unit(p): 
 l=length(p);return tuple(v/l for v in p)
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def plus(a,b,c=1.):return tuple(x+c*y for x,y in zip(a,b))
def blend(a,b,t):return tuple(x+t*(y-x) for x,y in zip(a,b))
class OBJ:
 def __init__(self):
  self.pt={};self.norm={};self.uv={};self.polys=[]
 def ix(self,d,k):
  k=tuple(round(v,7) for v in k);return d.setdefault(k,len(d)+1)
 def tri(self,p,uv,n,sgn=1):
  if sgn<0:p=[p[0],p[2],p[1]]; uv=[uv[0],uv[2],uv[1]];n=[n[0],n[2],n[1]]
  ar=length(cross(sub(p[1],p[0]),sub(p[2],p[0]))); assert ar>1e-10,(ar,p)
  self.polys.append([(self.ix(self.pt,pp),self.ix(self.uv,uu),self.ix(self.norm,nn)) for pp,uu,nn in zip(p,uv,n)])
 def emit(self,path):
  def row(seq):return ' '.join((format(k,'.7f').rstrip('0').rstrip('.') if k else '0') for k in seq)
  with path.open('w') as f:
   f.write('# A-INT-004 original +Y up +Z outward, genuine 12mm formed plaster and 13mm rear leaf\no Niche_Components\n')
   for typ,d in [('v',self.pt),('vt',self.uv),('vn',self.norm)]:
    for k in d:f.write(typ+' '+row(k)+'\n')
   for tri in self.polys:f.write('f '+' '.join('/'.join(map(str,k)) for k in tri)+'\n')
def profile(far):
 out=[]
 def add(x,y,nx,ny):out.append(((x,y),unit((nx,ny))))
 L,R=CX-HALF,CX+HALF;r=BOT_R;y=BOT
 def arc(cx,cy,rx,ry,a,b,count):
  for j in range(count):
   q=a+(b-a)*j/count;add(cx+rx*cos(q),cy+ry*sin(q),cos(q)/rx,sin(q)/ry)
 def line(a,b,n,count):
  for j in range(count):add(*blend(a,b,j/count),*n)
 line((L+r,y),(R-r,y),(0,-1),3 if far else 11)
 arc(R-r,y+r,r,r,-pi/2,0,3 if far else 8)
 line((R,y+r),(R,SPRING),(1,0),4 if far else 11)
 arc(CX,SPRING,HALF,RISE,0,pi,14 if far else 48)
 line((L,SPRING),(L,y+r),(-1,0),4 if far else 11)
 arc(L+r,y+r,r,r,pi,1.5*pi,3 if far else 8)
 # Insert a corresponding outline point for each exact outer wall corner. This prevents a
 # one-triangle diagonal chamfer at the four remote modular ends.
 C=(CX,CY);cache=[]
 def cross2(a,b):return a[0]*b[1]-a[1]*b[0]
 for i,(p,n) in enumerate(out):
  q,m=out[(i+1)%len(out)];edge=sub(q,p);buff=[]
  for corner in [(0,0),(2,0),(2,3),(0,3)]:
   ray=sub(corner,C);den=cross2(edge,ray)
   if abs(den)<1e-10:continue
   t=cross2(sub(C,p),ray)/den
   if 1e-6<t<1-1e-6:
    loc=blend(p,q,t)
    if dot(sub(loc,C),ray)>0:buff.append((t,loc,unit(blend(n,m,t))))
  cache.append((p,n));cache.extend((q,m) for _,q,m in sorted(buff))
 return cache
def outline(p):
 v=sub(p,(CX,CY));a=((2.-CX) if v[0]>=0 else -CX)/v[0] if v[0] else 1e6
 b=((3.-CY) if v[1]>=0 else -CY)/v[1] if v[1] else 1e6
 return plus((CX,CY),v,min(a,b))
def uvface(x,y):return (x*.5+.287,y*.5-.173)  # OBJ v up; Godot importer flips V.
def make(far):
 obj=OBJ();data=profile(far);N=len(data);r2=.017;spread=.009;nr=3 if far else 9;ns=2 if far else 5
 # Front -> rolled 21mm shoulder -> gently splayed reveal -> coved 17mm return -> flat seat.
 steps=[('outer',0.)]+[('front',pi/2*j/nr) for j in range(nr+1)]+[('splay',k/ns) for k in range(1,ns+1)]+[('back',pi/2*j/nr) for j in range(1,nr+1)]
 rows=[];ns0=[];uvs=[];P=(CX,CY)
 for mode,t in steps:
  pts=[];norm=[];uv=[]
  for p,n in data:
   x,y=p
   # One broad hand-drawn shoulder on the upper left, not a noise field. Affects only
   # the formed lip radius; the mating perimeter and seating datum remain exact.
   bump=(sin(pi*(x-.49)/.72)**2*sin(pi*(y-1.81)/.44)**2 if .49<x<1.21 and 1.81<y<2.25 else 0.)
   r=.020+.0032*bump
   if mode=='outer':
    x,y=outline(p);z=D;no=(0,0,1);tuv=uvface(x,y)
   else:
    if mode=='front':
     d=r*(1-sin(t)); z=D-r*(1-cos(t)); nnxy=-sin(t);nnz=cos(t);length_dev=r*t
    elif mode=='splay':
     d=-spread*t*t*(3-2*t);z=D-r-t*(D-r-BACK-r2);dd=-spread*6*t*(1-t);dz=-(D-r-BACK-r2); nnxy,nnz=unit((dz,-dd));length_dev=r*pi/2+(D-r-BACK-r2)*t
    else:
     d=-spread-r2*(1-cos(t)); z=BACK+r2*(1-sin(t));nnxy=-cos(t);nnz=sin(t);length_dev=r*pi/2+(D-r-BACK-r2)+r2*t
    x,y=plus(p,n,d);no=(n[0]*nnxy,n[1]*nnxy,nnz)
    # Continuous metric development across the front roll: no projection of a deep
    # reveal onto an almost-zero UV width. The back is its own troweled field below.
    dev=r-length_dev; faux=plus(p,n,dev);tuv=uvface(*faux)
   pts.append((x,y,z));norm.append(no);uv.append(tuv)
  rows.append(pts);ns0.append(norm);uvs.append(uv)
 # For the perturbed crown the surface derivative along the perimeter matters. Derive
 # normals from the supplied analytic section normal projected perpendicular to the real contour.
 for k in range(1,len(rows)-1):
  for j in range(N):
   g=unit(sub(rows[k][(j+1)%N],rows[k][j-1]));n=ns0[k][j];ns0[k][j]=unit(plus(n,g,-dot(n,g)))
 # Offset along *surface normals*: translating the whole cup in Z would collapse both
 # skins onto each other at the jamb. Positive thickness (12 mm) is kept at the return.
 hidden=[[plus(p,n,-SKIN) for p,n in zip(row,nn)] for row,nn in zip(rows,ns0)]
 def surf(rr,nsign):
  for k in range(len(rows)-1):
   for j in range(N):
    jj=(j+1)%N
    ii=[(k,j),(k,jj),(k+1,jj),(k+1,j)]
    for a,b,c in ((0,1,2),(0,2,3)):
     rot=[ii[a],ii[b],ii[c]]
     obj.tri([rr[i][l] for i,l in rot],[uvs[i][l] for i,l in rot],[tuple(nsign*v for v in ns0[i][l]) for i,l in rot],nsign)
  cen=(CX,CY,BACK-(SKIN if nsign<0 else 0));no=(0,0,nsign)
  for j in range(N):
   q0,q1=rr[-1][j],rr[-1][(j+1)%N]
   # Individually floated back has its own continuous chart. Seam sits at inner tangent.
   obj.tri([q0,q1,cen],[uvface(*q0[:2]),uvface(*q1[:2]),uvface(*cen[:2])],[no]*3,nsign)
 surf(rows,1);surf(hidden,-1)
 for j in range(N):
  jj=(j+1)%N;A,B=rows[0][j],rows[0][jj];C,E=hidden[0][jj],hidden[0][j];w=unit(cross(sub(E,A),sub(B,A)))
  xy=lambda p:(p[0]+p[1],p[2])
  for ps in ((A,E,C),(A,C,B)):obj.tri(ps,[xy(p) for p in ps],[w]*3)
 # Continuous 13mm rear plasterboard sheet. Its finished face exactly meets the
 # established rear datum and has no aperture; air remains between it and the formed seat.
 b0,b1=0.,.013
 V=[(x,y,z) for z in [b0,b1] for x,y in [(0,0),(2,0),(2,3),(0,3)]]
 for ix in [[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]:
  pp=[V[i] for i in ix];no=unit(cross(sub(pp[1],pp[0]),sub(pp[2],pp[0])));uv=[(p[0]*.5,p[1]*.5) if abs(no[2])>.9 else ((p[0]+p[1])*.5,p[2]*.5) for p in pp]
  for tri in [(0,1,2),(0,2,3)]:obj.tri([pp[i] for i in tri],[uv[i] for i in tri],[no]*3)
 path=OUT/('SM_URB_ArchedExhibitionNiche_004'+('_LOD1' if far else '')+'.obj');obj.emit(path)
 return dict(file=path.name,triangles=len(obj.polys),positions=len(obj.pt),corner_normals=len(obj.norm),uv1=len(obj.uv),outline_samples=N,front_profiles=len(rows),metres=[2,3,.15],finished_return_depth_mm=(D-BACK)*1000,formed_shell_mm=SKIN*1000,continuous_rear_leaf_mm=b1*1000)
if __name__=='__main__':print(json.dumps([make(False),make(True)],indent=2))
