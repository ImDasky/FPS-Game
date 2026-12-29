"""Henshaw Cross | true level four-way, four splayed corners with sloping cast pedestrian landings. Godot metres, XZ footprint, +Y up. Geometry source: approved stock road/kerb/footway scan-derived meshes (actual conditional photos tracked in metadata). No strings or boxes stand in for a native production mesh. All four arms are physical; one instanced ENE corner avoids four identical downloads."""
from pathlib import Path
import sys,json,struct,hashlib,math
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from model_bonded_tactile import molded_tactile
TactileMeasurements={}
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
 j={'asset':{'version':'2.0','generator':'Original Henshaw Cross | Map001 source'},'buffers':[{}],'bufferViews':[],'accessors':[],'nodes':[],'meshes':[],'scenes':[{'nodes':[]}],'scene':0,'materials':[]};raw=bytearray();ids={}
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
P=np.array([[4.,8.],[4.,6.],[6.,4.],[8.,4.]])
E=np.diff(P,axis=0);spans=np.linalg.norm(E,axis=1);cut=np.r_[0,np.cumsum(spans)];u=E/spans[:,None];nu=np.column_stack((-u[:,1],u[:,0]));M=[nu[0]]
for k in range(1,len(nu)):
 m=nu[k-1]+nu[k];M.append(m/np.dot(m,nu[k]))
M=np.array(M+[nu[-1]])
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def corner(q,s):
 q,s=np.broadcast_arrays(np.asarray(q,float),np.asarray(s,float));k=np.searchsorted(cut[1:-1],s,side='right');f=(s-cut[k])/spans[k];return P[k]+f[...,None]*E[k]+q[...,None]*((1.-f[...,None])*M[k]+f[...,None]*M[k+1])
def lower(q,s):
 # Identical, compact flush pedestrian access at the centre of each skew nose, a gentle walk surface rather than a decorative 'ramp' texture. Only the local frontage is depressed.
 window=1.-smooth((np.abs(s-cut[-1]/2)-.44)/.66);original=-.096*window*(1.-smooth((q-.20)/1.42))
 # Do not drag the rounded street-facing arris below the adjoining asphalt whilst lowering the curb cut. Source curb original measured upper edge and linked cast slab remain independent.
 front=np.interp(q,[0,.001,.006,.015,.027,.20,2.],[.066,.076,.087,.095,.100,.100,.100]);return original+np.maximum(0,.005-(front+original))
def pose(q,Y,s):
 XZ=corner(q,s);return np.column_stack((XZ[:,0],Y+lower(q,s),XZ[:,1]))
def sample_order(mat,ix,k0,L,start,Ltarget):
 pos=mat['POSITION'];sel=(np.floor((-pos[ix][:,:,2].mean(1)+.000001)/L)==k0);used,remap=np.unique(ix[sel],return_inverse=True);a={k:v[used].copy()for k,v in mat.items()};x,y,z=a['POSITION'].astype(float).T;old=np.clip((-z-k0*L),0,L)
 def ps(oo): # End distance preserved, even when straight donor is trimmed in the middle of a panel.
  edge=.035;linear=edge+(oo-edge)*(Ltarget-2*edge)/(L-2*edge);return start+np.where(oo<edge,oo,np.where(oo>L-edge,Ltarget-(L-oo),linear))
 ss=ps(old);a['POSITION']=pose(x,y,ss)
 # Exact inverse-transpose normal and tangent adjustment for nonuniform width around the mitered polygon AND the true sloped landing.
 eps=1.e-5;dq=(pose(x+eps,y,ss)-pose(x-eps,y,ss))/(2*eps);dz=-(pose(x,y,ps(old+eps))-pose(x,y,ps(old-eps)))/(2*eps);dy=np.zeros_like(dq);dy[:,1]=1.;J=np.stack([dq,dy,dz],axis=-1);assert np.min(np.linalg.det(J))>.2
 nn=np.linalg.solve(np.swapaxes(J,1,2),a['NORMAL'].astype(float)[:,:,None])[:,:,0];nn/=np.maximum(np.linalg.norm(nn,axis=1),1.e-12)[:,None];tt=np.einsum('nij,nj->ni',J,a['TANGENT'][:,:3].astype(float));tt-=nn*np.sum(tt*nn,axis=1)[:,None];tt/=np.maximum(np.linalg.norm(tt,axis=1),1.e-12)[:,None];a['NORMAL']=nn;a['TANGENT']=np.column_stack((tt,a['TANGENT'][:,3]))
 return a,remap.reshape(-1,3)
def joint(q0,q1,s,half,y0,y1,actual_top=None,tier='Near'):
 # Closed, separate darker recessed joint wedge. Miter station included in each both-sided kink. Rear landings use the same real grade as the stone.
 samples=np.unique(np.clip([s-half,s,s+half],0,cut[-1]));V=[];U=[];T=[]
 def face(poly,reverse=False):
  n=len(V);v=[pose(np.array([q]),np.array([y]),np.array([d]))[0] for q,y,d in poly];V.extend(v);U.extend([[0,0],[1,0],[1,1],[0,1]]);T.extend([(n,n+2,n+1),(n,n+3,n+2)]if reverse else [(n,n+1,n+2),(n,n+2,n+3)])
 if actual_top is None:
  levels=[q0,q1]
  def profile(q,t):return y1
 else:
  levels=[0.,.001,.004,.008,.012,.018,.026,.045,.075,.12,.17,.19,.2]
  def profile(q,t):
   # Both actual source pieces, after their scan-derived shaping and corrected ramps, bound the mortar crown.
   # Existing intentionally recessed weathered joint remains physical, but its upper face no longer protrudes above the true curved stone nose.
   left=max(.013,s-.013);right=min(cut[-1]-.013,s+.013);qs=np.clip(q,.0002,.1998)
   z=min(actual_top(qs,left),actual_top(qs,right))-.006
   return z-lower(q,t)
  if tier=='Far':
   # Fit only true already-recessed physical target, not generic decimation. Choose the minimum necessary tested breakpoints to meet a 0.9mm surface-height envelope.
   scan=np.unique(np.r_[levels,np.linspace(0,.04,81),np.linspace(.04,.2,33)])
   desired=np.array([profile(q,s)+lower(q,s)for q in scan]);selected=[0,len(scan)-1]
   while True:
    selected.sort();e=np.abs(np.interp(scan,scan[selected],desired[selected])-desired);idx=int(e.argmax())
    if e[idx]<.0009:break
    assert idx not in selected;selected.append(idx)
   levels=scan[selected].tolist()
 for a,b in zip(samples,samples[1:]):
  for qa,qb in zip(levels,levels[1:]):
   face([(qa,profile(qa,a),a),(qb,profile(qb,a),a),(qb,profile(qb,b),b),(qa,profile(qa,b),b)])
   face([(qa,y0,a),(qb,y0,a),(qb,y0,b),(qa,y0,b)],True)
  face([(q0,y0,a),(q0,y0,b),(q0,profile(q0,b),b),(q0,profile(q0,a),a)],True)
  face([(q1,y0,a),(q1,y0,b),(q1,profile(q1,b),b),(q1,profile(q1,a),a)])
 a,b=samples[0],samples[-1]
 for qa,qb in zip(levels,levels[1:]):
  face([(qa,y0,a),(qb,y0,a),(qb,profile(qb,a),a),(qa,profile(qa,a),a)])
  face([(qa,y0,b),(qb,y0,b),(qb,profile(qb,b),b),(qa,profile(qa,b),b)],True)
 return framed(V,U,T)
def corner_mesh(tier):
 C=stock('D-CURB-001',tier)[0];S=stock('D-SIDEWALK-001',tier)[0];roles=[]
 for id,(a,ix),L,counts,choices,q0,q1,half,y0,y1,role,jrole in [
 ('HewnCurb',C,1.,[2,3,2],[0,3,1,2,0,3,1],0.,.2,.003,-.15,.093,'Limestone','CurbJoint'),
 ('CastLanding',S,2.,[1,2,1],[0,1,0,1],.2,2.,.0035,-.03,.092,'CastSlab','WalkJoint')]:
  solids=[];breaks=[];n=0
  for k,count in enumerate(counts):
   ell=spans[k]/count
   for m in range(count):
    st=cut[k]+m*ell;breaks.append(st);solids.append(sample_order(a,ix,choices[n],L,st,ell));n+=1
  breaks.append(cut[-1]);piece=merge(solids)
  measure=None
  if id=='HewnCurb':
   tri=piece[0]['POSITION'][piece[1]];uv=tri[:,:,[0,2]];a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0];det=a[:,0]*b[:,1]-a[:,1]*b[:,0];g=np.abs(det)>1.e-10;tri,uv,a,b,det=tri[g],uv[g],a[g],b[g],det[g]
   def measure(q,st):
    pp=corner(q,st)-uv[:,0];u=(pp[:,0]*b[:,1]-pp[:,1]*b[:,0])/det;v=(a[:,0]*pp[:,1]-a[:,1]*pp[:,0])/det;good=(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001);assert good.any(),(q,st)
    h=tri[:,0,1]+(tri[:,1,1]-tri[:,0,1])*u+(tri[:,2,1]-tri[:,0,1])*v;return float(max(h[good]))
  r=[(role,*piece),(jrole,*merge([joint(q0,q1,st,half,y0,y1,measure,tier)for st in breaks]))];roles.append((id,r))
 assets,details=molded_tactile(roles[1][1][0][1:],corner,cut,tier);TactileMeasurements[tier]=details
 tactile=[]
 for vertices,uvs,triangles in assets:
  a,t=framed(vertices,uvs,triangles);a["TANGENT"][:,3]=-1.;tactile.append((a,t))
 roles.append(("TactilePad",[("Tactile",*merge(tactile))]))
 return roles
def grade_sampler():
 if height and height.is_file():
  b=height.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()=='d54dd22898dad16420a280b9b991dbe7f2e34e08';im=np.asarray(Image.open(height)).astype(float)/65535;assert im.shape==(2048,2048);mean=float(im.mean())
  def hv(x,z):
   X=(x*.4%1.)*2048-.5;Y=(z*.4%1.)*2048-.5;i=np.floor(X).astype(int);j=np.floor(Y).astype(int);u=X-i;v=Y-j;sample=(1-v)*((1-u)*im[j%2048,i%2048]+u*im[j%2048,(i+1)%2048])+v*((1-u)*im[(j+1)%2048,i%2048]+u*im[(j+1)%2048,(i+1)%2048]);return (sample-mean)*.005
  return hv,{'source':'Exact original 2K CC0 Asphalt033 photographed 16-bit displacement, ordinary Git blob verified','sha256':sha(b),'git_blob':'d54dd22898dad16420a280b9b991dbe7f2e34e08'}
 # Explicit fallback on the actual originally displaced broad road mesh, not a guessed height photo, hallucinated provenance, color-derived height or generic random relief.
 a,ix=stock('D-ROAD-001','Far')[0];p=a['POSITION'];grid=np.zeros((41,21))
 for x,y,z in p:grid[round(float(x)*5),round(-float(z)*5)]=y
 fun=RegularGridInterpolator((np.arange(41)*.2,np.arange(21)*.2),grid,bounds_error=False,fill_value=None)
 def hv(x,z):return fun(np.column_stack(((x+4)%8.,(-z+2)%4.)))
 return hv,{'source':'Actual original registered Asphalt033 physically displaced mesh, bilinear sampling. Not a new literal 16-bit height-photo claim. Four true photographed runtime maps still referenced.'}
def road(tier):
 dx=.125 if tier=='Near' else .4;rows=np.unique(np.round(np.r_[np.arange(-8,8+dx*.1,dx),[-8,-6,-4,0,4,6,8]],6));xs=rows;zs=rows
 if tier=='Near':
  # Single bounded close-inspection pavement region; globally registered XYZ grid and finite real photo. Unused vertices later excluded.
  xs=np.unique(np.round(np.r_[rows,np.linspace(3.25,3.75,33)],6));zs=np.unique(np.round(np.r_[rows,np.linspace(5.25,5.75,33)],6))
 coords=[];seen={};tri=[]
 def vertex(p):
  k=tuple(np.round(np.array(p)*1.e7).astype('i8'))
  if k not in seen:seen[k]=len(coords);coords.append(p)
  return seen[k]
 for z0,z1 in zip(zs,zs[1:]):
  for x0,x1 in zip(xs,xs[1:]):
   sq=[(x0,z0),(x0,z1),(x1,z1),(x1,z0)] # Clockwise in XZ -> upward geometric normal.
   if abs((x0+x1)/2)>4. and abs((z0+z1)/2)>4.:
    q=[];sx=np.sign(x0+x1);sz=np.sign(z0+z1)
    for aa,bb in zip(sq,sq[1:]+sq[:1]):
     da=sx*aa[0]+sz*aa[1]-10.;db=sx*bb[0]+sz*bb[1]-10.
     if da<=1e-8:q.append(aa)
     if (da<-1e-8 and db>1e-8)or(da>1e-8 and db<-1e-8):
      f=da/(da-db);q.append((aa[0]+(bb[0]-aa[0])*f,aa[1]+(bb[1]-aa[1])*f))
    sq=q
   ix=[]
   for pp in sq:
    z=vertex(pp)
    if z not in ix:ix.append(z)
   for ii in range(1,len(ix)-1):
    v=np.asarray([coords[q]for q in (ix[0],ix[ii],ix[ii+1])]);a=(v[1,0]-v[0,0])*(v[2,1]-v[0,1])-(v[1,1]-v[0,1])*(v[2,0]-v[0,0])
    if a< -1e-9:tri.append((ix[0],ix[ii],ix[ii+1]))
 tri=np.asarray(tri);ids,ind=np.unique(tri,return_inverse=True);v=np.asarray(coords)[ids];tri=ind.reshape(-1,3);x,z=v.T;fade=smooth(np.minimum(8-np.abs(x),8-np.abs(z))/.2);h=hv(x,z)*fade;at,T=framed(np.column_stack((x,h,z)),np.column_stack((x*.4,z*.4)),tri);at["TANGENT"][:,3]=-1.;PP=v[T];area=-np.sum((PP[:,1,0]-PP[:,0,0])*(PP[:,2,1]-PP[:,0,1])-(PP[:,1,1]-PP[:,0,1])*(PP[:,2,0]-PP[:,0,0]))*.5;assert abs(area-200)<1.e-6
 return [('LevelCrossing',[('Asphalt',at,T)])],{'planar_area_m2':float(area),'true_physical_y_bounds_m':[float(h.min()),float(h.max())],'four_eight_metre_zero_height_ports':True}
hv,hreg=grade_sampler();reg={'ID':'D-INTERSECTION-002','name':'Henshaw Cross','revision':'R2 original four-port crossing: locally corrected curb-cut rounded profile above adjoining road grade; center road mesh and scan unchanged. Not a second inventory asset.','extent_m':[16,16],'four_ports_xz':[[0,8],[8,0],[0,-8],[-8,0]],'port_width_m':8,'nominal_sidewalk_each_m':2,'quarter_root_center':[0,0,0],'quarter_chain_scalar_m':cut.tolist(),'quarter_inner_Godot_xz':P.tolist(),'quarter_outward_miters':M.tolist(),'corner_lowering':'The four equal frontage centers connect road level to the existing 100 mm sidewalk register; remaining frontage and all ports remain standard. No gameplay systems modified.','new_photography':False,'source_original_footway_pins':pins,'used_height_source':hreg,'tiers':{}}
for tier in ['Near','Far']:
 rd,met=road(tier);q=corner_mesh(tier);reg['tiers'][tier]={'road':output(out/f'HenshawCrossing-{tier}.glb',rd),'quarter':output(out/f'HenshawCorner-{tier}.glb',q),'physical_road':met}
reg['physical_tactile_tiles']=TactileMeasurements
(out/'Henshaw-original-physical-register.json').write_text(json.dumps(reg,indent=2)+'\n');print({k:(v['road']['roles'],v['quarter']['roles'])for k,v in reg['tiers'].items()},hreg)
