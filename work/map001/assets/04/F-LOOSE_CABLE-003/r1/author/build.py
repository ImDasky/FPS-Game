"""Ormsgate, original fictional inert discarded corrugated sleeve: editable metric surface generator.
No internal conductor, device fitting, electrical connections, chemistry or real-world equipment specification.
Geometry is a sealed material shell with both bore openings; physical ribs and low crimp, not bump-only.
"""
from pathlib import Path
import math,json,hashlib,collections
import numpy as np
P=Path(__file__).resolve().parents[1];out=P/'production/meshes';out.mkdir(exist_ok=True)
N_RIB=20
# Curved partly flattened ring of discarded skin. Ellipse with one shoulder bent inward.
def center(t):
 a=math.radians(-109+258*t);bend=1-.17*math.exp(-((t-.68)/.105)**2)
 return np.array([.102*bend*math.cos(a)+.006*math.sin(6.1*t),.073*bend*math.sin(a)+.0045*math.sin(4.5*t)])
def base(t):
 ct=center(t);tg=center(t+.00001)-center(t-.00001);tg/=np.linalg.norm(tg);n=np.array([tg[1],-tg[0]])
 return ct,tg,n
# Physical high round crests with short shoulders and broader deep valleys. Controlled localized crimp, not arbitrary noise.
def point(t,th,inner):
 ct,tg,n=base(t);rib=(.5+.5*math.cos(2*math.pi*N_RIB*t+.09*math.sin(15*t)))**1.35
 endblend=min(1.,t*75,(1-t)*75);rib*=.5+.5*endblend
 squash=math.exp(-((t-.65)/.11)**2);ov=.00115*math.cos(2*th+7*t)*math.sin(math.pi*t)**2
 rad=.0107+(.00235*rib)*(1-.27*squash)+.0024*squash+ov*.32
 height=.0097+.00195*rib-.0040*squash+ov*.24
 # Small uneven exposed cut lip; zero at the ground contact direction. Endward distortion falls off quickly.
 tear=(.00065*math.sin(3*th-1.2)+.00028*math.sin(7*th+.45))*((1-math.sin(th)**2)**.5)*((1-t)**42-t**42)
 xz=ct+n*((rad-(.00095 if inner else 0))*math.cos(th))+tg*tear
 # Every exterior crest has an exactly ground-supported contact at bottom angle; inner surface remains above floor.
 lift=.004*math.exp(-(t/.055)**2)+.0012*math.exp(-((t-1)/.055)**2)
 y=lift+height+(height-(.00095 if inner else 0))*math.sin(th)
 return np.array([xz[0],y,xz[1]])
def mesh(n,m):
 vertices=[];faces=[];uv=[];meta={};
 def i(side,j,k):return side*(n+1)*m+j*m+(k%m)
 for side in range(2):
  for j in range(n+1):
   t=j/n
   for k in range(m):vertices.append(point(t,2*math.pi*k/m,side==1))
 # Exterior and bore are oriented consistently by actual analytical target normals.
 def add(a,b,c,d,tex,target):
  for q,vt in [((a,b,c),tex[:3]),((a,c,d),(tex[0],tex[2],tex[3]))]:
   x,y,z=[vertices[k] for k in q];nn=np.cross(y-x,z-x)
   if float(np.dot(nn,target))<0:q=(q[0],q[2],q[1]);vt=(vt[0],vt[2],vt[1])
   faces.append(q);uv.append(vt)
 for side in range(2):
  for j in range(n):
   for k in range(m):
    th=math.tau*(k+.5)/m;_,_,nt=base((j+.5)/n);d=np.array([nt[0]*math.cos(th),math.sin(th),nt[1]*math.cos(th)])*(1 if side==0 else -1)
    add(i(side,j,k),i(side,j+1,k),i(side,j+1,k+1),i(side,j,k+1),((j/n,k/m),((j+1)/n,k/m),((j+1)/n,(k+1)/m),(j/n,(k+1)/m)),d)
 for j,bound in [(0,-1),(n,1)]:
  _,tg,_=base(j/n);d=np.array([tg[0],0,tg[1]])*bound
  for k in range(m):add(i(0,j,k),i(1,j,k),i(1,j,k+1),i(0,j,k+1),((j/n,k/m),(j/n+.004,k/m),(j/n+.004,(k+1)/m),(j/n,(k+1)/m)),d)
 vv=np.array(vertices);ff=np.array(faces);nn=np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]);mag=np.linalg.norm(nn,axis=1);assert np.min(mag)>1e-10
 # Every material edge exactly paired with reversed orientation. True closed annular material volume, not a fake tube with caps across the visual bore.
 edges=collections.Counter();orientation=collections.Counter()
 for f in faces:
  for a,b in zip(f,(f[1],f[2],f[0])):
   e=(min(a,b),max(a,b));edges[e]+=1;orientation[e]+=1 if a<b else -1
 assert all(q==2 for q in edges.values()) and not any(orientation.values())
 normal=np.zeros_like(vv)
 for k in range(3):np.add.at(normal,ff[:,k],nn)
 normal/=np.linalg.norm(normal,axis=1)[:,None]
 vol=float(np.einsum('ij,ij->i',vv[ff[:,0]],np.cross(vv[ff[:,1]],vv[ff[:,2]])).sum()/6.0);assert vol>0
 y=vv[:,1];assert y.min()>-1e-10
 # Preserve exact near/far full surface relief; measure true radius at geometric ridge vs adjacent valleys relative to actual local spine.
 relief=[]
 for j in range(1,n-1):
  t=j/n;ct,_,nvec=base(t);q=vv[i(0,j,0)];relief.append(float(np.dot(q[[0,2]]-ct,nvec)))
 shell=[float(np.linalg.norm(vv[i(0,j,k)]-vv[i(1,j,k)]))for j in (0,n//4,n//2,3*n//4,n)for k in range(m)]
 return vv,ff,uv,normal,{'vertices':len(vv),'triangles':len(ff),'closed_oriented_edges':len(edges),'material_volume_m3_visual_only':vol,'bounds_m':[vv.min(0).tolist(),vv.max(0).tolist()],'touch_vertices_tolerance_0_075_mm':int(np.sum(y<.000075)),'min_y_m':float(y.min()),'nondegenerate_min_triangle_area_m2':float(mag.min()/2),'sampled_bore_skin_visual_spacing_mm':[1000*min(shell),1000*max(shell)],'actual_profile_relief_range_mm':[1000*min(relief),1000*max(relief)],'axial_sections':n+1,'sides':m}
def export(name,n,m):
 v,f,uv,norm,stats=mesh(n,m);q=out/(name+'.obj');lines=['# Ormsgate original inert discarded polymer sleeve; actual physical mesh, Godot Y up.','o '+name]
 lines += ['v %.8f %.8f %.8f'%tuple(x)for x in v];lines+=['vn %.7f %.7f %.7f'%tuple(x)for x in norm]
 uvmap={};trip=[]
 for t in uv:
  ids=[]
  for u in t:
   if u not in uvmap:uvmap[u]=len(uvmap)+1
   ids.append(uvmap[u])
  trip.append(ids)
 lines += ['vt %.7f %.7f'%k for k in uvmap];lines+=['s 1'];
 for vs,ts in zip(f,trip):lines.append('f '+' '.join(f'{x+1}/{t}/{x+1}'for x,t in zip(vs,ts)))
 q.write_text('\n'.join(lines)+'\n');stats['mesh_sha256']=hashlib.sha256(q.read_bytes()).hexdigest();stats['mesh_bytes']=q.stat().st_size;return stats
r={tier:export('SM_URB_Ormsgate_'+tier,n,m) for tier,n,m in [('Near',N_RIB*8,20),('Far',N_RIB*4,12)]};(P/'proof/source-geometry.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
