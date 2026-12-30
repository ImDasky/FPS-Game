"""Original detached thin resurfacing spall, nonfunctional passive clutter. Actual exact prior Concrete040 16-bit source provides local physical relief; authored distinct torn slab silhouette and layer thickness, true closed mesh. No new texture."""
from pathlib import Path
import numpy as np,math,json,hashlib,zipfile,io,os,collections
from PIL import Image
P=Path(__file__).resolve().parents[1];s=json.load(open(P/'author/source-pins.json'));h=s['height_source'];sha=lambda b:hashlib.sha256(b).hexdigest();
if os.environ.get('SPALL_HEIGHT_SOURCE'):
 b=Path(os.environ['SPALL_HEIGHT_SOURCE']).read_bytes()
else:
 arch=Path(os.environ['SPALL_HEIGHT_ARCHIVE']);assert arch.stat().st_size==h['archive_bytes']and hashlib.file_digest(open(arch,'rb'),'sha256').hexdigest()==h['archive_sha256']
 with zipfile.ZipFile(arch)as f:b=f.read(h['exact_member'])
assert len(b)==h['bytes']and sha(b)==h['sha256'];H=np.array(Image.open(io.BytesIO(b)),dtype=float);assert H.shape==(2048,2048)and H.max()>255
# Same real texture period as existing canonical cast material. True sampled micro relief, no random noise.
period=1.4;u0,v0=.443,.287
def uv(x,z):return u0+x/period,v0+z/period
def scan(x,z):
 u,v=uv(x,z);X=(u%1)*(H.shape[1]-1);Y=(v%1)*(H.shape[0]-1);i,j=int(X),int(Y);dx,dy=X-i,Y-j
 n=(1-dx)*(1-dy)*H[j,i]+dx*(1-dy)*H[j,i+1]+(1-dx)*dy*H[j+1,i]+dx*dy*H[j+1,i+1]
 return np.clip((n/65535.-.60)*.005,-.0018,.0012)
# Thin tapered broken repair veneer with straight surviving screed edge and an irregular wedge/cutback boundary. Original silhouette authored in meters.
knots=np.linspace(0,1,7);left=np.array([-.064,-.064,-.064,-.060,-.058,-.043,-.017]);right=np.array([.047,.066,.063,.058,.048,.033,.012])
def p2(u,v):
 l,r=np.interp(v,knots,left),np.interp(v,knots,right);return l+(r-l)*u,-.041+v*.090-.008*v*max(0.,u-.68)
def point(u,v,layer):
 x,z=p2(u,v);returned=x,z
 # Actual broad wedge surface remains intact while friable feather edge tapers. Physically model separate shallow top chip/beveled boundary layer.
 ytop=.013+.004*u+.0025*math.sin(math.pi*v)+.0018*(1-v)+scan(x,z)
 chip=.0032*max(0.,1-abs(v-.72)/.22)*max(0.,1-u/.16);ytop-=chip
 e=min(u,1-u,v,1-v);edge=max(0.,1-e*16)
 if layer==0:
  bevel=.0007*edge; x+=bevel*(1 if u<.5 else -1)*(u==0 or u==1);z+=bevel*(1 if v<.5 else -1)*(v==0 or v==1);y=ytop-bevel*.5
 elif layer==1:y=0.
 else:
  # Narrow upper ledge over a split rough substrate; real side cross section, driven by same physical source relief.
  offset=(.0010 if u>.5 else .0007)*math.sin(math.pi*layer)+scan(x,z)*math.sin(math.pi*layer)*.25
  if u==0:x+=offset
  if u==1:x-=offset
  if v==0:z+=offset*.75
  if v==1:z-=offset*.75
  y=ytop*(1-layer)
 return np.array([x,y,z])
def make(tier,n,m):
 V=[];F=[];T=[];roles=[]
 def idx(side,j,k):return side*(m+1)*(n+1)+j*(n+1)+k
 for side in [0,1]:
  for j in range(m+1):
   for k in range(n+1):V.append(point(k/n,j/m,side))
 def add(q,t,role,target):
  a,b,c=[V[i]for i in q];cp=np.cross(b-a,c-a)
  if np.dot(cp,target)<0:q=(q[0],q[2],q[1]);t=(t[0],t[2],t[1])
  F.append(q);T.append(t);roles.append(role)
 def quad(q,t,r,d):add(q[:3],t[:3],r,d);add((q[0],q[2],q[3]),(t[0],t[2],t[3]),r,d)
 for side in [0,1]:
  for j in range(m):
   for k in range(n):
    q=(idx(side,j,k),idx(side,j,k+1),idx(side,j+1,k+1),idx(side,j+1,k));tex=tuple(uv(*V[i][[0,2]])for i in q);quad(q,tex,side,np.array([0,1 if not side else -1,0]))
 per=[(0,k)for k in range(n)]+[(j,n)for j in range(m)]+[(m,k)for k in range(n,0,-1)]+[(j,0)for j in range(m,0,-1)]
 levels=[0.,.18,.57,.84,1.];rings=[[idx(0,j,k)for j,k in per]]
 for l in levels[1:-1]:
  a=[]
  for j,k in per:a.append(len(V));V.append(point(k/n,j/m,l))
  rings.append(a)
 rings.append([idx(1,j,k)for j,k in per]);N=len(per);pr=np.array([V[i]for i in rings[0]])[:,[0,2]];length=np.r_[0,np.cumsum(np.linalg.norm(np.roll(pr,-1,axis=0)-pr,axis=1))]
 for l in range(len(levels)-1):
  for a,(j,k)in enumerate(per):
   b=(a+1)%N;J,K=per[b];d=np.array([0,0,-1 if j==0 else 1])if j==J else np.array([1 if k==n else -1,0,0]);q=(rings[l][a],rings[l][b],rings[l+1][b],rings[l+1][a]);t=tuple((.157+length[ii]/period,.731+V[q_i][1]/period)for ii,q_i in zip([a,a+1,a+1,a],q));quad(q,t,2,d)
 v=np.array(V);f=np.array(F);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);areas=np.linalg.norm(nn,axis=1)*.5;assert areas.min()>1e-10
 edges=collections.Counter();ori=collections.Counter()
 for tri in f:
  for a,b in zip(tri,np.roll(tri,-1)):
   e=(min(a,b),max(a,b));edges[e]+=1;ori[e]+=1 if a<b else -1
 assert all(x==2 for x in edges.values())and not any(ori.values());vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6;assert vol>0
 ta=np.array(T);uvareas=abs((ta[:,1,0]-ta[:,0,0])*(ta[:,2,1]-ta[:,0,1])-(ta[:,2,0]-ta[:,0,0])*(ta[:,1,1]-ta[:,0,1]))*.5;assert uvareas.min()>1e-12
 norms={};NI={};uvs={};trips=[]
 for i,tri in enumerate(f):
  for k in tri:norms.setdefault((roles[i],k),np.zeros(3));norms[(roles[i],k)]+=nn[i]
 norm=[]
 for k,n0 in norms.items():norm.append(n0/np.linalg.norm(n0));NI[k]=len(norm)
 for t in T:
  ids=[]
  for x in t:
   if x not in uvs:uvs[x]=len(uvs)+1
   ids.append(uvs[x])
  trips.append(ids)
 q=P/'production/meshes'/('SM_URB_Halecliff_'+tier+'.obj');lines=['# Original inert thin broken resurfacing spall, actual registered source relief; Y up.','o SM_URB_Halecliff_'+tier]+['v %.7f %.7f %.7f'%tuple(x)for x in v]+['vn %.7f %.7f %.7f'%tuple(x)for x in norm]+['vt %.8f %.8f'%x for x in uvs]+['s 1']
 for i,tri in enumerate(f):lines.append('f '+' '.join(f'{k+1}/{j}/{NI[(roles[i],k)]}'for k,j in zip(tri,trips[i])))
 q.write_text('\n'.join(lines)+'\n');top=v[:(m+1)*(n+1)];field=np.array([scan(x,z)for x,z in top[:,[0,2]]]);return {'mesh_file':q.name,'mesh_sha256':sha(q.read_bytes()),'triangles':len(f),'vertices':len(v),'closed_oriented_edge_count':len(edges),'actual_min_area_m2':float(areas.min()),'actual_min_UV_area':float(uvareas.min()),'actual_closed_volume_m3':float(vol),'actual_bounds_m':[v.min(0).tolist(),v.max(0).tolist()],'actual_grade_foot_vertex_count':int((abs(v[:,1])<=.000075).sum()),'actual_source_relief_sample_range_mm':[float(field.min()*1000),float(field.max()*1000)],'top_grid':[n+1,m+1]}
out={t:make(t,n,m)for t,n,m in [('Near',16,12),('Far',8,6)]};(P/'proof/authored-geometry.json').write_text(json.dumps(out,indent=2)+'\n');print([(t,x['triangles'],x['actual_bounds_m'])for t,x in out.items()])
