"""Project-local closed-mesh construction and topology audit reused from Fenwick; no external packages besides NumPy. Millimetres in, metre-native OBJ out."""
import numpy as np
from collections import defaultdict
class Part:
 def __init__(self,name,role):self.name=name;self.role=role;self.v=[];self.f=[];self.weld={}
 def at(self,p,weld=True):
  key=tuple(round(float(x),7)for x in p)
  if weld and key in self.weld:return self.weld[key]
  n=len(self.v);self.v.append(key);self.weld[key]=n;return n
 def tri(self,a,b,c):
  if a!=b and a!=c and b!=c:self.f.append([a,b,c])
 def bridge(self,l,q,close=True):
  if len(l)==1:
   for i in range(len(q)):self.tri(l[0],q[i],q[(i+1)%len(q)])
  elif len(q)==1:
   for i in range(len(l)):self.tri(l[i],q[0],l[(i+1)%len(l)])
  else:
   assert len(l)==len(q)
   for i in range(len(l)if close else len(l)-1):
    j=(i+1)%len(l);self.tri(l[i],q[i],q[j]);self.tri(l[i],q[j],l[j])
 def inspect(self):
  v=np.array(self.v)/1000;f=np.array(self.f);used=np.unique(f); v=v[used]; f=np.searchsorted(used,f);vv=v[f]
  cp=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);length=np.linalg.norm(cp,axis=1)
  assert np.min(length)>1e-14,(self.name,np.min(length))
  t=(vv[:,0]*np.cross(vv[:,1],vv[:,2])).sum()/6
  if t<0:f=f[:,[0,2,1]];cp=-cp;t=-t
  edges=defaultdict(list)
  for a,b,c in f:
   for i,j in ((a,b),(b,c),(c,a)):edges[tuple(sorted((int(i),int(j))))].append(i>j)
  bad=[k for k,x in edges.items()if len(x)!=2 or x[0]==x[1]]
  assert not bad,(self.name,len(bad),bad[:6]);assert t>1e-10
  return v,f,cp/length[:,None],dict(name=self.name,material=self.role,triangles=len(f),vertices=len(v),edges=len(edges),euler=len(v)-len(edges)+len(f),volume_m3=t,aabb_m=[v.min(0).tolist(),v.max(0).tolist()])
