"""Original Karswell inert discarded architectural grille fragment. Real perforation, pressed visual edge relief, deformed painter's panel, closed thin material body. No working ventilation, functional equipment specifications, installation, wiring or destructive mechanics."""
from pathlib import Path
import numpy as np,math,json,hashlib,collections
P=Path(__file__).resolve().parents[1];W=.22;H=.15;rows=5;dx=W/2;dz=H/2;pitch=H/rows;r=.0064;basic=.069
# Distorted sheet edge in the corner. Planar mapping remains monotone, holes remain physically open.
def corner(x,z):return x-.015*max(0,(x-.065)/.045)*max(0,(z-.043)/.032),z-.006*max(0,(x-.082)/.028)*max(0,(z-.048)/.027)
def bend(x,z):
 # Low originally planar cheek, one substantial crease, plus a slight localized bow. Ground contact preserved near the low edge.
 k=max(0,(x-.016)/.094);f=max(0,(z+.068)/.143);fold=.037*k**1.22*(.42+.58*f);bow=.0048*max(0,(x+.078)/.188)*math.exp(-((x-.006)/.034)**2)*math.exp(-((z-.006)/.04)**2);bow*=min(1.,max(0,(x+.078)/.015));return fold+bow

def shape_for(j):return basic-[0,.003,.008,0,.014][j],r-[0,.0004,0,.0006,.0009][j],(j-2)*pitch

def hole(x,z,j):
 a,b,c=shape_for(j);u=x;v=z-c;d=np.hypot(u,v);qx,qz=u/d,v/d
 tst=b/max(1e-10,abs(qz))
 if abs(qx)*tst<=a:t=tst
 else:t=a*abs(qx)+math.sqrt(max(0,b*b-a*a*qz*qz))
 return qx*t,c+qz*t

def uv(layer,x,z):return (.025+.27*(x+dx)/W if layer==0 else .365+.27*(x+dx)/W if layer==1 else .705+.27*(x+dx)/W,(z+dz)/H)
def make(tier,nx,nz,rings):
 v=[];plan=[];faces=[];uvs=[];roles=[];registry={};map_bottom={};top_boundary={};
 def reg(side,x,z,t):
  key=side,round(x,10),round(z,10)
  if key in registry:return registry[key]
  xx,zz=corner(x,z);b=0.0 if x<-.078 else bend(x,z)
  # Real pressed lip immediately outside each cut aperture, not fake shadow. A small formed outdoor panel flange at two exterior edges.
  lift=.0017*math.exp(-((t-.07)/.060)**2)if t<.33 else 0.;border=.0014*max(0,(abs(z)-.070)/.005)**2*max(0,(x+.08)/.19) if t>.98 else 0.
  y=b+border+.0013*(side==0)+lift*(1. if side==0 else .75)
  i=len(v);v.append(np.array([xx,y,zz]));plan.append((x,z));registry[key]=i;return i
 def add(ids,uv,role,target=None):
  x,y,z=[v[k]for k in ids];n=np.cross(y-x,z-x)
  if target is not None and np.dot(n,target)<0:ids=(ids[0],ids[2],ids[1]);uv=(uv[0],uv[2],uv[1])
  if role==0:
   for a,b in zip(ids,(ids[1],ids[2],ids[0])):
    k=min(a,b),max(a,b)
    if k in top_boundary:top_boundary[k]=None
    else:top_boundary[k]=(a,b)
  faces.append(ids);uvs.append(uv);roles.append(role)
 def quad(ids,layer,target):
  q=tuple(uv(layer,*plan[k])for k in ids);add(ids[:3],q[:3],layer,target);add((ids[0],ids[2],ids[3]),(q[0],q[2],q[3]),layer,target)
 for j in range(rows):
  z0=-dz+j*pitch;z1=z0+pitch
  outer=[(-dx+W*k/nx,z0)for k in range(nx)]+[(dx,z0+pitch*k/nz)for k in range(nz)]+[(dx-W*k/nx,z1)for k in range(nx)]+[(-dx,z1-pitch*k/nz)for k in range(nz)];inr=[hole(x,z,j)for x,z in outer];N=len(outer);layers=[]
  for side in (0,1):
   ls=[]
   for t in rings:
    rr=[]
    for k,(x,z) in enumerate(outer):
     ix,iz=inr[k];rr.append(reg(side,ix+(x-ix)*t,iz+(z-iz)*t,t))
    ls.append(rr)
   for k in range(len(rings)-1):
    for i in range(N):
     ii=(i+1)%N;quad((ls[k][i],ls[k][ii],ls[k+1][ii],ls[k+1][i]),side,np.array([0,1 if side==0 else -1,0]))
   layers.append(ls)
  for top,bot in zip(layers[0],layers[1]):
   for x,y in zip(top,bot):map_bottom[x]=y
 exposed=[e for e in top_boundary.values()if e is not None]
 for a,b in exposed:
  aa,bb=map_bottom[a],map_bottom[b];q=(b,a,aa,bb);uvq=tuple(uv(2,*plan[k])for k in q);add(q[:3],uvq[:3],2);add((q[0],q[2],q[3]),(uvq[0],uvq[2],uvq[3]),2)
 vv=np.array(v);ff=np.array(faces);NN=np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]);A=np.linalg.norm(NN,axis=1)/2;assert A.min()>1e-11
 edges=collections.Counter();orientation=collections.Counter()
 for f in faces:
  for a,b in zip(f,(f[1],f[2],f[0])):
   e=min(a,b),max(a,b);edges[e]+=1;orientation[e]+=1 if a<b else -1
 assert all(x==2 for x in edges.values())and not any(orientation.values());vol=float(np.einsum('ij,ij->i',vv[ff[:,0]],np.cross(vv[ff[:,1]],vv[ff[:,2]])).sum()/6);assert vol>0
 VN={};normals={}
 for i,q in enumerate(faces):
  for x in q:
   key=(roles[i],x);VN.setdefault(key,np.zeros(3));VN[key]+=NN[i]
 ns=[]
 for key,val in VN.items():ns.append(val/np.linalg.norm(val));normals[key]=len(ns)
 UV={};ts=[]
 for row in uvs:
  rr=[]
  for q in row:
   if q not in UV:UV[q]=len(UV)+1
   rr.append(UV[q])
  ts.append(rr)
 out=P/'production/meshes'/f'SM_URB_Karswell_{tier}.obj';lines=['# Original Karswell decorative nonfunctional vent cover fragment. Physical apertures and formed body.','o Karswell_'+tier]+['v %.8f %.8f %.8f'%tuple(z)for z in vv]+['vn %.7f %.7f %.7f'%tuple(z)for z in ns]+['vt %.7f %.7f'%q for q in UV]+['s 1']
 for i,(q,u)in enumerate(zip(faces,ts)):lines.append('f '+' '.join(f'{x+1}/{y}/{normals[(roles[i],x)]}'for x,y in zip(q,u)))
 out.write_text('\n'.join(lines)+'\n');return {'vertices':len(vv),'triangles':len(ff),'closed_edges':len(edges),'material_volume_m3':vol,'boundary_wall_segments':len(exposed),'role_triangles':dict(collections.Counter(roles)),'bbox_m':[vv.min(0).tolist(),vv.max(0).tolist()],'touch_vertices_0_075_mm':int(np.sum(vv[:,1]<.000075)),'max_y_m':float(vv[:,1].max()),'min_face_area_m2':float(A.min()),'mesh_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'mesh_bytes':out.stat().st_size}
result={k:make(k,nx,nz,rd)for k,nx,nz,rd in [('Near',18,10,[0.,.07,.16,.40,.69,1.]),('Far',12,6,[0.,.12,.43,1.])]};(P/'proof/source-geometry.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
