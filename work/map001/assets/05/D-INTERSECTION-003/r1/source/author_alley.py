from pathlib import Path
from bake_metric_charts import add_charts
import sys,json,struct,hashlib,math
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from PIL import Image
base,out=map(Path,sys.argv[1:3]);height=Path(sys.argv[3])if len(sys.argv)>3 else None;out.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={'D-ROAD-001':['a4320230e323d5580c97fc4167abca3a55bd941282fc0f79c97b864aa2b2e98c','7532b0021cd550c4bd0a33b5c48a186ce62def0fc7c45edf245a9330195ffcf6'],'D-CURB-001':['90b63bee409d679dc0d2730d2d004ef04f9820d6a22785b297a5ec9495a3c23d','6e24ed9f51ead7c26187c18f67013d031be60261a2c8a11cd4d1d2b490f0cd4a'],'D-SIDEWALK-001':['412bb670a4c22031628e0ada59b80142c8d0cfca89e2319d23be06cf88eb6e66','b910a0ce5a396cbe7cde9d10caa74a661e115c63825852fb8f23ca10a838ab75']}
def read_glb(f):
 b=f.read_bytes();l=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+l]);data=b[28+l:]
 def ax(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dims={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  assert not v.get('byteStride');return np.frombuffer(data,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],a['count']*dims,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,dims).copy()
 return [[({k:ax(n)for k,n in p['attributes'].items()},ax(p['indices']).reshape(-1,3)) for p in m['primitives']]for m in j['meshes']]
def stock(id,t):
 f=base/id/'production'/(id+'-'+t+'.glb');assert sha(f.read_bytes())==pins[id][int(t=='Far')];return read_glb(f)[0]
def output(f,objects):
 j={'asset':{'version':'2.0','generator':'Original Wrenwick Alley | Map001 source'},'buffers':[{}],'bufferViews':[],'accessors':[],'nodes':[],'meshes':[],'scenes':[{'nodes':[]}],'scene':0,'materials':[]};raw=bytearray();ids={}
 def acc(A,ix):
  a=np.ascontiguousarray(A,dtype='<u4' if ix else '<f4');d=1 if a.ndim==1 else a.shape[1];o=len(raw);raw.extend(a.tobytes());raw.extend(b'\0'*((-len(raw))%4));v=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteLength':a.nbytes,'byteOffset':o,'target':34963 if ix else 34962});entry={'bufferView':v,'componentType':5125 if ix else 5126,'count':len(a),'type':{1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[d]}
  if d==3:entry.update(min=a.min(0).astype(float).tolist(),max=a.max(0).astype(float).tolist())
  i=len(j['accessors']);j['accessors'].append(entry);return i
 for name,parts in objects:
  idx=len(j['nodes']);j['nodes'].append({'name':name,'mesh':idx});j['scenes'][0]['nodes'].append(idx);surf=[]
  for role,a,tr in parts:
   if role not in ids:ids[role]=len(j['materials']);j['materials'].append({'name':role,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.87}})
   assert np.min(tr)>=0 and np.max(tr)<len(a['POSITION']);surf.append({'attributes':{k:acc(v,False)for k,v in a.items()},'indices':acc(np.asarray(tr).ravel(),True),'material':ids[role]})
  j['meshes'].append({'name':name,'primitives':surf})
 j['buffers'][0]['byteLength']=len(raw);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);f.write_bytes(struct.pack('<III',0x46546c67,2,28+len(js)+len(raw))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
 return {'sha256':sha(f.read_bytes()),'bytes':f.stat().st_size,'roles':{name:sum(len(t)for _,_,t in parts)for name,parts in objects}}
def framed(v,u,tr):
 v=np.array(v,float);u=np.array(u,float);tr=np.array(tr,int);pp=v[tr];e1,e2=pp[:,1]-pp[:,0],pp[:,2]-pp[:,0];a=np.cross(e1,e2);assert np.all(np.linalg.norm(a,axis=1)>1e-10);no=np.zeros_like(v)
 for k in range(3):np.add.at(no,tr[:,k],a)
 no/=np.maximum(np.linalg.norm(no,axis=1),1.e-14)[:,None];tan=np.tile([1.,0,0],(len(v),1));tan-=no*np.sum(tan*no,axis=1)[:,None];bad=np.linalg.norm(tan,axis=1)<1e-8;tan[bad]=[0,0,1];tan/=np.maximum(np.linalg.norm(tan,axis=1),1e-14)[:,None];return {'POSITION':v,'NORMAL':no,'TEXCOORD_0':u,'TANGENT':np.column_stack((tan,np.ones(len(v))))},tr
def merge(frag):
 return ({k:np.concatenate([a[k]for a,_ in frag])for k in frag[0][0]},np.concatenate([t+o for (_,t),o in zip(frag,np.cumsum([0]+[len(a['POSITION'])for a,_ in frag[:-1]]))]))
"""Original Wrenwick Alley: 8m main street, distinct 4m narrow side road with genuine 1m flanks and actual physical splayed curb/sidewalk transitions. All collision-grade 0 road and .1m sidewalks."""
class Chain:
 def __init__(self,P,transition=True):
  self.P=np.asarray(P,float);self.E=np.diff(self.P,axis=0);self.spans=np.linalg.norm(self.E,axis=1);self.cut=np.r_[0,np.cumsum(self.spans)];u=self.E/self.spans[:,None];norm=np.column_stack((-u[:,1],u[:,0]));m=[norm[0]]
  for k in range(1,len(norm)):
   a=norm[k-1]+norm[k];m.append(a/np.dot(a,norm[k]))
  self.M=np.array(m+[norm[-1]]);self.transition=transition;self.length=self.cut[-1]
 def width(self,s):
  s=np.asarray(s,float)
  if not self.transition:return np.ones_like(s)
  t=np.clip(s/(2+np.sqrt(8)),0.,1.);return 2.-t*t*(3.-2*t)
 def xz(self,q,s):
  q,s=np.broadcast_arrays(np.asarray(q,float),np.asarray(s,float));physical=np.where(q<=.2,q,.2+(q-.2)*(self.width(s)-.2)/1.8);k=np.searchsorted(self.cut[1:-1],s,side='right');f=(s-self.cut[k])/self.spans[k]
  return self.P[k]+f[...,None]*self.E[k]+physical[...,None]*((1.-f[...,None])*self.M[k]+f[...,None]*self.M[k+1])
 def pose(self,x,y,s):
  XZ=self.xz(x,s);return np.column_stack((XZ[:,0],y,XZ[:,1]))
 def shape_role(self,a,ix,L,choices,counts):
  solids=[];breaks=[];n=0
  for k,count in enumerate(counts):
   ell=self.spans[k]/count
   for m in range(count):
    st=self.cut[k]+m*ell;breaks.append(st);pick=choices[n%len(choices)];n+=1
    pos=a['POSITION'];sel=(np.floor((-pos[ix][:,:,2].mean(1)+.000001)/L)==pick);used,re=np.unique(ix[sel],return_inverse=True);d={z:v[used].copy()for z,v in a.items()};x,y,z=d['POSITION'].astype(float).T;loc=np.clip(-z-pick*L,0,L)
    def ps(o):
     edge=.035;line=edge+(o-edge)*(ell-2*edge)/(L-2*edge);return st+np.where(o<edge,o,np.where(o>L-edge,ell-(L-o),line))
    ss=ps(loc);d['POSITION']=self.pose(x,y,ss)
    eps=1.e-5;dq=(self.pose(x+eps,y,ss)-self.pose(x-eps,y,ss))/(2*eps);dz=-(self.pose(x,y,ps(loc+eps))-self.pose(x,y,ps(loc-eps)))/(2*eps);dy=np.zeros_like(dq);dy[:,1]=1;J=np.stack([dq,dy,dz],axis=-1);assert np.min(np.linalg.det(J))>.18
    nn=np.linalg.solve(np.swapaxes(J,1,2),d['NORMAL'].astype(float)[:,:,None])[:,:,0];nn/=np.maximum(np.linalg.norm(nn,axis=1),1.e-12)[:,None];tt=np.einsum('nij,nj->ni',J,d['TANGENT'][:,:3].astype(float));tt-=nn*np.sum(tt*nn,axis=1)[:,None];tt/=np.maximum(np.linalg.norm(tt,axis=1),1.e-12)[:,None];d['NORMAL']=nn;d['TANGENT']=np.column_stack((tt,d['TANGENT'][:,3]));solids.append((d,re.reshape(-1,3)))
  breaks.append(self.length);return merge(solids),breaks
 def recess(self,stock,st,q0,q1,half,base_y,cast=False):
  # Derive rounded hewn mortar crown below actual surrounding source stone rather than constant top that protrudes through a rounded curb.
  A,T=stock;tri=A['POSITION'][T];P=tri[:,:,[0,2]];u=P[:,1]-P[:,0];v=P[:,2]-P[:,0];det=u[:,0]*v[:,1]-u[:,1]*v[:,0];good=abs(det)>1.e-10;tri,P,u,v,det=tri[good],P[good],u[good],v[good],det[good]
  def actual(q,s):
   p=self.xz(np.clip(q,q0+.0003,q1-.0003),np.clip(s,.013,self.length-.013));h=p-P[:,0];aa=(h[:,0]*v[:,1]-h[:,1]*v[:,0])/det;bb=(u[:,0]*h[:,1]-u[:,1]*h[:,0])/det;sel=(aa>=-1.e-6)&(bb>=-1.e-6)&(aa+bb<=1.000001);assert sel.any(),(q,s)
   y=tri[:,0,1]+(tri[:,1,1]-tri[:,0,1])*aa+(tri[:,2,1]-tri[:,0,1])*bb;return float(max(y[sel]))
  levels=[q0,q1] if cast else [0.,.002,.008,.016,.028,.075,.14,.2];stations=np.unique(np.clip([st-half,st,st+half],0,self.length));V=[];U=[];T=[]
  def yp(q):return min(actual(q,st-.013),actual(q,st+.013))-.006
  def face(poly,reverse=False):
   n=len(V);pos=[self.pose(np.array([q]),np.array([y]),np.array([s]))[0]for q,y,s in poly];V.extend(pos);U.extend([[0,0],[1,0],[1,1],[0,1]]);T.extend([(n,n+2,n+1),(n,n+3,n+2)]if reverse else[(n,n+1,n+2),(n,n+2,n+3)])
  for a,b in zip(stations,stations[1:]):
   for q,Q in zip(levels,levels[1:]):
    face([(q,yp(q),a),(Q,yp(Q),a),(Q,yp(Q),b),(q,yp(q),b)])
    face([(q,base_y,a),(Q,base_y,a),(Q,base_y,b),(q,base_y,b)],True)
   face([(q0,base_y,a),(q0,base_y,b),(q0,yp(q0),b),(q0,yp(q0),a)],True);face([(q1,base_y,a),(q1,base_y,b),(q1,yp(q1),b),(q1,yp(q1),a)])
  a,b=stations[0],stations[-1]
  for q,Q in zip(levels,levels[1:]):
   face([(q,base_y,a),(Q,base_y,a),(Q,yp(Q),a),(q,yp(q),a)])
   face([(q,base_y,b),(Q,base_y,b),(Q,yp(Q),b),(q,yp(q),b)],True)
  return framed(V,U,T)
def side(chain,tier,counts1,counts2):
 result=[]
 for id,role,jrole,L,choices,counts,q0,q1,half,base_y,cast in [('D-CURB-001','Limestone','CurbJoint',1.,[0,3,1,2],counts1,0.,.2,.003,-.15,False),('D-SIDEWALK-001','CastSlab','WalkJoint',2.,[0,1],counts2,.2,2.,.0035,-.03,True)]:
  (a,ix)=stock(id,tier)[0];solid,breaks=chain.shape_role(a,ix,L,choices,counts);js=merge([chain.recess(solid,s,q0,q1,half,base_y,cast)for s in breaks]);result.append([(role,*solid),(jrole,*js)])
 return result
def mirror(parts):
 res=[]
 for role,a,tr in parts:
  b={k:v.copy()for k,v in a.items()};b['POSITION'][:,2]=-12-b['POSITION'][:,2];b['NORMAL'][:,2]*=-1;b['TANGENT'][:,2]*=-1;b['TANGENT'][:,3]*=-1;res.append((role,b,tr[:,[0,2,1]]))
 return res
def west(tier):
 res=[]
 for asset,m,n in [('D-CURB-001','Limestone','CurbJoint'),('D-SIDEWALK-001','CastSlab','WalkJoint')]:
  p=[]
  for index,(a,ix) in enumerate(stock(asset,tier)):
   parts=[]
   for k in [0,1,2]:
    d={s:v.copy()for s,v in a.items()};d['POSITION'][:,0]*=-1;d['POSITION'][:,2]=-4-d['POSITION'][:,2]-4*k;d['NORMAL'][:,0]*=-1;d['NORMAL'][:,2]*=-1;d['TANGENT'][:,0]*=-1;d['TANGENT'][:,2]*=-1;parts.append((d,ix))
   p.append(((m,n)[index],*merge(parts)))
  res.append(p)
 return res
def height_sampler():
 b=height.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()=='d54dd22898dad16420a280b9b991dbe7f2e34e08';im=np.asarray(Image.open(height)).astype(float)/65535;mean=im.mean()
 def h(x,z):
  X=(x*.4%1)*2048-.5;Y=(z*.4%1)*2048-.5;i=np.floor(X).astype(int);j=np.floor(Y).astype(int);u=X-i;v=Y-j;sample=(1-v)*((1-u)*im[j%2048,i%2048]+u*im[j%2048,(i+1)%2048])+v*((1-u)*im[(j+1)%2048,i%2048]+u*im[(j+1)%2048,(i+1)%2048]);return(sample-mean)*.005
 return h,sha(b)
def clip(poly,fun):
 p=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  da,db=fun(a),fun(b)
  if da<=1.e-9:p.append(a)
  if da<-1.e-9 and db>1.e-9 or da>1.e-9 and db<-1.e-9:
   f=da/(da-db);p.append((a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1])))
 return p
def road(tier,fixture=False):
 dx=.125 if tier=='Near'else .333333333;start=16. if fixture else 0.;stop=20. if fixture else 16.
 X=np.unique(np.round(np.r_[np.arange(start,stop+dx*.1,dx),start,stop,8 if not fixture else start,10 if not fixture else start, np.linspace(7.5,8.5,26)if not fixture and tier=='Near'else [start]],6))
 X=X[(X>=start)&(X<=stop)];Z=np.unique(np.round(np.r_[np.arange(-12,0+dx*.1,dx),[-12,-10,-8,-4,-2,0],np.linspace(-4.5,-3.5,26)if tier=='Near'else [0]],6))
 keys={};V=[];T=[]
 def vertex(p):
  q=tuple(np.round(np.array(p)*1.e7).astype(int))
  if q not in keys:keys[q]=len(V);V.append(p)
  return keys[q]
 for x0,x1 in zip(X,X[1:]):
  for z0,z1 in zip(Z,Z[1:]):
   poly=[(x0,z0),(x0,z1),(x1,z1),(x1,z0)]
   if fixture or x0>=8.-1.e-8:
    if x0>=10 or fixture:poly=clip(clip(poly,lambda p:p[1]+4),lambda p:-p[1]-8)
    else:poly=clip(clip(poly,lambda p:p[1]+(p[0]-8)+2),lambda p:-p[1]+(p[0]-8)-10)
   ix=[]
   for p in poly:
    n=vertex(p)
    if n not in ix:ix.append(n)
   for i in range(1,len(ix)-1):
    p=np.asarray([V[k]for k in [ix[0],ix[i],ix[i+1]]]);a=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[1,1]-p[0,1])*(p[2,0]-p[0,0])
    if a<-1.e-10:T.append((ix[0],ix[i],ix[i+1]))
 tri=np.array(T);ids,rem=np.unique(tri,return_inverse=True);v=np.asarray(V)[ids];tri=rem.reshape(-1,3);x,z=v.T
 if fixture:distance=np.minimum(x-16,20-x)
 else:distance=np.minimum(np.minimum(abs(z),abs(z+12)),abs(x-16))
 u=np.clip(distance/.2,0,1);Y=hv(x,z)*u*u*(3-2*u);a,t=framed(np.column_stack((x,Y,z)),np.column_stack((x*.4,z*.4)),tri);a['TANGENT'][:,3]=-1
 p=v[t];area=-.5*np.sum((p[:,1,0]-p[:,0,0])*(p[:,2,1]-p[:,0,1])-(p[:,1,1]-p[:,0,1])*(p[:,2,0]-p[:,0,0]));assert abs(area-(16 if fixture else 132))<1.e-5,area
 return [('Asphalt',a,t)],{'physical_plan_area_m2':float(area),'actual_photographed_y_range_m':[float(Y.min()),float(Y.max())]}
def physical_light_charts(objects):
 roles=[];chartreg={}
 for name,parts in objects:
  data=[]
  for role,a,f in parts:
   mesh=np.hstack([a[k]for k in ['POSITION','NORMAL','TEXCOORD_0','TANGENT']]);data.append([mesh,mesh,f])
  dst,info=add_charts(data);chartreg[name]=info;output_parts=[]
  for (role,_,_),(v,t)in zip(parts,dst):
   output_parts.append((role,{'POSITION':v[:,:3],'NORMAL':v[:,3:6],'TEXCOORD_0':v[:,6:8],'TANGENT':v[:,8:12],'TEXCOORD_1':v[:,12:14]},t))
  roles.append((name,output_parts))
 return roles,chartreg
hv,heightsha=height_sampler();north=Chain([[8,0],[8,-2],[10,-4],[16,-4]],True);receiver=Chain([[16,-4],[20,-4]],False)
reg={'id':'D-INTERSECTION-003','name':'Wrenwick Alley','scope':'Distinct narrow urban alley-to-street junction. Main road 8m standard over three 4m grid increments; 4m east alley plus two 1m walk flanks; matched actual 4m narrow continuation is a fixture, not extra inventory. Level main and branch at all ports. Rounded hewn curb and cast sidewalk physically fit splay, with actual authentic original Asphalt033 source height.','main_ports_xz':[[4,0],[4,-12]],'alley_port_xz':[16,-6],'alley_carriageway_m':4,'alley_flanks_m':1,'road_main_width_m':8,'true_north_curb_pins_xz':north.P.tolist(),'true_north_outer_width_sample_m':north.width(north.cut).tolist(),'source_original_mesh_sha':pins,'original_height_sha':heightsha,'tiers':{}}
for tier in ['Near','Far']:
 NR,NW=side(north,tier,[2,3,6],[1,2,3]);WR,WW=west(tier);A,ar=road(tier);objects=[('StreetAsphalt',A),('NorthCurb',NR),('NorthWalk',NW),('SouthCurb',mirror(NR)),('SouthWalk',mirror(NW)),('WestCurb',WR),('WestWalk',WW)]
 CR,CW=side(receiver,tier,[4],[2]);B,br=road(tier,True);fobjects=[('AlleyAsphalt',B),('AlleyNorthCurb',CR),('AlleyNorthWalk',CW),('AlleySouthCurb',mirror(CR)),('AlleySouthWalk',mirror(CW))]
 objects,c0=physical_light_charts(objects);fobjects,c1=physical_light_charts(fobjects);reg['tiers'][tier]={'primary':output(out/f'WrenwickAlley-{tier}.glb',objects),'matched_receiver':output(out/f'WrenwickMatchedAlleyFixture-{tier}.glb',fobjects),'physical_primary':ar,'physical_fixture':br,'primary_actual_metric_UV2_charts':c0,'fixture_actual_metric_UV2_charts':c1}
 print(tier,reg['tiers'][tier]['primary']['roles'],reg['tiers'][tier]['matched_receiver']['roles'])
(out/'Wrenwick-physical-register.json').write_text(json.dumps(reg,indent=2)+'\n')
