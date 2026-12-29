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
def tier(n,hor,vert,arc,radial,filled=False):
 body=Body();out=ring(hor,vert,arc);inn=ring(hor,vert,arc,True);N=len(out);us=np.linspace(0,1,n+1);arc0=contour_u(out);arc1=contour_u(inn)
 def pipe(r,inner):
  a=arc1 if inner else arc0;name='inner'if inner else'outer'
  s=np.broadcast_to(us[:,None],(len(us),N));z=np.broadcast_to(r[:,0],s.shape);y=np.broadcast_to(r[:,1],s.shape);xyz=pos(s,z,y,inner)
  for i in range(n):
   for j in range(N):
    k=(j+1)%N;ref=np.array([0,xyz[i,j,1]+xyz[i,k,1]-15.6,xyz[i,j,2]+xyz[i,k,2]])*(-1 if inner else 1)
    uv=[atlas(name,us[i],a[j]),atlas(name,us[i+1],a[j]),atlas(name,us[i+1],a[j+1]),atlas(name,us[i],a[j+1])]
    body.quad([xyz[i,j],xyz[i+1,j],xyz[i+1,k],xyz[i,k]],uv,ref,name)
  return xyz
 O=pipe(out,False)
 if not filled:I=pipe(inn,True)
 for end,k0,s0,tag in [('left',0,0.,'left_end'),('right',-1,1.,'right_end')]:
  ref=np.array([-1 if end=='left'else 1,0,0]);A=O[k0]
  if not filled:
   B=I[k0];z0=np.arange(radial+1)/radial
   for i in range(radial):
    for j in range(N):
     k=(j+1)%N;r0,r1=z0[i],z0[i+1]
     def point(t,u):
      Q=(1-t)*A[u]+t*B[u]
      # physical fractured ring intermediate crumbs stay between true outer and inner boundaries.
      if 0<t<1:
       z,y=Q[2],Q[1];ph=phase(z,y);grain=photo(tag,'h',arc0[u],t)[...,0];Q[0]+=.58*np.sin(np.pi*t)*(np.cos(7*ph)+.4*np.sin(11*ph))+.82*np.sin(np.pi*t)*(grain-.53)
      return Q
     uv=[atlas(tag,arc0[j],r0),atlas(tag,arc0[j+1],r0),atlas(tag,arc0[j+1],r1),atlas(tag,arc0[j],r1)]
     body.quad([point(r0,j),point(r0,k),point(r1,k),point(r1,j)],uv,ref,tag)
  else:
   # Deliberately false solid control caps the actual unchanged shell exterior. Actual channel geometry is omitted from this control.
   C=np.array([A[:,0].mean(),7.8,0.])
   for j in range(N):
    k=(j+1)%N;uv=[atlas(tag,.5+.46*A[j,2]/24.1,.5+.46*(A[j,1]-7.8)/8.0),atlas(tag,.5+.46*A[k,2]/24.1,.5+.46*(A[k,1]-7.8)/8.0),atlas(tag,.5,.5)]
    body.tri([A[j],A[k],C],uv,ref,tag)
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
  out.write('# Original Thornebay fired-clay corner sliver, indexed geometry, actual sharp fracture normals, +Y up metres.\n');fmt=lambda a:' '.join('%.9f'%x for x in a)
  for v in verts:out.write('v '+fmt(v)+'\n')
  for u in tex:out.write('vt '+fmt(u)+'\n')
  for n in ns:out.write('vn '+fmt(n)+'\n')
  for (f,uv),nrow in zip(q.f,face_ns):out.write('f '+' '.join(f'{a+1}/{b+1}/{n+1}'for a,b,n in zip(f,uv,nrow))+'\n')
 oriented=Counter((a,b)for rr in faces for a,b in zip(rr,np.roll(rr,-1)));defects=[(a,b,count,oriented[b,a])for (a,b),count in oriented.items()if count!=1 or oriented[b,a]!=1];assert not defects,(len(defects),defects[:4]);uv0=tex[np.array([u for v,u in q.f])];z=(uv0[:,1,0]-uv0[:,0,0])*(uv0[:,2,1]-uv0[:,0,1])-(uv0[:,1,1]-uv0[:,0,1])*(uv0[:,2,0]-uv0[:,0,0]);assert np.linalg.norm(cross,axis=1).min()>2e-13 and np.abs(z).min()>1e-12
 return {'verts':len(verts),'triangles':len(faces),'solid_bounds_m':[verts.min(axis=0).tolist(),verts.max(axis=0).tolist()],'min_triangle_area_m2':float(np.linalg.norm(cross,axis=1).min()/2),'min_abs_UV_area':float(np.abs(z).min()/2),'outward_manifold_directed_edges':len(oriented),'outward_volume_m3':float(np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6),'submeshes':dict(Counter(q.tags)),'actual_source_normal_corners_split':split_corners,'normal_count':len(ns),'three_contact_stations_m':[(pos(s,z,0)*.001).tolist()for s,z in[(.25,-9.),(.75,-9.),(.5,9.)]],'geometry_file':name}
if __name__=='__main__':
 out={}
 for name,n,hor,vert,arc,r,fill in [('Near',46,16,6,4,3,False),('Far',24,12,4,3,2,False),('FilledControl',46,16,6,4,3,True),('FarFilledControl',24,12,4,3,2,True)]:
  q=tier(n,hor,vert,arc,r,fill);out[name]=output(q,D/'meshes'if not fill else P/'proof','SM_URB_Thornebay_'+name+'.obj');print(name,out[name]['triangles'],flush=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
