"""Original inert torn flattened cable-jacket ribbon, decorative discarded rubber skin. Open strip, no bore, conductor, connector, functional device, electrical behavior or engineering design. Actual physical sheet thickness and torn lifted lips, not recolored prior tubular sleeve."""
from pathlib import Path
import math,json,hashlib,numpy as np,collections
P=Path(__file__).resolve().parents[1]
L=.216;knots=np.linspace(0,1,9);wl=np.array([.012,.014,.016,.018,.017,.016,.014,.011,.009]);wr=np.array([.016,.019,.018,.017,.019,.021,.020,.016,.011])
def ease(v):v=float(np.clip(v,0,1));return v*v*(3.-2.*v)
def base(u,t):
 xcenter=.014*math.sin(math.pi*(1.6*t-.2))+.006*math.sin(math.pi*(3*t+.12))
 l,r=np.interp(t,knots,wl),np.interp(t,knots,wr);x=xcenter-l+(l+r)*u
 # Actual irregular torn end contours (not a repeated manufactured edge).
 z=(t-.5)*L+.004*(1-t)**12*max(0.,1-abs((u-.72)/.27))-.005*t**14*max(0.,1-abs((u-.33)/.29))
 end=.0068*ease((.18-t)/.18)+.0093*ease((t-.81)/.19)
 lip_r=ease((u-.55)/.45)*min(1.,(l+r)/.031)*(.0045+.0068*ease((t-.20)/.35)+.0020*math.sin(math.pi*t))
 lip_l=ease((.28-u)/.28)*(.0021+.0037*ease((.5-t)/.5))
 # Compressed shallow region and uneven lifted remnant edge are modeled; central grade strip stays physically seated.
 y=end+lip_r+lip_l
 return np.array([x,y,z])
def point(u,t,side):
 b=base(u,t)
 if side:
  du=base(min(1,u+.00001),t)-base(max(0,u-.00001),t);dt=base(u,min(1,t+.00001))-base(u,max(0,t-.00001));n=np.cross(dt,du);n/=np.linalg.norm(n);assert n[1]>0.5
  # Real local art skin thickness, smaller toward a damaged edge. Not a specification for any functioning cable.
  h=.00078+.00028*math.sin(math.pi*u)+.00010*math.sin(math.pi*t);b=b+n*h
 return b
def make(tier,n,m):
 V=[];F=[];T=[];roles=[]
 def idx(s,j,k):return s*(m+1)*(n+1)+j*(n+1)+k
 for s in [0,1]:
  for j in range(m+1):
   for k in range(n+1):V.append(point(k/n,j/m,s))
 def add(q,t,r,d):
  a,b,c=[V[i]for i in q];n=np.cross(b-a,c-a)
  if np.dot(n,d)<0:q=(q[0],q[2],q[1]);t=(t[0],t[2],t[1])
  F.append(q);T.append(t);roles.append(r)
 def quad(q,t,r,d):add(q[:3],t[:3],r,d);add((q[0],q[2],q[3]),(t[0],t[2],t[3]),r,d)
 for a in [0,1]:
  for j in range(m):
   for k in range(n):
    q=(idx(a,j,k),idx(a,j,k+1),idx(a,j+1,k+1),idx(a,j+1,k));uv=tuple((k0/n,j0/m)for k0,j0 in [(k,j),(k+1,j),(k+1,j+1),(k,j+1)]);quad(q,uv,a,np.array([0.,1. if a else -1.,0.]))
 per=[(0,k)for k in range(n)]+[(j,n)for j in range(m)]+[(m,k)for k in range(n,0,-1)]+[(j,0)for j in range(m,0,-1)];pn=np.array([V[idx(0,j,k)]for j,k in per]);ds=np.r_[0,np.cumsum(np.linalg.norm(np.roll(pn,-1,axis=0)-pn,axis=1))]
 for i,(j,k)in enumerate(per):
  b=(i+1)%len(per);J,K=per[b];q=(idx(0,j,k),idx(0,J,K),idx(1,J,K),idx(1,j,k));d=np.array([0,0,-1 if j==0 else 1])if j==J else np.array([1 if k==n else -1,0,0]);h=np.linalg.norm(V[q[0]]-V[q[3]]);t0=((ds[i]/L,.05),(ds[i+1]/L,.05),(ds[i+1]/L,.05+h/L),(ds[i]/L,.05+h/L));quad(q,t0,2,d)
 v=np.array(V);f=np.array(F);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);areas=np.linalg.norm(nn,axis=1)*.5;assert areas.min()>1e-10
 edges=collections.Counter();ori=collections.Counter()
 for face in f:
  for a,b in zip(face,np.roll(face,-1)):
   k=(min(a,b),max(a,b));edges[k]+=1;ori[k]+=1 if a<b else -1
 assert all(c==2 for c in edges.values())and not any(ori.values());vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6;assert vol>0
 tex=np.array(T);ua=abs((tex[:,1,0]-tex[:,0,0])*(tex[:,2,1]-tex[:,0,1])-(tex[:,2,0]-tex[:,0,0])*(tex[:,1,1]-tex[:,0,1]))*.5;assert ua.min()>1e-13
 normals={};ni={};uvs={};trip=[]
 for i,tri in enumerate(f):
  for k in tri:normals.setdefault((roles[i],k),np.zeros(3));normals[(roles[i],k)]+=nn[i]
 vn=[]
 for k,value in normals.items():vn.append(value/np.linalg.norm(value));ni[k]=len(vn)
 for t0 in T:
  ids=[]
  for x in t0:
   if x not in uvs:uvs[x]=len(uvs)+1
   ids.append(uvs[x])
  trip.append(ids)
 out=P/'production/meshes'/f'SM_URB_Merewick_SplitFlat_{tier}.obj';lines=['# Original inert torn flattened decorative jacket ribbon; closed actual thin open-profile strip, no bore or functional device.','o '+out.stem]+['v %.7f %.7f %.7f'%tuple(x)for x in v]+['vn %.7f %.7f %.7f'%tuple(x)for x in vn]+['vt %.8f %.8f'%x for x in uvs]+['s 1']
 for i,tri in enumerate(f):lines.append('f '+' '.join(f'{k+1}/{j}/{ni[(roles[i],k)]}'for k,j in zip(tri,trip[i])))
 out.write_text('\n'.join(lines)+'\n');raw=np.array([list(map(float,x.split()[1:4]))for x in out.read_text().splitlines()if x.startswith('v ')]);serial_vol=np.einsum('ij,ij->i',raw[f[:,0]],np.cross(raw[f[:,1]],raw[f[:,2]])).sum()/6
 assert np.linalg.norm(raw-v,axis=1).max()<.0000001
 return {'mesh_file':out.name,'mesh_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'mesh_bytes':out.stat().st_size,'triangles':len(f),'vertices':len(v),'closed_edges':len(edges),'serialized_OBJ_volume_m3':float(serial_vol),'author_unserialized_volume_m3':float(vol),'bounds_m':[raw.min(0).tolist(),raw.max(0).tolist()],'min_area_m2':float(areas.min()),'min_UV_area':float(ua.min()),'actual_grade_foot_vertices':int((abs(raw[:,1])<=.000075).sum())}
r={tier:make(tier,n,m)for tier,n,m in [('Near',16,24),('Far',8,12)]}
probes=[]
for t in [.25,.5,.75]:
 for u,role in [(.125,'low_lip'),(.5,'seated_middle'),(.875,'raised_lip')]:
  q=point(u,t,0);p=point(u,t,1);probes.append({'section':t,'role':role,'actual_source_bottom_xz_m':q[[0,2]].tolist(),'actual_authoring_bottom_mm':q[1]*1000.,'actual_top_at_profile_parameter_mm':p[1]*1000.})
result={'scope':'Original broad split flattened jacket skin, inert decorative source only; no annular tube or functional device. Actual modeled closed thin skin with open U profile and locally upturned torn lips. Original authored polymer stock source, no new texture.','tiers':r,'native_section_probes':probes,'fixture_pivot_m':[1.42,.1,-1.27]}
(P/'proof/authored-source-geometry.json').write_text(json.dumps(result,indent=2)+'\n');print([(x,a['triangles'],a['mesh_bytes'])for x,a in r.items()])
