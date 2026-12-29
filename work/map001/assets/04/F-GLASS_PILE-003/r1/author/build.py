"""Original Harthfen broken window glass scene dressing. All shards decorative, no functional/collision use.
Actual closed flat sheet geometry with physically formed small chamfers and localized irregular fracture edge facets.
Metres output, +Y up. Authored millimetre scale is fictional scene geometry, not real manufacturing or equipment use.
"""
from pathlib import Path
from collections import Counter
import json,math,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1];D=P/'production'
# distinct hand-authored fracture paths, no repeat export. One or two clean original pane edges retained on larger panes.
PARTS=[
 dict(n="BroadClear",family="clear",xy=[[-44,-23],[-14,-29],[36,-22],[46,5],[31,22],[9,27],[-4,13],[-26,20],[-43,4]],at=[-23,-13],angle=11.,t=3.2,clean=[0,1],phase=0),
 dict(n="GreenTriangle",family="green",xy=[[-27,-19],[26,-12],[15,23],[-5,12],[-12,3]],at=[62,-28],angle=-22.,t=4.,clean=[0],phase=3),
 dict(n="LongSliver",family="clear",xy=[[-32,-7],[-17,-12],[31,-5],[23,9],[-4,4],[-24,8]],at=[-69,47],angle=28.,t=3.2,clean=[1],phase=5),
 dict(n="GreenCorner",family="green",xy=[[-19,-16],[18,-17],[22,16],[3,13],[-11,16],[-17,5]],at=[18,48],angle=19.,t=4.,clean=[0,1],phase=7),
 dict(n="SmallClear",family="clear",xy=[[-9,-12],[10,-7],[8,7],[-5,12],[-12,2]],at=[53,12],angle=-13.,t=3.2,clean=[],phase=9),
 dict(n="PaleChip",family="green",xy=[[-10,-8],[13,-5],[7,11],[-7,7]],at=[-98,-45],angle=7.,t=4.,clean=[],phase=11),
 dict(n="ClearTriangle",family="clear",xy=[[-14,-9],[15,-5],[9,13],[-8,10]],at=[86,43],angle=-31.,t=3.2,clean=[],phase=13),
]
# Actual deterministic selected shallow fracture edge chips, not painted random noise.
def cross(a,b):return float(a[0]*b[1]-a[1]*b[0])
def area(v):return .5*sum(cross(a,b)for a,b in zip(v,np.roll(v,-1,axis=0)))
def outline(k,far=False):
 v=np.array(k['xy'],float);assert area(v)>0
 pts=[];features=[]
 for j,(a,b) in enumerate(zip(v,np.roll(v,-1,axis=0))):
  vec=b-a;L=np.linalg.norm(vec);n=np.array([vec[1],-vec[0]])/L
  pieces=max(1,int(np.ceil(L/6.8)))
  # Preserve all genuinely fractured-edge vertices at both tiers; Far removes intermediate vertices only along actual straight manufactured edge. This avoids low-angle glass scatter silhouette gap popping.
  st=list(range(pieces)) if (not far or j not in k['clean']) else [0]
  for q in st:
   f=q/pieces;pp=a+f*vec;is_clean=j in k['clean']
   if q and not is_clean:
    seq=[.0,-.22,.12,-.40,.055,.18,-.10,.29,-.19]
    pp=pp+n*seq[(q*3+j+k['phase'])%len(seq)]
   pts.append(pp);features.append((j,q,is_clean))
 return np.array(pts),features
def inset(v,i,d):
 a,b,c=v[i-1],v[i],v[(i+1)%len(v)]
 d0=b-a;d1=c-b;d0/=np.linalg.norm(d0);d1/=np.linalg.norm(d1)
 n0=np.array([-d0[1],d0[0]]);n1=np.array([-d1[1],d1[0]])
 vec=n0+n1;den=max(.19,1+np.dot(n0,n1));shift=d*vec/den
 if np.linalg.norm(shift)>d*2.8:shift*=d*2.8/np.linalg.norm(shift)
 return b+shift
def inside_tri(p,a,b,c):
 return cross(b-a,p-a)>=-1e-8 and cross(c-b,p-b)>=-1e-8 and cross(a-c,p-c)>=-1e-8
def ears(v):
 ids=list(range(len(v)));F=[]
 while len(ids)>3:
  ok=False
  for i,b in enumerate(ids):
   a,c=ids[i-1],ids[(i+1)%len(ids)]
   if cross(v[b]-v[a],v[c]-v[b])<=1e-8:continue
   if any(inside_tri(v[w],v[a],v[b],v[c]) for w in ids if w not in (a,b,c)):continue
   F.append((a,b,c));ids.pop(i);ok=True;break
  if not ok:raise RuntimeError(('ear clipping blocked',v[ids]))
 F.append(tuple(ids));assert cross(v[ids[1]]-v[ids[0]],v[ids[2]]-v[ids[0]])>1e-9
 return F
class Body:
 def __init__(self):
  self.v=[];self.vmap={};self.f=[];self.uv=[];self.umap={};self.tags=[]
 def vertex(self,p):
  key=tuple(np.round(p,7))
  if key not in self.vmap:self.vmap[key]=len(self.v);self.v.append(np.array(p))
  return self.vmap[key]
 def tex(self,uv):
  key=tuple(np.round(uv,9))
  if key not in self.umap:self.umap[key]=len(self.uv);self.uv.append(uv)
  return self.umap[key]
 def tri(self,q,u,ref,tag):
  vi=[self.vertex(x)for x in q];ui=[self.tex(x)for x in u]
  if len(set(vi))<3:return
  n=np.cross(q[1]-q[0],q[2]-q[0])
  if np.dot(n,ref)<0:vi[1],vi[2]=vi[2],vi[1];ui[1],ui[2]=ui[2],ui[1]
  self.f.append((vi,ui));self.tags.append(tag)
 def quad(self,coords,uv,ref,tag):
  for ids in ((0,1,2),(0,2,3)):self.tri([coords[k]for k in ids],[uv[k]for k in ids],ref,tag)
def xz_world(k,xy):
 c,s=np.cos(np.deg2rad(k['angle'])),np.sin(np.deg2rad(k['angle']))
 return np.array([c*xy[0]-s*xy[1],s*xy[0]+c*xy[1]])+k['at']
def body(k,far=False,flat=False):
 v,feat=outline(k,far);N=len(v);t=k['t'];yfac=.21/t if flat else 1
 # Real source broken-edge bevel depth varies locally, asymmetric from face to face, preserving broad glazing faces.
 b=[];h=[]
 for j,(edge,q,clean) in enumerate(feat):
  if clean:bot,top=.13,.15
  else:
   q0=(edge*5+q*3+k['phase'])%9
   bot=[.15,.24,.19,.28,.16,.33,.21,.17,.25][q0]
   top=[.23,.36,.18,.42,.22,.49,.31,.27,.20][q0]
  b.append((bot,top));h.append((bot*1.05,top*1.10))
 inset0=np.array([inset(v,j,b[j][0])for j in range(N)]);inset1=np.array([inset(v,j,b[j][1])for j in range(N)])
 # Four physical rings, flat glass main faces; true narrow jagged fractured perimeter, not a zero-thickness alpha card.
 ring=[[(p,0.)for p in inset0],[(p,h[j][0])for j,p in enumerate(v)],[(p,t-h[j][1])for j,p in enumerate(v)],[(p,t)for p in inset1]]
 def w(xy,y):
  p=xz_world(k,xy);return np.array([p[0],y*yfac,p[1]])
 R=np.array([[w(p,y)for p,y in rr]for rr in ring])
 source=np.array(k['xy']);low=source.min(axis=0);high=source.max(axis=0);unc=lambda p:(p-low)/(high-low)
 def faceuv(p,flip=False):
  u0,u1=np.clip(unc(p),0,1);return (.045+.91*(1-u0 if flip else u0),.085+.595*u1)
 q=Body();F=[ears(inset0),ears(inset1)]
 for fi,idx in zip(F,[0,3]):
  points=inset0 if idx==0 else inset1
  for a in fi:q.tri([R[idx,j]for j in a],[faceuv(points[j],idx==0)for j in a],np.array([0,-1 if idx==0 else 1,0]),'bottom'if idx==0 else'top')
 lengths=np.linalg.norm(np.roll(v,-1,axis=0)-v,axis=1);uvals=np.hstack([0,np.cumsum(lengths)/lengths.sum()])
 levels=[.804,.849,.917,.968]
 for j in range(N):
  i=(j+1)%N;rv=R[1,i]-R[1,j];ref=np.array([rv[2],0,-rv[0]])
  for m in range(3):
   u0=.035+.93*uvals[j];u1=.035+.93*uvals[j+1];y0=levels[m];y1=levels[m+1]
   q.quad([R[m,j],R[m,i],R[m+1,i],R[m+1,j]],[(u0,y0),(u1,y0),(u1,y1),(u0,y1)],ref+np.array([0,(-.4 if m==0 else .4 if m==2 else 0)*np.linalg.norm(ref),0]),'low_bevel'if m==0 else 'fracture_wall'if m==1 else 'high_bevel')
 # Actual bottom receiver test samples: choose well separated triangle centroids, all exactly on true planar support.
 centers=np.array([R[0,list(ids)].mean(axis=0)for ids in F[0]])
 # longest far-separated points, maximize triangle area among actual interior support candidates
 ids=[int(np.argmin(centers[:,0])),int(np.argmax(centers[:,0]))]
 delta=(centers[ids[1]]-centers[ids[0]])[[0,2]];diff=(centers-centers[ids[0]])[:,[0,2]];ids.append(int(np.argmax(np.abs(delta[0]*diff[:,1]-delta[1]*diff[:,0]))))
 support=centers[ids]
 # Actual bead check probe coordinates in top bevel midpoint, away from authored corners.
 idxs=sorted(range(N), key=lambda j:lengths[j],reverse=True)[:3]
 probes=[]
 for j in idxs:
  i=(j+1)%N
  xz=(.62*(R[2,j]+R[2,i])+.38*(R[3,j]+R[3,i]))/2
  probes.append([float(xz[0]),0.,float(xz[2])])
 caliper={'edge_u':uvals.tolist(),'edge_midwall_caliper_mm':[float(t-h[j][0]-h[j][1])for j in range(N)]+[float(t-h[0][0]-h[0][1])],'constant_broad_caliper_mm':t}
 return q,{'support_mm':support.tolist(),'bevel_probe_mm':probes,'caliper':caliper,'outline_world_mm':[xz_world(k,p).tolist()for p in v],'original_nominal_face_thickness_mm':float((.21 if flat else t)),'plane_cap_triangles':len(F[0])+len(F[1])}
def write_obj(q,path):
 verts=np.array(q.v)*.001;faces=np.array([v for v,u in q.f]);tex=np.array(q.uv);a,b,c=np.moveaxis(verts[faces],1,0);crosses=np.cross(b-a,c-a)
 fn=crosses/np.maximum(np.linalg.norm(crosses,axis=1,keepdims=True),1e-20);neighbors=[[]for _ in verts]
 for j,face in enumerate(faces):
  for v in face:neighbors[v].append(j)
 ns=[];ns_map={};face_ns=[];split_corners=0
 for j,face in enumerate(faces):
  row=[]
  for v in face:
   ids=np.array(neighbors[v]);good=ids[(fn[ids]@fn[j])>=np.cos(np.deg2rad(28))]
   nn=np.sum(crosses[good],axis=0);nn/=np.linalg.norm(nn)
   if len(good)<len(ids):split_corners+=1
   key=tuple(np.round(nn,8))
   if key not in ns_map:ns_map[key]=len(ns);ns.append(nn)
   row.append(ns_map[key])
  face_ns.append(row)
 with path.open('w')as out:
  out.write('# Harthfen original passive planar window pane fragments; real thickness and physical bevels +Y up metres.\n');fmt=lambda a:' '.join('%.9f'%x for x in a)
  for v in verts:out.write('v '+fmt(v)+'\n')
  for u in tex:out.write('vt '+fmt(u)+'\n')
  for n in ns:out.write('vn '+fmt(n)+'\n')
  for (f,uv),nrow in zip(q.f,face_ns):out.write('f '+' '.join(f'{a+1}/{b+1}/{n+1}'for a,b,n in zip(f,uv,nrow))+'\n')
 oriented=Counter((a,b)for rr in faces for a,b in zip(rr,np.roll(rr,-1)));bad=[(a,b)for(a,b),count in oriented.items()if count!=1 or oriented[b,a]!=1];assert not bad,(path,bad[:5]);uv0=tex[np.array([u for v,u in q.f])];z=(uv0[:,1,0]-uv0[:,0,0])*(uv0[:,2,1]-uv0[:,0,1])-(uv0[:,1,1]-uv0[:,0,1])*(uv0[:,2,0]-uv0[:,0,0]);assert np.linalg.norm(crosses,axis=1).min()>1e-14 and np.abs(z).min()>1e-13,(path,np.linalg.norm(crosses,axis=1).min(),np.abs(z).min())
 return {'verts':len(verts),'triangles':len(faces),'bounds_m':[verts.min(axis=0).tolist(),verts.max(axis=0).tolist()],'min_triangle_area_m2':float(np.linalg.norm(crosses,axis=1).min()/2),'min_abs_uv_area':float(np.abs(z).min()/2),'outward_volume_m3':float(np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6),'submeshes':dict(Counter(q.tags)),'source_split_corners':split_corners,'normal_count':len(ns),'geometry_file':path.name}
if __name__=='__main__':
 data={}
 for k in PARTS:
  data[k['n']]={'family':k['family'],'authored_pad_mm':k['at'],'tiers':{}}
  for tier,far,flat in [('Near',False,False),('Far',True,False),('FlatNear',False,True),('FlatFar',True,True)]:
   q,r=body(k,far,flat);name=f'{tier}_{k["n"]}.obj';path=(D/'meshes' if not flat else P/'proof/controls')/name
   r.update(write_obj(q,path));assert r['outward_volume_m3']>0;data[k['n']]['tiers'][tier]=r
  print(k['n'],[(j,data[k['n']]['tiers'][j]['triangles'])for j in ('Near','Far')],flush=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(data,indent=2)+'\n')
 # Independent actual 2D polygon separation including crossing and containment, no shape library dependency.
 def dist_seg(p,a,b):
  d=b-a;t=np.clip(np.dot(p-a,d)/np.dot(d,d),0,1);return float(np.linalg.norm(p-a-t*d))
 def seggap(a,b,c,d):
  k1=cross(b-a,c-a);k2=cross(b-a,d-a);k3=cross(d-c,a-c);k4=cross(d-c,b-c)
  if k1*k2<0 and k3*k4<0:return 0.
  return min(dist_seg(a,c,d),dist_seg(b,c,d),dist_seg(c,a,b),dist_seg(d,a,b))
 def inside(p,v):
  a=v;b=np.roll(v,-1,axis=0);return bool(np.sum(((a[:,1]>p[1])!=(b[:,1]>p[1]))&(p[0]<a[:,0]+(p[1]-a[:,1])*(b[:,0]-a[:,0])/np.where(abs(b[:,1]-a[:,1])<1e-10,1e-10,b[:,1]-a[:,1])))%2)
 for tier in ('Near','Far'):
  polys={n:np.array(q['tiers'][tier]['outline_world_mm'])for n,q in data.items()}
  gaps=[]
  for i,(n,p) in enumerate(polys.items()):
   for m,q in list(polys.items())[i+1:]:
    v=min(seggap(a,b,c,d)for a,b in zip(p,np.roll(p,-1,axis=0))for c,d in zip(q,np.roll(q,-1,axis=0)))
    assert v>.3 and not inside(p[0],q)and not inside(q[0],p),(tier,n,m,v)
    gaps.append([n,m,v])
  print(tier,'minimum physical plan separation mm',min(x[2]for x in gaps));(P/'proof'/f'{tier.lower()}-plan-gap.json').write_text(json.dumps(gaps,indent=2)+'\n')
