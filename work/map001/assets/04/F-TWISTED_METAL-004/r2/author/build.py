"""F-TWISTED_METAL-004 originally authored visual sheet scrap, no functional usage.
Coordinates x length, +Y up, +Z across folded decorative silhouette; millimetres inside author then metre native source.
No actual measured aluminum product nor engineering specification. Physical skin and decorative crease.
"""
import numpy as np, math,json,hashlib
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parents[1];D=P/'production'
PI=math.pi
th=.45
# Actual nonfunctional broad bowed fascia and lying-back open curl across a short side.
segments=np.array([0.,44.,57.,69.,69.+3.4*PI,69.+3.4*PI+6.8]);TOTAL=segments[-1]
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def prof(t,negative=False):
 if t<=44:return .45,-40.+t
 if t<=57:
  f=(t-44)/13;return .45+5.6*sm(f),4+(t-44)
 if t<=69:return 6.05,17+t-57
 if negative:return 6.05,29+t-69
 if t<=segments[4]:
  phi=(t-69)/3.4-PI/2
  return 9.45+3.4*math.sin(phi),29+3.4*math.cos(phi)
 return 12.85,29-(t-segments[4])
def surface(s,t,negative=False):
 y,z=prof(t,negative);fr=t/TOTAL
 # asymmetric former chopped shade fascia, broadly tapering one flank and with an interrupted narrow original folded tip.
 l=-58+6.2*fr+2.2*math.sin(fr*8.6)+2.1*math.exp(-((fr-.28)/.12)**2)+.55*math.sin(fr*27)
 r=61-8.8*fr+1.7*math.sin(fr*11.5)-2.9*math.exp(-((fr-.54)/.08)**2)
 x=l+(r-l)*s
 left=sm((.16-s)/.16);right=sm((s-.83)/.17);tz=z+15
 tw=.047*left-.028*right
 y0=y-.45;y1=y0*math.cos(tw)+tz*math.sin(tw)+.45+2.0*left+1.8*right
 z1=tz*math.cos(tw)-y0*math.sin(tw)-15
 # genuinely broad irregular raised diagonal crease within the painted web and separate shallow compression field.
 if not negative and t<44:
  xt=(s-.55)/.31; ridge=math.exp(-.5*((z+13.+10*xt)/4.5)**2);env=max(0,1-xt*xt)**2
  y1+=3.3*env*ridge*sm((44-t)/8)*sm(t/6)
  # smaller broad standing fold near one outer corner, not repeated scallop.
  y1+=1.65*math.exp(-.5*((s-.23)/.10)**2-.5*((z+28.)/4.8)**2)*sm((t)/8)*sm((44-t)/7)
 return np.array([x,y1,z1])
def point(s,t,side,negative=False):
 dt=1e-4;ds=1e-5
 p=surface(s,t,negative)
 ds0=surface(min(1,s+ds),t,negative)-surface(max(0,s-ds),t,negative)
 dt0=surface(s,min(TOTAL,t+dt),negative)-surface(s,max(0,t-dt),negative)
 n=np.cross(ds0,dt0);n/=np.linalg.norm(n)
 return p+side*th*n,n
def uv(s,t,side):return (.06+.67*s,(.08 if side==1 else .56)+.415*t/TOTAL)
def make(n,counts,neg=False):
 S=np.unique(np.hstack([np.linspace(0,1,n+1),[.16,.24,.43,.55,.67,.75,.83]]));T=[]
 for i,ni in enumerate(counts):T.extend(np.linspace(segments[i],segments[i+1],ni+1)[:-1])
 T.append(TOTAL);T=np.unique(np.hstack([T,[18.2,22.5,27.,31.5,36.]]))
 q=Body();points={k:np.array([[point(s,t,k,neg)[0]for t in T]for s in S])for k in(-1,1)}
 for k in(-1,1):
  for i in range(len(S)-1):
   for j in range(len(T)-1):
    C=[points[k][i,j],points[k][i+1,j],points[k][i+1,j+1],points[k][i,j+1]]
    U=[uv(S[i],T[j],k),uv(S[i+1],T[j],k),uv(S[i+1],T[j+1],k),uv(S[i],T[j+1],k)]
    _,n0=point((S[i]+S[i+1])/2,(T[j]+T[j+1])/2,k,neg)
    q.quad(C,U,n0*k,'painted_outer_skin' if k==-1 else 'inner_corroded_skin')
 for i0,sgn in[(0,-1),(len(S)-1,1)]:
  for j in range(len(T)-1):
   v0=.06+.67*T[j]/TOTAL;v1=.06+.67*T[j+1]/TOTAL;off=.03 if i0==0 else .52
   A=points[-1][i0,j];B=points[-1][i0,j+1];C=points[1][i0,j+1];E=points[1][i0,j]
   q.quad([A,B,C,E],[(v0,off),(v1,off),(v1,off+.010),(v0,off+.010)],np.array([sgn,0,0]),'oxidized_sheared_end')
 for j0,sgn in[(0,-1),(len(T)-1,1)]:
  for i in range(len(S)-1):
   s=(S[i]+S[i+1])/2;t=T[j0];offset=.535 if j0==0 else .995-.01;v0=.06+.67*S[i];v1=.06+.67*S[i+1];n0=(surface(s,min(TOTAL,t+.01),neg)-surface(s,max(0,t-.01),neg))*sgn
   A=points[-1][i,j0];B=points[-1][i+1,j0];C=points[1][i+1,j0];E=points[1][i+1,j0]
   E=points[1][i,j0]
   q.quad([A,B,C,E],[(v0,offset),(v1,offset),(v1,offset+.010),(v0,offset+.010)],n0,'real_thickness_edge')
 return q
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
  out.write('# Original Rindle folded decorative trim offcut, physically closed broad shallow curved original painted fascia offcut, actual split normals, +Y up metres.\n');fmt=lambda a:' '.join('%.9f'%x for x in a)
  for v in verts:out.write('v '+fmt(v)+'\n')
  for u in tex:out.write('vt '+fmt(u)+'\n')
  for n in ns:out.write('vn '+fmt(n)+'\n')
  for (f,uv),nrow in zip(q.f,face_ns):out.write('f '+' '.join(f'{a+1}/{b+1}/{n+1}'for a,b,n in zip(f,uv,nrow))+'\n')
 oriented=Counter((a,b)for rr in faces for a,b in zip(rr,np.roll(rr,-1)));defects=[(a,b,count,oriented[b,a])for (a,b),count in oriented.items()if count!=1 or oriented[b,a]!=1];assert not defects,(len(defects),defects[:4]);uv0=tex[np.array([u for v,u in q.f])];z=(uv0[:,1,0]-uv0[:,0,0])*(uv0[:,2,1]-uv0[:,0,1])-(uv0[:,1,1]-uv0[:,0,1])*(uv0[:,2,0]-uv0[:,0,0]);assert np.linalg.norm(cross,axis=1).min()>2e-13 and np.abs(z).min()>1e-12
 return {'verts':len(verts),'triangles':len(faces),'solid_bounds_m':[verts.min(axis=0).tolist(),verts.max(axis=0).tolist()],'min_triangle_area_m2':float(np.linalg.norm(cross,axis=1).min()/2),'min_abs_UV_area':float(np.abs(z).min()/2),'outward_manifold_directed_edges':len(oriented),'outward_volume_m3':float(np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6),'submeshes':dict(Counter(q.tags)),'actual_source_normal_corners_split':split_corners,'normal_count':len(ns),'three_contact_stations_m':[[-.011,0,-.039],[.029,0,-.038],[.029,0,.003]],'geometry_file':name}

if __name__=='__main__':
 out={}
 for k,n,counts,neg in [('Near',29,[16,8,7,14,5],False),('Far',14,[9,5,4,7,3],False),('OpenFoldControl',29,[16,8,7,14,5],True),('FarOpenFoldControl',14,[9,5,4,7,3],True)]:
  q=make(n,counts,neg);out[k]=output(q,D/'meshes'if not neg else P/'proof','SM_URB_Rindle_'+k+'.obj');print(k,out[k]['triangles'],out[k]['solid_bounds_m'],flush=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
