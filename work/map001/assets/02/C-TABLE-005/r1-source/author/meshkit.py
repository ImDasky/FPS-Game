"""Editable metric geometry helpers reused and adapted for the original Elsen compact writing desk. Millimetres in, metre-local OBJ and counted closed components out."""
from pathlib import Path
from collections import defaultdict
import math,json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1];ASSET=ROOT/'production/Map001/Props/C-TABLE-005';UP=np.array([0.,1.,0.])
class Component:
 def __init__(self,name,mat,axis=0):self.name=name;self.mat=mat;self.axis=axis;self.v=[];self.f=[]
 def vert(self,q):self.v.append(tuple(q));return len(self.v)-1
 def tri(self,a,b,c):self.f.append((a,b,c))
 def bridge(self,l,n,close=True):
  if len(l)==1:
   for j in range(len(n)):self.tri(l[0],n[j],n[(j+1)%len(n)])
  elif len(n)==1:
   for j in range(len(l)):self.tri(l[j],n[0],l[(j+1)%len(l)])
  else:
   assert len(l)==len(n)
   for j in range(len(l) if close else len(l)-1):
    k=(j+1)%len(l);self.tri(l[j],n[j],n[k]);self.tri(l[j],n[k],l[k])
 def rings(self,rings,cap=True):
  if cap:rings=[[self.vert(np.asarray([self.v[i]for i in rings[0]]).mean(0))]]+rings+[[self.vert(np.asarray([self.v[i]for i in rings[-1]]).mean(0))]]
  for a,b in zip(rings,rings[1:]):self.bridge(a,b)
 def mesh(self):
  v=np.asarray(self.v,float)/1000;f=np.asarray(self.f,int);t=v[f];cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n=np.linalg.norm(cross,axis=1);assert np.isfinite(v).all() and n.min()>1.e-13,(self.name,n.min())
  vol=(t[:,0]*np.cross(t[:,1],t[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];cross=-cross;vol=-vol
  edges=defaultdict(tuple)
  for a,b,c in f:
   for i,j in [(a,b),(b,c),(c,a)]:
    k=tuple(sorted((int(i),int(j))));edges[k]=edges[k]+(i<j,)
  assert vol>1.e-9 and all(len(q)==2 and q[0]!=q[1]for q in edges.values()),(self.name,vol)
  return v,f,cross/n[:,None],{'component':self.name,'role':self.mat,'triangles':len(f),'closed_edges':len(edges),'volume_m3':float(vol),'bounds_m':[v.min(0).tolist(),v.max(0).tolist()]}
def rr(hx,hz,r,n):
 out=[]
 for j,(cx,cz)in enumerate([(hx-r,hz-r),(-hx+r,hz-r),(-hx+r,-hz+r),(hx-r,-hz+r)]):
  start=j*math.pi/2
  for a in np.linspace(start,start+math.pi/2,n+1):out.append([cx+r*math.cos(a),cz+r*math.sin(a)])
 return np.array(out,float)
def skin_loop(c,centres,row_radius,k):
 C=np.asarray(centres);loops=[]
 for i,v in enumerate(C):
  dr=C[(i+1)%len(C)]-C[(i-1)%len(C)];dr/=np.linalg.norm(dr);a=np.cross(dr,UP)
  if np.linalg.norm(a)<.01:a=np.cross(dr,[0,0,1])
  a/=np.linalg.norm(a);b=np.cross(dr,a);rad=row_radius(i)if callable(row_radius)else row_radius
  loops.append([c.vert(v+rad*(a*math.cos(j*math.tau/k)+b*math.sin(j*math.tau/k)))for j in range(k)])
 for i,l in enumerate(loops):c.bridge(l,loops[(i+1)%len(loops)])
 return c
def beam(name,start,stop,width,height,bevel,n,roll=None,mat='wood',axis=0):
 c=Component(name,mat,axis);a=np.array(start,float);b=np.array(stop,float);di=b-a;di/=np.linalg.norm(di);side=np.cross(UP,di)
 if np.linalg.norm(side)<.01:side=np.array([1.,0,0])
 side/=np.linalg.norm(side);up=np.cross(di,side);base=rr(width/2,height/2,bevel,n);loops=[]
 for t,cut in [(0,.7),(.002,0),(.998,0),(1,.7)]:
  mid=(1-t)*a+t*b;sz=(1-2*cut/max(width,height));loops.append([c.vert(mid+sz*(side*x+up*y))for x,y in base])
 c.rings(loops);return c
def mass(name,role,xs,zs,f,axis=0):
 # f(u,v) returns (x,z,top_y,bottom_y); forms a true two-sided closed solid blanket/pillow/workpiece.
 c=Component(name,role,axis);top=[];bot=[]
 for u in xs:
  ra=[];rb=[]
  for v in zs:
   x,z,t,b=f(u,v);assert t>b+.15,(name,t,b)
   ra.append(c.vert((x,t,z)));rb.append(c.vert((x,b,z)))
  top.append(ra);bot.append(rb)
 for i in range(len(xs)-1):
  for j in range(len(zs)-1):
   for grid,flip in [(top,False),(bot,True)]:
    a,b,d,e=(grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]);faces=[(a,b,d),(a,d,e)] if (i+j)%2==0 else [(a,b,e),(b,d,e)]
    for v in faces:c.tri(*v[::-1] if flip else v)
 def rim(q):return q[0][:-1]+[q[i][-1]for i in range(len(xs)-1)]+list(reversed(q[-1][1:]))+[q[i][0]for i in range(len(xs)-1,0,-1)]
 c.bridge(rim(bot),rim(top));return c
def dump(tier,parts):
 Q=ASSET/'meshes';Q.mkdir(exist_ok=True,parents=True);out={};comps=[]
 for role in sorted(set(x.mat for x in parts)):
  vv=[];nns={};uvs={};fs=[];total=0
  for p in [x for x in parts if x.mat==role]:
   v,faces,ns,rec=p.mesh();comps.append(rec);off=len(vv);vv.extend(v.tolist());adj=defaultdict(list)
   for i,a in enumerate(faces):
    for j in a:adj[int(j)].append(i)
   lines=[]
   for i,tri in enumerate(faces):
    face=ns[i];dom=int(np.argmax(abs(face)));uvaxes={0:(2,1),1:(0,2),2:(0,1)}[dom];cc=[]
    for vi in tri:
     near=ns[adj[int(vi)]];n=near[(near@face)>.73].sum(0);n=n/np.linalg.norm(n);no=tuple(round(float(x),6) for x in n);j=nns.setdefault(no,len(nns)+1)
     pos=v[vi]
     if role=='edge':
      # The grain follows the long bent perimeter, rather than flipping ninety degrees on a corner.
      x,y,z=pos;hx=.560;hz=.320;rad=.020;cx=float(np.clip(x,-hx+rad,hx-rad));cz=float(np.clip(z,-hz+rad,hz-rad));dx,dz=x-cx,z-cz
      if abs(dx)<1.e-5 and dz>=0:ar=hx-rad-x
      elif abs(dx)<1.e-5 and dz<0:ar=2*(hx-rad)+math.pi*rad+2*(hz-rad)+(x+hx-rad)
      elif abs(dz)<1.e-5 and dx<0:ar=2*(hx-rad)+(math.pi/2)*rad+(hz-rad-z)
      elif abs(dz)<1.e-5 and dx>=0:ar=4*(hx-rad)+1.5*math.pi*rad+2*(hz-rad)+(z+hz-rad)
      else:
       phi=math.atan2(dz,dx)%(2*math.pi)
       if dx<0 and dz>0:ar=2*(hx-rad)+(phi-math.pi/2)*rad
       elif dx<0:ar=2*(hx-rad)+.5*math.pi*rad+2*(hz-rad)+(phi-math.pi)*rad
       elif dz<0:ar=4*(hx-rad)+math.pi*rad+2*(hz-rad)+(phi-1.5*math.pi)*rad
       else:ar=4*(hx-rad)+1.5*math.pi*rad+4*(hz-rad)+phi*rad
      u=(y-.710)*2.2 if abs(face[1])<.8 else (1.0-math.hypot(dx,dz))*.8;w=ar*1.05
     elif role=='wood':
      # Donor face texture runs down its V axis. Tagged end grain for truly cross-cut cap faces.
      if abs(face[p.axis])>.94:u=64+pos[(p.axis+1)%3]*1.18;w=100+pos[(p.axis+2)%3]*1.18
      else:u=(pos[1 if p.axis!=1 and dom!=1 else 2 if p.axis!=2 and dom!=2 else 0])*1.75;w=pos[p.axis]*1.05
     elif role=='top':u=pos[uvaxes[0]]/.42;w=pos[uvaxes[1]]/.42
     elif role in ('paint','polymer','zinc'):u=pos[uvaxes[0]]/.12;w=pos[uvaxes[1]]/.12
     else:u=pos[uvaxes[0]]*14;w=pos[uvaxes[1]]*14
     uv=(round(float(u),6),round(float(w),6));k=uvs.setdefault(uv,len(uvs)+1);cc.append(f'{off+int(vi)+1}/{k}/{j}')
    lines.append('f '+' '.join(cc))
   total+=len(faces);fs+=['# component '+p.name]+lines
  b=['# Original Elsen compact office writing desk, Y-up meters. Role '+role]+['v %.7f %.7f %.7f'%tuple(q)for q in vv]+['vt %.6f %.6f'%q for q in uvs]+['vn %.6f %.6f %.6f'%q for q in nns]+fs
  path=Q/f'SM_Elsen_{role}_{tier}.obj';path.write_text('\n'.join(b)+'\n');out[role]={'triangles':total,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 return {'tier':tier,'components':comps,'exports':out,'triangles':sum(k['triangles'] for k in out.values())}
