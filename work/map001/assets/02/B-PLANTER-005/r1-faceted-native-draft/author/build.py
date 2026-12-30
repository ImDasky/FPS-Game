"""Original tall rounded-octagonal mono-body passive cast concrete planter. True closed hollow shell, real beveled rim and interior floor; source-derived physical height from exact already licensed Concrete040 stock. Empty, no soil/vegetation or functional structural design."""
from pathlib import Path
import hashlib,json,math,zipfile,io,os,numpy as np,collections
from PIL import Image
P=Path(__file__).resolve().parents[1];pin=json.load(open(P/'author/source-pins.json'))['original_height_source'];sha=lambda b:hashlib.sha256(b).hexdigest()
if os.environ.get('PLANTER_HEIGHT_SOURCE'):raw=Path(os.environ['PLANTER_HEIGHT_SOURCE']).read_bytes()
else:
 f=Path(os.environ['PLANTER_HEIGHT_ARCHIVE']);assert f.stat().st_size==pin['archive_bytes']and hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()==pin['archive_sha256']
 with zipfile.ZipFile(f)as z:raw=z.read(pin['exact_member'])
assert len(raw)==pin['bytes']and sha(raw)==pin['sha256'];H=np.array(Image.open(io.BytesIO(raw)),dtype=float);assert H.shape==(2048,2048)and H.max()>255
aid='B-PLANTER-005';dest=P/'production/Map001/Props'/aid/'meshes';dest.mkdir(parents=True,exist_ok=True)
PERIOD=1.4
# Rounded regular eight-sided faceted casting, not a circle or square. Corner curvature is modeled.
def outline(corners,steps):
 v=np.array([(math.cos(math.tau*i/8+math.pi/8),math.sin(math.tau*i/8+math.pi/8))for i in range(8)]);q=[];trim=.14
 for i,b in enumerate(v):
  a=b+trim*(v[(i-1)%8]-b);c=b+trim*(v[(i+1)%8]-b);n=v[(i+1)%8]+trim*(b-v[(i+1)%8])
  for k in range(corners):
   t=k/corners;q.append((1-t)**2*a+2*(1-t)*t*b+t*t*c)
  for k in range(steps):q.append(c+(n-c)*k/steps)
 return np.array(q)
def scan(u,v):
 xx=(u%1)*(H.shape[1]-1);yy=(v%1)*(H.shape[0]-1);i,j=int(xx),int(yy);x,y=xx-i,yy-j
 a=(1-x)*(1-y)*H[j,i]+x*(1-y)*H[j,i+1]+(1-x)*y*H[j+1,i]+x*y*H[j+1,i+1]
 return np.clip((a/65535.-.60)*.0065,-.0017,.0011)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
outer=[(0.,.177),(.009,.188),(.024,.196),(.055,.199),(.145,.217),(.300,.239),(.420,.253),(.550,.270)]
rim=[(.560,.273),(.568,.271),(.575,.266),(.579,.257),(.579,.236),(.575,.226),(.568,.220),(.558,.218)]
inner=[(.540,.216),(.42,.199),(.300,.182),(.160,.161),(.080,.154),(.060,.149),(.058,.140)]
def subdiv(points,dy):
 out=[points[0]]
 for (y0,r0),(y1,r1)in zip(points,points[1:]):
  n=max(1,math.ceil(abs(y1-y0)/dy))
  for k in range(1,n+1):out.append((y0+(y1-y0)*k/n,r0+(r1-r0)*k/n))
 return out
def make(tier,source_relief=True,output=dest):
 q=outline(4 if tier=='Near'else 2,6 if tier=='Near'else 3);N=len(q);dd=.022 if tier=='Near'else .057;outer_rows=subdiv(outer,dd);inner_rows=subdiv([rim[-1]]+inner,dd)[1:];R=outer_rows+rim+inner_rows;labels=['outer']*len(outer_rows)+['rim']*len(rim)+['inner']*len(inner_rows)
 tang=np.roll(q,-1,axis=0)-np.roll(q,1,axis=0);normal=np.c_[tang[:,1],-tang[:,0]];normal/=np.linalg.norm(normal,axis=1)[:,None]
 D=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,axis=0)-q,axis=1))];u_outer=.177+D*.25/PERIOD;u_inner=.531+D*.20/PERIOD
 V=[];FF=[];TT=[];RR=[];sampled=[];ring=[]
 for (y,r),role in zip(R,labels):
  pts=[];h0=[]
  for j,v in enumerate(q):
   if role=='outer':
    uv=(u_outer[j],.231+y/PERIOD);fade=smooth(y/.045)*smooth((.550-y)/.045);amount=scan(*uv)*fade if source_relief else 0.;xz=v*r+normal[j]*amount
   elif role=='inner':
    uv=(u_inner[j],.071+y/PERIOD);fade=smooth((y-.058)/.05)*smooth((.558-y)/.05);amount=scan(*uv)*fade if source_relief else 0.;xz=v*r-normal[j]*amount
   else:amount=0.;xz=v*r
   pts.append(len(V));V.append(np.array([xz[0],y,xz[1]]));h0.append(amount)
  ring.append(pts);sampled.extend(h0)
 def f(a,b,c,uv,role):
  FF.append((a,b,c));TT.append(uv);RR.append(role)
 def uv_plan(idx,phase=(.39,.64)):
  return phase[0]+V[idx][0]/PERIOD,phase[1]+V[idx][2]/PERIOD
 for i in range(len(R)-1):
  lab='outer' if labels[i]=='outer'and labels[i+1]=='outer'else 'inner'if labels[i]=='inner'and labels[i+1]=='inner'else 'rim'
  for j in range(N):
   k=(j+1)%N;a,b,c,d=ring[i][j],ring[i][k],ring[i+1][k],ring[i+1][j]
   if lab=='rim':u=[uv_plan(idx)for idx in [a,b,c,d]]
   else:
    t0=u_outer if lab=='outer'else u_inner;v0=.231 if lab=='outer'else .071
    u=[(t0[j],v0+R[i][0]/PERIOD),(t0[j+1],v0+R[i][0]/PERIOD),(t0[j+1],v0+R[i+1][0]/PERIOD),(t0[j],v0+R[i+1][0]/PERIOD)]
   f(a,c,b,(u[0],u[2],u[1]),lab);f(a,d,c,(u[0],u[3],u[2]),lab)
 bottom=len(V);V.append(np.array([0.,0.,0.]));inside=len(V);V.append(np.array([0.,inner[-1][0],0.]))
 for j in range(N):
  k=(j+1)%N;a,b=ring[0][j],ring[0][k];c,d=ring[-1][j],ring[-1][k]
  f(bottom,a,b,tuple(uv_plan(i,(.13,.54))for i in [bottom,a,b]),'bottom')
  f(inside,d,c,tuple(uv_plan(i,(.67,.42))for i in [inside,d,c]),'inner_floor')
 v=np.array(V);F=np.array(FF);N0=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);area=np.linalg.norm(N0,axis=1)*.5;assert area.min()>1e-10
 ed=collections.Counter();ori=collections.Counter()
 for tri in F:
  for a,b in zip(tri,np.roll(tri,-1)):
   e=(min(a,b),max(a,b));ed[e]+=1;ori[e]+=1 if a<b else -1
 assert all(x==2 for x in ed.values())and not any(ori.values());volume=np.einsum('ij,ij->i',v[F[:,0]],np.cross(v[F[:,1]],v[F[:,2]])).sum()/6;assert volume>0
 T=np.array(TT);A=abs((T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1]))*.5;assert A.min()>1e-12,(tier,A.min())
 unit=N0/np.linalg.norm(N0,axis=1)[:,None];adj=collections.defaultdict(list)
 for i,f0 in enumerate(F):
  for j in f0:adj[j].append(i)
 normals={};uvs={};faces=[]
 for i,tri in enumerate(F):
  row=[]
  for j,uv in zip(tri,TT[i]):
   ns=unit[adj[j]];sm=ns[(ns@unit[i])>.78].sum(0);sm/=np.linalg.norm(sm);n=tuple(round(float(x),7)for x in sm);t=tuple(round(float(x),8)for x in uv)
   if n not in normals:normals[n]=len(normals)+1
   if t not in uvs:uvs[t]=len(uvs)+1
   row.append((j+1,uvs[t],normals[n]))
  faces.append(row)
 name=f'SM_URB_StonemereOctagonalPlanter_{tier}.obj';out=output/name;out.parent.mkdir(parents=True,exist_ok=True);lines=['# Original passive hollow cast-concrete visual planter, exact measured source height; no soil/planting-system or real construction claims.','o '+out.stem]+['v %.7f %.7f %.7f'%tuple(x)for x in v]+['vn %.7f %.7f %.7f'%x for x in normals]+['vt %.8f %.8f'%x for x in uvs]+['s 1']+['f '+' '.join('%d/%d/%d'%x for x in t)for t in faces]
 out.write_text('\n'.join(lines)+'\n');raw_v=np.array([list(map(float,x.split()[1:4]))for x in lines if x.startswith('v ')]);ser=np.einsum('ij,ij->i',raw_v[F[:,0]],np.cross(raw_v[F[:,1]],raw_v[F[:,2]])).sum()/6
 return {'mesh_file':out.name,'mesh_sha256':sha(out.read_bytes()),'mesh_bytes':out.stat().st_size,'triangles':len(F),'vertices':len(v),'closed_edges':len(ed),'serialized_volume_m3':float(ser),'author_volume_m3':float(volume),'actual_bounds_m':[raw_v.min(0).tolist(),raw_v.max(0).tolist()],'actual_min_UV_area':float(A.min()),'actual_min_triangle_area_m2':float(area.min()),'source_relief_sample_offset_mm':[float(min(sampled)*1000),float(max(sampled)*1000)],'source_relief_nonzero_vertices':int(sum(abs(x)>.00001 for x in sampled)),'actual_source_grade_vertices':int((abs(raw_v[:,1])<.0000001).sum()),'ring_count':len(R),'outline_samples':N}
results={t:make(t)for t in ['Near','Far']}
(P/'proof/authored-geometry.json').write_text(json.dumps({'asset_id':aid,'scope':'Original hollow monolithic tapered rounded-octagonal cast-concrete art object with actual source-height mesh displacement, no construction specifications or soil/plant assets.','tiers':results,'fixture_pivot_m':[1.65,.1,-.25],'actual_fixed_nominal_grade_m':0.},indent=2)+'\n')
if os.environ.get('PLANTER_CONTROL_OUTPUT'):
 o=Path(os.environ['PLANTER_CONTROL_OUTPUT']);o.mkdir(parents=True,exist_ok=True);c={t:make(t,False,o)for t in ['Near','Far']};(o/'authored-control-proof.json').write_text(json.dumps(c,indent=2)+'\n')
print([(t,q['triangles'],q['mesh_bytes'],q['source_relief_sample_offset_mm'])for t,q in results.items()])
