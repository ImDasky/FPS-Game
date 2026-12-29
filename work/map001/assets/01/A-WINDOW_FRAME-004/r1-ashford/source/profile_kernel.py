"""Original shared native profile authoring kernel reused from verified Holbeck, source SHA cc746a77b84f7eca0e5f2c136cf1f8a72f87a845689ac62f516cae61b51cbc26. Isolated scoped module adaptation."""
from pathlib import Path
import numpy as np,math,sys,json,hashlib
O=None
def configure(p):
 global O
 O=Path(p);O.mkdir(parents=True,exist_ok=True)
class Mesh:
 def __init__(self,name):self.name=name;self.v=[];self.f=[];self.uv=[];self.comp=[]
 def add(self,v,f,uv,label):
  v=np.array(v);f=np.array(f,int);uv=np.array(uv);p=v[f];vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];uv=uv[:,[0,2,1]];vol=-vol
  assert vol>1e-11
  ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);assert ar.min()>1e-13
  edg=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);_,n=np.unique(np.sort(edg,axis=1),axis=0,return_counts=True)
  assert np.all(n==2)and np.array_equal(np.sort(edg[:,0].astype('int64')*len(v)+edg[:,1]),np.sort(edg[:,1].astype('int64')*len(v)+edg[:,0]))
  uv_area=np.abs(np.cross(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]));assert uv_area.min()>1e-13
  off=len(self.v);self.v.extend(v.tolist());self.f.extend((f+off).tolist());self.uv.extend(uv.tolist());self.comp.append(dict(name=label,volume_m3=vol,vertices=len(v),triangles=len(f),bounds_m=[v.min(0).tolist(),v.max(0).tolist()]))
 def write(self):
  v=np.array(self.v);p=O/('SM_URB_Ashford'+self.name+'_004.obj');uv=np.array(self.uv).reshape(-1,2)
  with p.open('w')as w:
   w.write('# Original fixed high architectural clerestory, real profile geometry.\n')
   for a in v:w.write('v %.8f %.8f %.8f\n'%tuple(a))
   for a in uv:w.write('vt %.8f %.8f\n'%tuple(a))
   w.write('s off\n')
   for j,a in enumerate(self.f):w.write('f '+' '.join(f'{x+1}/{3*j+i+1}'for i,x in enumerate(a))+'\n')
  return dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),triangles=len(self.f),vertices=len(v),parts=self.comp)
def ring(hx,hy,ch):
 ch=min(ch,hx*.1,hy*.1)
 return np.array([(hx-ch,hy),(-hx+ch,hy),(-hx,hy-ch),(-hx,-hy+ch),(-hx+ch,-hy),(hx-ch,-hy),(hx,-hy+ch),(hx,hy-ch)])
def sweep(mesh,label,cx,cy,hx,hy,profile,ch=.003):
 # A closed radial/depth section is physically swept around the actual 45-degree mitred corner geometry.
 v=[];f=[];uv=[];rr=[]
 for d,z in profile:
  g=ring(hx-d,hy-d,ch);rr.append(g);v.extend([(x+cx,y+cy,z)for x,y in g])
 n=8;P=len(profile);arc=np.r_[0,np.cumsum(np.linalg.norm(np.roll(rr[0],-1,axis=0)-rr[0],axis=1))]/.85
 seg=np.linalg.norm(np.roll(np.array(profile),-1,axis=0)-profile,axis=1);vs=np.r_[0,np.cumsum(seg)]/.85
 for j in range(P):
  k=(j+1)%P
  for i in range(n):
   l=(i+1)%n;a=j*n+i;b=j*n+l;c=k*n+l;d=k*n+i
   f.extend([(a,b,c),(a,c,d)]);uv.extend([[(arc[i],vs[j]),(arc[i+1],vs[j]),(arc[i+1],vs[j+1])],[(arc[i],vs[j]),(arc[i+1],vs[j+1]),(arc[i],vs[j+1])]])
 mesh.add(v,f,uv,label)
def prism(mesh,label,axis,lo,hi,rr):
 # Authored cross section (including concave rebates), not proxy boxes.
 p=np.array(rr,float);area=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))
 if area<0:p=p[::-1]
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 order=list(range(len(p)));cap=[]
 while len(order)>3:
  for i,b in enumerate(order):
   a,c=order[i-1],order[(i+1)%len(order)]
   if cross(p[a],p[b],p[c])<=1e-12:continue
   if any(min(cross(p[a],p[b],p[k]),cross(p[b],p[c],p[k]),cross(p[c],p[a],p[k]))>=-1e-12 for k in order if k not in [a,b,c]):continue
   cap.append((a,b,c));order.pop(i);break
  else:raise RuntimeError(label)
 cap.append(tuple(order));n=len(p);v=[];side=[(1,2),(2,0),(0,1)][axis]
 for q in [lo,hi]:
  for a,b in p:
   x=[0.,0.,0.];x[axis]=q;x[side[0]]=a;x[side[1]]=b;v.append(x)
 f=[];uv=[]
 for a,b,c in cap:f.extend([(c,b,a),(n+a,n+b,n+c)]);uv.extend([p[[c,b,a]]/.85,p[[a,b,c]]/.85])
 ds=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1))]/.85;h=(hi-lo)/.85
 for i in range(n):
  j=(i+1)%n;f.extend([(i,j,n+j),(i,n+j,n+i)]);uv.extend([[(ds[i],0),(ds[i+1],0),(ds[i+1],h)],[(ds[i],0),(ds[i+1],h),(ds[i],h)]])
 mesh.add(v,f,uv,label)
def slab(mesh,label,l,r,b,t,za,zb,bevel=.001):
 # Sealed replacement cassette: separate actual thickness and chamfered edge.
 q=[(l+bevel,b),(r-bevel,b),(r,b+bevel),(r,t-bevel),(r-bevel,t),(l+bevel,t),(l,t-bevel),(l,b+bevel)]
 prism(mesh,label,2,za,zb,q)
