from field import *
from collections import Counter
import json,hashlib
class Body:
 def __init__(self):
  self.v=[];self.vmap={};self.f=[];self.uv=[];self.umap={};self.tags=[]
 def vertex(self,p):
  key=tuple(np.round(p,6))
  if key not in self.vmap:self.vmap[key]=len(self.v);self.v.append(p)
  return self.vmap[key]
 def tex(self,uv):
  key=tuple(np.round(uv,8))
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
def tier(nf,nb,cham,pitch,ctrl=False):
 body=Body();PP,kinds,us=outline(nf,nb,cham);N=len(PP)
 from scipy.spatial import Delaunay
 def cap(boundary,tag,h,ref):
  poly=boundary[:,[0,2]];A=poly;B=np.roll(poly,-1,axis=0);AB=B-A
  def inside(v):
   x,z=v;con=(A[:,1]>z)!=(B[:,1]>z);den=B[:,1]-A[:,1];cross=A[:,0]+(z-A[:,1])*(B[:,0]-A[:,0])/np.where(abs(den)>1e-9,den,1.);return bool(np.sum(con&(x<cross))%2)
  def dist(v):
   f=np.clip(np.sum((v-A)*AB,axis=1)/np.maximum(np.sum(AB*AB,axis=1),1e-12),0,1);return np.linalg.norm(v-(A+f[:,None]*AB),axis=1).min()
  pts=[]
  for iy,z in enumerate(np.arange(-37+pitch*.6,37,pitch*.866)):
   for x in np.arange(-37+pitch*.6 +(iy%2)*pitch*.5,39,pitch):
    v=np.array([x,z])
    if inside(v) and dist(v)>pitch*.66:pts.append(v)
  xy=np.vstack([poly,np.array(pts)]);faces=Delaunay(xy).simplices;F=[]
  for ids in faces:
   tri=xy[ids]
   if abs(np.linalg.det(np.array([tri[1]-tri[0],tri[2]-tri[0]])))>1e-7 and inside(tri.mean(axis=0)):F.append(ids)
  E=Counter(tuple(sorted((int(a),int(b))))for ids in F for a,b in zip(ids,np.roll(ids,-1)));edges={k for k,v in E.items()if v==1};expected={tuple(sorted((j,(j+1)%N)))for j in range(N)};assert edges==expected,(tag,len(edges),len(expected),list(expected-edges)[:5])
  xyz=np.array([[x,top(x,z) if h else 0.,z]for x,z in xy]);xyz[:N]=boundary
  U=[atlas(tag,*uv2(q[0],q[2]))for q in xyz]
  for ids in F:body.tri([xyz[j]for j in ids],[U[j]for j in ids],ref,tag)
 b0=np.array([level(0,q,ctrl)for q in PP]);b1=np.array([level(8,q,ctrl)for q in PP]);cap(b0,'bottom',0,np.array([0,-1,0]));cap(b1,'top',1,np.array([0,1,0]))
 rings=np.array([[level(i,q,ctrl)for q in PP]for i in range(9)])
 for j,(kind,u0,_)in enumerate(us):
  if kind!='fracture':continue
  for i in range(1,8):
   h=i/8.;fade=smooth(u0/.10)*smooth((1-u0)/.10)*smooth(h/.13)*smooth((1-h)/.15);delta=fade*(3.2*(photo('fracture','h',u0,h)[...,0]-.57)+1.45*(photo('stone_exposedEdge','h',u0,h)[...,0]-.79));rings[i,j,[0,2]]+=np.array([.70710678,.70710678])*delta
 for j in range(N):
  k=(j+1)%N;kind,u0,u1=us[j];dr=PP[k]-PP[j];nn=np.array([dr[1],-dr[0]]);nn/=np.linalg.norm(nn)
  for i in range(8):
   A=rings[i,j];B=rings[i,k];C=rings[i+1,k];D=rings[i+1,j];h0=(D[1]+C[1]-A[1]-B[1])/2;proj=np.dot((D[[0,2]]+C[[0,2]]-A[[0,2]]-B[[0,2]])/2,nn)
   ref=np.array([nn[0]*h0,-proj,nn[1]*h0])
   if kind=='fracture':t='fracture';v0=i/8.;v1=(i+1)/8.
   elif i<3:t=kind;v0=i/3.;v1=(i+1)/3.
   elif i<5:t='under';v0=(i-3)/2.;v1=(i-2)/2.
   else:t='lip';v0=(i-5)/3.;v1=(i-4)/3.
   # front and left UV charts on respective real side; shared under/lip strips split physical direction by half-atlas.
   a0,a1=(u0,u1)
   if t in('under','lip'):
    a0,a1=(.02+.46*u0,.02+.46*u1)if kind=='front'else(.52+.46*u0,.52+.46*u1)
   body.quad([A,B,C,D],[atlas(t,a0,v0),atlas(t,a1,v0),atlas(t,a1,v1),atlas(t,a0,v1)],ref,t)
 return body
def output(q,folder,name):
 verts=np.array(q.v)*.001;faces=np.array([v for v,u in q.f]);tex=np.array(q.uv);norm=np.zeros_like(verts);a,b,c=np.moveaxis(verts[faces],1,0);cross=np.cross(b-a,c-a)
 for j in range(3):np.add.at(norm,faces[:,j],cross)
 norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-20)
 # Smooth only connected/compatible actual facet normals. Strong dihedral splits preserve brittle edge facets, not post-drawn outline.
 fn=cross/np.maximum(np.linalg.norm(cross,axis=1,keepdims=True),1e-20);neighbors=[[]for _ in verts]
 for j,face in enumerate(faces):
  for v in face:neighbors[v].append(j)
 ns=[];ns_map={};face_ns=[];split_corners=0
 for j,face in enumerate(faces):
  row=[]
  for v in face:
   ids=np.array(neighbors[v]);good=ids[(fn[ids]@fn[j])>=np.cos(np.deg2rad(35))]
   nn=np.sum(cross[good],axis=0);nn/=np.linalg.norm(nn)
   if len(good)<len(ids):split_corners+=1
   key=tuple(np.round(nn,8))
   if key not in ns_map:ns_map[key]=len(ns);ns.append(nn)
   row.append(ns_map[key])
  face_ns.append(row)
 with open(folder/name,'w')as out:
  out.write('# Original Selden fired-clay corner sliver, indexed geometry, actual sharp fracture normals, +Y up metres.\n');fmt=lambda a:' '.join('%.9f'%x for x in a)
  for v in verts:out.write('v '+fmt(v)+'\n')
  for u in tex:out.write('vt '+fmt(u)+'\n')
  for n in ns:out.write('vn '+fmt(n)+'\n')
  for (f,uv),nrow in zip(q.f,face_ns):out.write('f '+' '.join(f'{a+1}/{b+1}/{n+1}'for a,b,n in zip(f,uv,nrow))+'\n')
 oriented=Counter((a,b)for rr in faces for a,b in zip(rr,np.roll(rr,-1)));defects=[(a,b,count,oriented[b,a])for (a,b),count in oriented.items()if count!=1 or oriented[b,a]!=1];assert not defects,(len(defects),defects[:4]);uv0=tex[np.array([u for v,u in q.f])];z=(uv0[:,1,0]-uv0[:,0,0])*(uv0[:,2,1]-uv0[:,0,1])-(uv0[:,1,1]-uv0[:,0,1])*(uv0[:,2,0]-uv0[:,0,0]);assert np.linalg.norm(cross,axis=1).min()>2e-13 and np.abs(z).min()>1e-12
 return {'verts':len(verts),'triangles':len(faces),'solid_bounds_m':[verts.min(axis=0).tolist(),verts.max(axis=0).tolist()],'min_triangle_area_m2':float(np.linalg.norm(cross,axis=1).min()/2),'min_abs_UV_area':float(np.abs(z).min()/2),'outward_manifold_directed_edges':len(oriented),'outward_volume_m3':float(np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6),'submeshes':dict(Counter(q.tags)),'actual_source_normal_corners_split':split_corners,'normal_count':len(ns),'three_contact_stations_m':[[-.012,0,-.012],[.009,0,-.016],[-.015,0,.008]],'geometry_file':name}
if __name__=='__main__':
 out={}
 for k,nf,nb,ch,pitch,ctrl in [('Near',40,6,3,1.55,False),('Far',20,3,2,3.2,False),('FilledReturnControl',40,6,3,1.55,True),('FarFilledReturnControl',20,3,2,3.2,True)]:
  q=tier(nf,nb,ch,pitch,ctrl);out[k]=output(q,D/'meshes'if not ctrl else P/'proof','SM_URB_Selden_'+k+'.obj');print(k,out[k]['triangles'],flush=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
