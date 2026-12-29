"""General original game-mesh and signed-volume helper from the Quenby source. No commercial game assets. Editable SI metric Y-up surfaces."""
import numpy as np,math
from collections import defaultdict
class Part:
 def __init__(self,n,role):self.name=n;self.role=role;self.v=[];self.f=[]
 def vtx(self,p):self.v.append(tuple(p));return len(self.v)-1
 def ring(self,p):return [self.vtx(q) for q in p]
 def tri(self,i,j,k):
  if len({i,j,k})==3:self.f.append([i,j,k])
 def between(self,a,b):
  if len(a)==1:
   for i in range(len(b)):self.tri(a[0],b[(i+1)%len(b)],b[i])
  elif len(b)==1:
   for i in range(len(a)):self.tri(a[i],a[(i+1)%len(a)],b[0])
  else:
   assert len(a)==len(b)
   for i in range(len(a)):
    j=(i+1)%len(a);self.tri(a[i],a[j],b[j]);self.tri(a[i],b[j],b[i])
 def seal(self,rings,loop=False):
  for a,b in zip(rings,rings[1:]):self.between(a,b)
  if loop:self.between(rings[-1],rings[0])
  return self
 def compute(self):
  v=np.asarray(self.v,dtype=float);f=np.array(self.f);vv=v[f];cp=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);length=np.linalg.norm(cp,axis=1)
  assert np.min(length)>1.e-12,(self.name,'degenerate',np.min(length))
  vol=(vv[:,0]*np.cross(vv[:,1],vv[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];cp=-cp;vol=-vol
  assert vol>1e-10,(self.name,'volume',vol)
  edge=defaultdict(list)
  for a,b,c in f:
   for i,j in ((a,b),(b,c),(c,a)):edge[tuple(sorted((int(i),int(j))))].append(i>j)
  assert all(len(x)==2 and x[0]!=x[1] for x in edge.values()),self.name
  normals=cp/length[:,None];vn=np.zeros_like(v)
  # Angle rather than area weighted to avoid triangle-fan skew on a formed panel.
  for corner in (0,1,2):
   va,vb,vc=v[f[:,corner]],v[f[:,(corner+1)%3]],v[f[:,(corner+2)%3]]
   u=vb-va;w=vc-va;ang=np.arccos(np.clip(np.sum(u*w,axis=1)/(np.linalg.norm(u,axis=1)*np.linalg.norm(w,axis=1)),-1,1));np.add.at(vn,f[:,corner],normals*ang[:,None])
  ln=np.linalg.norm(vn,axis=1);assert min(ln)>1e-6;vn/=ln[:,None]
  return v,f,normals,vn,dict(name=self.name,role=self.role,vertices=len(v),triangles=len(f),closed_edges=len(edge),euler=len(v)-len(edge)+len(f),volume_m3=vol,minimum=v.min(axis=0).round(6).tolist(),maximum=v.max(axis=0).round(6).tolist())
def contour(w,d,r,ns,na):
 """Rounded rectangle with fixed indexed corresponding straights/fillets at all scales; x,z plane, front +z."""
 z=[]
 for i,(cx,cz,begin) in enumerate(((w-r,d-r,0),(-w+r,d-r,90),(-w+r,-d+r,180),(w-r,-d+r,270))):
  for k in range(na):
   th=math.radians(begin+90*k/na);z.append((cx+r*math.cos(th),cz+r*math.sin(th)))
  th=math.radians(begin+90);a=np.array((cx+r*math.cos(th),cz+r*math.sin(th)))
  other=(((-w+r,d),( -w,-d+r),(w-r,-d),(w,d-r)))[i];b=np.array(other)
  for k in range(ns):z.append(tuple(a+(b-a)*k/ns))
 return z
def translate_box_levels(name,role,c,levels,ns,na):
 p=Part(name,role);x0,y0,z0=c;rr=[]
 for y,w,d,r in levels:rr.append(p.ring([(x0+x,y0+y,z0+z) for x,z in contour(w,d,r,ns,na)]) if w>0 else [p.vtx((x0,y0+y,z0))])
 return p.seal(rr)
def axial(name,role,center,axis,profile,n,close=False,flatten=False):
 p=Part(name,role);c=np.array(center);u=np.array(axis,dtype=float);u/=np.linalg.norm(u)
 v=np.array((0.,1,0)) if abs(u[1])<.8 else np.array((0.,0,1));v-=u*np.dot(v,u);v/=np.linalg.norm(v);w=np.cross(u,v);rr=[]
 for t,r in profile:
  if r==0:rr.append([p.vtx(c+t*u)]);continue
  q=[]
  for j in range(n):
   th=2*math.pi*j/n;pt=c+t*u+r*(math.cos(th)*v+math.sin(th)*w)
   if flatten:pt[1]=max(0.,pt[1])
   q.append(pt)
  rr.append(p.ring(q))
 return p.seal(rr,close)
def elltube(name,role,points,rx,ry,sides=12):
 p=Part(name,role);pts=np.array(points);rr=[]
 for i,pt in enumerate(pts):
  u=pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)];u/=np.linalg.norm(u);v=np.array((1.,0,0))
  if abs(np.dot(u,v))>.85:v=np.array((0.,1,0))
  v-=u*np.dot(v,u);v/=np.linalg.norm(v);w=np.cross(u,v)
  rr.append(p.ring([pt+rx*math.cos(2*math.pi*j/sides)*v+ry*math.sin(2*math.pi*j/sides)*w for j in range(sides)]))
 return p.seal([[p.vtx(pts[0])]]+rr+[[p.vtx(pts[-1])]])
