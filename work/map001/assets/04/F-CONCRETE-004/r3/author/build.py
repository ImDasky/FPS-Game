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
  vi=[self.vertex(v)for v in q];ui=[self.tex(x)for x in u]
  if len(set(vi))<3:return
  a,b,c=q;au=np.cross(b-a,c-a)
  flip=tag in ('masonry:top','masonry:front','masonry:right')
  if flip:vi[1],vi[2]=vi[2],vi[1];ui[1],ui[2]=ui[2],ui[1]
  self.f.append((vi,ui));self.tags.append(tag)
 def grid(self,q,u,v,key,ref,tag):
  uv0,uv1=atlas(key,u,v);uvs=np.stack(np.broadcast_arrays(uv0,uv1),-1)
  for i in range(q.shape[0]-1):
   for j in range(q.shape[1]-1):
    ids=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
    for ix in ((0,1,2),(0,2,3))if(i+j)%2==0 else ((0,1,3),(1,2,3)):
     self.tri([q[ids[a]]for a in ix],[uvs[ids[a]]for a in ix],ref,tag)
def tier(n,w,vertical,control=False):
 Q=Body();sx=np.linspace(0,1,n+1);tx=np.linspace(0,1,w+1);hu=np.linspace(0,1,vertical+1);hu=np.unique(np.r_[hu,[.025,.05,.085,.300,.325,.350,.375,.400,.90,.95,.975]])
 for name,ix,iy,ref in [('top',sx,tx,[0,1,0]),('bottom',sx,tx,[0,-1,0]),('front',sx,hu,[0,0,-1]),('back',sx,hu,[0,0,1]),('left',tx,hu,[-1,0,0]),('right',tx,hu,[1,0,0])]:
  u,v=np.meshgrid(ix,iy,indexing='ij');s,t,h=(u,v,1 if name=='top'else 0)if name in('top','bottom')else(u,1 if name=='back'else 0,v)if name in('front','back')else(0 if name=='left'else 1,u,v)
  Q.grid(pos(s,t,h,not control),u,v,name,np.array(ref),'masonry:'+name)
 return Q
def output(q,folder,name):
 verts=np.array(q.v)*.001;faces=np.array([v for v,u in q.f]);tex=np.array(q.uv);norm=np.zeros_like(verts);a,b,c=np.moveaxis(verts[faces],1,0);cross=np.cross(b-a,c-a)
 for j in range(3):np.add.at(norm,faces[:,j],cross)
 norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-20)
 with open(folder/name,'w')as out:
  out.write('# Original Veynor formed precast corner and actual seam, +Y up, metres.\n');fmt=lambda a:' '.join('%.9f'%x for x in a)
  for v in verts:out.write('v '+fmt(v)+'\n')
  for u in tex:out.write('vt '+fmt(u)+'\n')
  for n in norm:out.write('vn '+fmt(n)+'\n')
  for f,uv in q.f:out.write('f '+' '.join(f'{a+1}/{b+1}/{a+1}'for a,b in zip(f,uv))+'\n')
 oriented=Counter((a,b)for rr in faces for a,b in zip(rr,np.roll(rr,-1)));defects=[(a,b,count,oriented[b,a])for (a,b),count in oriented.items()if count!=1 or oriented[b,a]!=1];assert not defects,(len(defects),defects[:4]);uv0=tex[np.array([u for v,u in q.f])];z=(uv0[:,1,0]-uv0[:,0,0])*(uv0[:,2,1]-uv0[:,0,1])-(uv0[:,1,1]-uv0[:,0,1])*(uv0[:,2,0]-uv0[:,0,0]);assert np.linalg.norm(cross,axis=1).min()>2e-13 and np.abs(z).min()>1e-12
 return {'verts':len(verts),'triangles':len(faces),'solid_bounds_m':[verts.min(axis=0).tolist(),verts.max(axis=0).tolist()],'min_triangle_area_m2':float(np.linalg.norm(cross,axis=1).min()/2),'min_abs_UV_area':float(np.abs(z).min()/2),'outward_manifold_directed_edges':len(oriented),'outward_volume_m3':float(np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6),'submeshes':dict(Counter(q.tags)),'three_contact_stations_m':[(pos(s,t,0)*.001).tolist()for s,t in[(.25,.25),(.75,.25),(.5,.75)]],'geometry_file':name}
if __name__=='__main__':
 out={}
 for k,n,w,h,ctrl in [('Near',56,20,16,False),('Far',28,10,8,False),('NoSeamControl',56,20,16,True),('FarNoSeamControl',28,10,8,True)]:
  q=tier(n,w,h,ctrl);out[k]=output(q,D/'meshes'if not ctrl else P/'proof','SM_URB_Veynor_'+k+'.obj');print(k,out[k]['triangles'],flush=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
