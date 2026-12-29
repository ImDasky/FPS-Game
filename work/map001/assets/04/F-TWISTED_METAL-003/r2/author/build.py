"""F-TWISTED_METAL-003 originally authored visual sheet scrap, no functional usage.
Coordinates x length, +Y up, +Z across folded decorative silhouette; millimetres inside author then metre native source.
No actual measured aluminum product nor engineering specification. Physical skin and decorative crease.
"""
import numpy as np, math,json,hashlib
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parents[1];D=P/'production'
PI=math.pi
th=.375
# arclength mm of main face, corner turn, straight upstand, local loop, returned short lip.
segments=np.array([0.,34.,34.+3*PI/2,34.+3*PI/2+12.,34.+3*PI/2+12+1.6*PI,34.+3*PI/2+12+1.6*PI+6])
TOTAL=segments[-1]
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def prof(t,negative=False):
 if t<=segments[1]:return .375,-24.+t
 if t<=segments[2]:
  phi=(t-segments[1])/3-PI/2;return 3.375+3*math.sin(phi),10+3*math.cos(phi)
 if t<=segments[3]:return 3.375+t-segments[2],13.
 if negative:return 15.375+t-segments[3],13.
 if t<=segments[4]:
  phi=(t-segments[3])/1.6;return 15.375+1.6*math.sin(phi),11.4+1.6*math.cos(phi)
 return 15.375-(t-segments[4]),9.8
def surface(s,t,negative=False):
 y,z=prof(t,negative)
 # irregular sheared ends, not repeated exact rectangular cuts; folded return's end follows same original sheet.
 fr=t/TOTAL
 l=-91+1.4*math.sin(fr*PI)+1.9*math.exp(-((fr-.105)/.10)**2)+.55*math.sin(35*fr)
 r=91-3.0*math.exp(-((fr-.04)/.15)**2)+1.2*math.sin(fr*9.5)-.7*math.sin(fr*27)
 x=l+(r-l)*s
 left=sm((.18-s)/.18);right=sm((s-.79)/.21)
 twist=.054*left-.040*right 
 zz=z+18.;c=math.cos(twist);sn=math.sin(twist);y0=y-.375
 y1=y0*c+zz*sn+.375+3.65*left+2.1*right
 z1=zz*c-y0*sn-18.
 # local pressed subtle ridge in manufactured face, physically deformed; negative removes this and the curled lip.
 if not negative and t<34:
  xt=(s-.59)/.18;zc=z+5.2+2.5*xt
  env=max(0,1-xt*xt)**2
  ridge=math.exp(-.5*(zc/1.6)**2)
  y1+=1.35*env*ridge
 return np.array([x,y1,z1])
def point(s,t,side,negative=False):
 dt=1e-4;ds=1e-5
 p=surface(s,t,negative)
 ds0=surface(min(1,s+ds),t,negative)-surface(max(0,s-ds),t,negative)
 dt0=surface(s,min(TOTAL,t+dt),negative)-surface(s,max(0,t-dt),negative)
 n=np.cross(ds0,dt0);n/=np.linalg.norm(n)
 return p+side*th*n,n
# Two actual independent skin charts in one atlas, each proportional to physical 182 mm by 62 mm.
def uv(s,t,side):return (.035+.93*s,(.12 if side==1 else .57)+.305*t/TOTAL)
def make(n,counts,neg=False):
 S=np.unique(np.hstack([np.linspace(0,1,n+1),[.18,.41,.5,.59,.68,.77,.79]]));T=[]
 # Include crease station around nominal center t18.8 and all real bends.
 for i,ni in enumerate(counts):
  T.extend(np.linspace(segments[i],segments[i+1],ni+1)[:-1])
 T.append(TOTAL);T=np.unique(np.hstack([T,[15.8,17.4,18.8,20.3,21.8]]))
 # Upper and bottom form as independent surfaces with physical thickness, and four real closed machined edges.
 q=Body();points={k:np.array([[point(s,t,k,neg)[0] for t in T] for s in S])for k in(-1,1)}
 for k in(-1,1):
  for i in range(len(S)-1):
   for j in range(len(T)-1):
    C=[points[k][i,j],points[k][i+1,j],points[k][i+1,j+1],points[k][i,j+1]]
    u=[uv(S[i],T[j],k),uv(S[i+1],T[j],k),uv(S[i+1],T[j+1],k),uv(S[i],T[j+1],k)]
    _,n0=point((S[i]+S[i+1])/2,(T[j]+T[j+1])/2,k,neg)
    q.quad(C,u,n0*k,'outer_skin' if k==-1 else 'inner_skin')
 # edge UVs use nondegenerate narrow physically separate charts.
 for i0,sgn in [(0,-1),(len(S)-1,1)]:
  for j in range(len(T)-1):
   v0=.035+.93*T[j]/TOTAL;v1=.035+.93*T[j+1]/TOTAL;off=.04 if i0==0 else .47
   A=points[-1][i0,j];B=points[-1][i0,j+1];C=points[1][i0,j+1];E=points[1][i0,j]
   q.quad([A,B,C,E],[(v0,off),(v1,off),(v1,off+.009),(v0,off+.009)],np.array([sgn,0,0]),'sheared_end')
 for j0,sgn in [(0,-1),(len(T)-1,1)]:
  for i in range(len(S)-1):
   s=(S[i]+S[i+1])/2;t=T[j0];offset=.505 if j0==0 else .925;v0=.035+.93*S[i];v1=.035+.93*S[i+1]
   n0=(surface(s,min(TOTAL,t+.01),neg)-surface(s,max(0,t-.01),neg))*sgn
   A=points[-1][i,j0];B=points[-1][i+1,j0];C=points[1][i+1,j0];E=points[1][i,j0]
   q.quad([A,B,C,E],[(v0,offset),(v1,offset),(v1,offset+.009),(v0,offset+.009)],n0,'real_thickness_edge')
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
  out.write('# Original Kellswick folded decorative trim offcut, physically closed thin sheet, actual split normals, +Y up metres.\n');fmt=lambda a:' '.join('%.9f'%x for x in a)
  for v in verts:out.write('v '+fmt(v)+'\n')
  for u in tex:out.write('vt '+fmt(u)+'\n')
  for n in ns:out.write('vn '+fmt(n)+'\n')
  for (f,uv),nrow in zip(q.f,face_ns):out.write('f '+' '.join(f'{a+1}/{b+1}/{n+1}'for a,b,n in zip(f,uv,nrow))+'\n')
 oriented=Counter((a,b)for rr in faces for a,b in zip(rr,np.roll(rr,-1)));defects=[(a,b,count,oriented[b,a])for (a,b),count in oriented.items()if count!=1 or oriented[b,a]!=1];assert not defects,(len(defects),defects[:4]);uv0=tex[np.array([u for v,u in q.f])];z=(uv0[:,1,0]-uv0[:,0,0])*(uv0[:,2,1]-uv0[:,0,1])-(uv0[:,1,1]-uv0[:,0,1])*(uv0[:,2,0]-uv0[:,0,0]);assert np.linalg.norm(cross,axis=1).min()>2e-13 and np.abs(z).min()>1e-12
 return {'verts':len(verts),'triangles':len(faces),'solid_bounds_m':[verts.min(axis=0).tolist(),verts.max(axis=0).tolist()],'min_triangle_area_m2':float(np.linalg.norm(cross,axis=1).min()/2),'min_abs_UV_area':float(np.abs(z).min()/2),'outward_manifold_directed_edges':len(oriented),'outward_volume_m3':float(np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6),'submeshes':dict(Counter(q.tags)),'actual_source_normal_corners_split':split_corners,'normal_count':len(ns),'three_contact_stations_m':[[-.035,0,-.016],[.025,0,-.018],[-.026,0,.002]],'geometry_file':name}

if __name__=='__main__':
 out={}
 for k,n,counts,neg in [('Near',32,[16,8,6,14,5],False),('Far',15,[9,4,4,7,3],False),('OpenFoldControl',32,[16,8,6,14,5],True),('FarOpenFoldControl',15,[9,4,4,7,3],True)]:
  q=make(n,counts,neg);out[k]=output(q,D/'meshes'if not neg else P/'proof','SM_URB_Kellswick_'+k+'.obj');print(k,out[k]['triangles'],out[k]['solid_bounds_m'],flush=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
