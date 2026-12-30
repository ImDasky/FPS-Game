"""Original Eldermere broken cast tactile paving corner; actual modeled raised domes with one surviving truncated dome found at broken edge, authentic existing source height field. Fictional inert environment art, nonfunctional fragment, no installation or gameplay design specs."""
from pathlib import Path
import numpy as np,math,json,hashlib,os,io,zipfile,collections
from PIL import Image
P=Path(__file__).resolve().parents[1];pins=json.load(open(P/'author/source-pins.json'));hpin=pins['height_source'];archive=Path(os.environ['ELDERMERE_HEIGHT_ARCHIVE']);assert archive.stat().st_size==hpin['archive_bytes']and hashlib.file_digest(open(archive,'rb'),'sha256').hexdigest()==hpin['archive_sha256'];zf=zipfile.ZipFile(archive);b=zf.read(hpin['exact_member']);assert len(b)==hpin['bytes']and hashlib.sha256(b).hexdigest()==hpin['sha256'];H=np.array(Image.open(io.BytesIO(b)),dtype=float);assert H.shape==(2048,2048)
# Meter-scaled actual source sample of Concrete040 height. Art scale 5mm full normalized image range, not supplier calibrated physical guarantee.
def photo(x,z,shift=(0.,0.)):
 u=(.31+x/1.4+shift[0])%1;v=(.24+z/1.4+shift[1])%1;xx=u*(H.shape[1]-1);yy=v*(H.shape[0]-1);i,j=int(xx),int(yy);a,b=xx-i,yy-j;hh=(1-a)*(1-b)*H[j,i]+a*(1-b)*H[j,i+1]+(1-a)*b*H[j+1,i]+a*b*H[j+1,i+1];return np.clip((hh/65535-.622)*.005,-.0018,.0010)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
# The partially broken part was originally one molded paver; six original positions, one surviving edge cuts through a real molded dome.
centers=[(-.054,-.031),(.0,-.031),(.054,-.031),(-.054,.025),(0,.025),(.054,.025)]
knots=np.linspace(0,1,17);left=np.array([-.083,-.083,-.083,-.083,-.083,-.083,-.083,-.082,-.081,-.075,-.074,-.069,-.070,-.065,-.067,-.059,-.057]);right=np.array([.084,.083,.079,.074,.069,.071,.065,.063,.060,.055,.054,.050,.046,.039,.041,.035,.029])
# Uneven true break outline. Two boundaries remain original manufactured corners; the others retain lower snapped facets.
def plane(u,v):
 l,r=np.interp(v,knots,left),np.interp(v,knots,right);x=l+(r-l)*u;z=-.070+v*(.141-.012*max(0.,(u-.55)/.45)+.0035*max(0,1-abs((u-.26)/.14)))
 return x,z

def dome(x,z):
 height=0.
 for i,(cx,cz)in enumerate(centers):
  r=math.hypot(x-cx,z-cz);h=.0059-.00028*(i%3);profile=(1.-smooth((r-.0068)/.0079))*h
  # Local worn small crown chip on one actually modeled dome, separate from the break boundary.
  if i==2:profile-=min(profile,.0017*max(0.,1-math.hypot(x-cx-.004,z-cz+.002)/.0045))
  height=max(height,profile)
 return height

def point(u,v,layer,edge=False):
 x,z=plane(u,v);yy=.035*(1-layer);height=dome(x,z)
 # Ground-bearing cast bottom kept true plane; actual top fine relief tied to original material height and source positions.
 yy+=(1-layer)*(height+photo(x,z));
 # Remove slight physical edge arris and put variable chipped depth profile only into actual broken shell.
 # Outer shape uses actual registered source height in layer-specific shallow fracture marks, not arbitrary color bumps.
 e=min(u,1-u,v,1-v);bevel=.00085*(1-min(1.,e*38));
 if layer<.01:
  x+=(1 if u<.5 else -1)*bevel*(1-min(1,min(u,1-u)*20));z+=(1 if v<.5 else -1)*bevel*(1-min(1,min(v,1-v)*20));yy-=bevel*.55
 if edge and .01<layer<.99:
  grain=photo(x,z,(.17*layer,.14))/.0009;spall=.0016*grain*math.sin(math.pi*layer)+.0011*math.sin(math.pi*layer)*max(0.,1-abs((v-.64)/.18))
  if u<.001:x+=spall*(.25 if v<.48 else 1.)
  if u>.999:x-=spall
  if v>.999:z-=spall
  if v<.001:z+=spall*.28
 return np.array([x,max(0.,yy),z])

def UV(role,x,z,u,v):
 return (.025+.27*u if role==0 else .365+.27*u if role==1 else .705+.27*u,v)

def make(name,n,m):
 V=[];F=[];T=[];roles=[]
 def i(q,j,k):return q*(m+1)*(n+1)+j*(n+1)+k
 for side in (0,1):
  for j in range(m+1):
   for k in range(n+1):V.append(point(k/n,j/m,side))
 def add(q,uv,role,d):
  x,y,z=[V[k]for k in q];cp=np.cross(y-x,z-x)
  if np.dot(cp,d)<0:q=(q[0],q[2],q[1]);uv=(uv[0],uv[2],uv[1])
  F.append(q);T.append(uv);roles.append(role)
 def quad(q,uv,r,d):add(q[:3],uv[:3],r,d);add((q[0],q[2],q[3]),(uv[0],uv[2],uv[3]),r,d)
 for side in (0,1):
  for j in range(m):
   for k in range(n):
    q=(i(side,j,k),i(side,j,k+1),i(side,j+1,k+1),i(side,j+1,k));uv=tuple(UV(side,0,0,a/n,b/m)for a,b in [(k,j),(k+1,j),(k+1,j+1),(k,j+1)]);quad(q,uv,side,np.array([0,1 if side==0 else -1,0]))
 per=[(0,k)for k in range(n)]+[(j,n)for j in range(m)]+[(m,k)for k in range(n,0,-1)]+[(j,0)for j in range(m,0,-1)];z0=[i(0,j,k)for j,k in per];levels=[0,.18,.58,.84,1.];rings=[z0]
 for layer in levels[1:-1]:
  ids=[]
  for j,k in per:ids.append(len(V));V.append(point(k/n,j/m,layer,True))
  rings.append(ids)
 rings.append([i(1,j,k)for j,k in per]);N=len(per)
 for li in range(len(levels)-1):
  for a,(j,k)in enumerate(per):
   b=(a+1)%N;J,K=per[b];d=np.array([0,0,-1 if j==0 else 1])if j==J else np.array([1 if k==n else-1,0,0]);q=(rings[li][a],rings[li][b],rings[li+1][b],rings[li+1][a]);tex=tuple(UV(2,0,0,x,z)for x,z in [(a/N,levels[li]),((a+1)/N,levels[li]),((a+1)/N,levels[li+1]),(a/N,levels[li+1])]);quad(q,tex,2,d)
 vv=np.array(V);ff=np.array(F);nn=np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]);area=np.linalg.norm(nn,axis=1)/2;assert area.min()>1e-10
 edges=collections.Counter();ori=collections.Counter()
 for f in F:
  for a,b in zip(f,(f[1],f[2],f[0])):
   q=min(a,b),max(a,b);edges[q]+=1;ori[q]+=1 if a<b else -1
 assert all(c==2 for c in edges.values())and not any(ori.values());vol=np.einsum('ij,ij->i',vv[ff[:,0]],np.cross(vv[ff[:,1]],vv[ff[:,2]])).sum()/6;assert vol>0
 nnmap={}
 for a,f in enumerate(F):
  for x in f:nnmap.setdefault((roles[a],x),np.zeros(3));nnmap[(roles[a],x)]+=nn[a]
 norms=[];ids={}
 for k,q in nnmap.items():norms.append(q/np.linalg.norm(q));ids[k]=len(norms)
 uvs={};trip=[]
 for tex in T:
  q=[]
  for k in tex:
   if k not in uvs:uvs[k]=len(uvs)+1
   q.append(uvs[k])
  trip.append(q)
 out=P/'production/meshes'/f'SM_URB_Eldermere_{name}.obj';s=['# Eldermere original inert modeled tactile concrete fragment; actual licensed source height.','o Eldermere_'+name]+['v %.8f %.8f %.8f'%tuple(a)for a in vv]+['vn %.7f %.7f %.7f'%tuple(a)for a in norms]+['vt %.7f %.7f'%a for a in uvs]+['s 1']
 for i,(f,u)in enumerate(zip(F,trip)):s.append('f '+' '.join(f'{x+1}/{y}/{ids[(roles[i],x)]}'for x,y in zip(f,u)))
 out.write_text('\n'.join(s)+'\n');relief=np.array([photo(*plane(k/n,j/m))for j in range(m+1)for k in range(n+1)]);return {'triangles':len(F),'vertices':len(V),'closed_edges':len(edges),'solid_material_volume_m3_visual_only':float(vol),'world_bbox_m':[vv.min(0).tolist(),vv.max(0).tolist()],'actual_registered_height_mm':[float(relief.min()*1000),float(relief.max()*1000)],'actual_source_height_rms_mm':float(np.std(relief)*1000),'contact_vertex_count_0_075_mm':int(np.sum(vv[:,1]<.000075)),'role_triangles':dict(collections.Counter(roles)),'min_triangle_area_m2':float(area.min()),'mesh_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'mesh_bytes':out.stat().st_size,'grid':[n+1,m+1]}
r={name:make(name,n,m)for name,n,m in [('Near',48,40),('Far',28,24)]};(P/'proof/source-geometry.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
