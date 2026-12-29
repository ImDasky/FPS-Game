"""Author Wickmarsh, not an old snapshot: signed port-matched 8x4m straight, using the original registered road beyond x=.6; four individually closed, photo-relieved concrete gutter castings. Godot/glTF coordinates: +Y up, -Z forward. No runtime geometry synthesis. Usage: python make_wickmarsh.py FOUNDATION_PRODUCTION EXISTING_Cast_HeightSource16.png OUTPUT_PRODUCTION."""
import json,struct,sys,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from PIL import Image
foundation,photofile,out=map(Path,sys.argv[1:4]);out.mkdir(exist_ok=True,parents=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
donors={'Near':'a4320230e323d5580c97fc4167abca3a55bd941282fc0f79c97b864aa2b2e98c','Far':'7532b0021cd550c4bd0a33b5c48a186ce62def0fc7c45edf245a9330195ffcf6'}
tex=np.asarray(Image.open(photofile)).astype(float)/65535.;assert tex.shape==(2048,2048) and tex.max()-tex.min()>.4
PINS=np.array([0.,.012,.032,.06,.09,.12,.15,.18,.22,.28,.36,.44,.51,.56,.6])
PROFILE=np.array([-.002,-.005,-.011,-.019,-.026,-.030,-.031,-.0304,-.028,-.023,-.016,-.0092,-.0044,-.0015,0.])
profile=PchipInterpolator(PINS,PROFILE)
def smooth(q):q=np.clip(q,0,1);return q*q*(3.-2.*q)
def macro(x,t):
 # Drain channel tapers into the unchanged straight approach at both ports.
 return profile(np.clip(x,0,.6))*smooth(min(t,4-t)/.52)
def sloped_joint(i,x):
 return i+[0.,-.021,.016,-.012,0.][i]*(x/.60-.5)
def surf_uv(i,x,t):
 return x/1.4+[.132,.467,.571,.309][i],t/1.4+[.018,.296,.542,.715][i]
def true_sample(u,v):
 a=(u%1.)*2048-.5;b=((1-v)%1.)*2048-.5;ia=int(np.floor(a));ib=int(np.floor(b));fx=a-ia;fy=b-ib
 return (tex[ib%2048,ia%2048]*(1-fx)+tex[ib%2048,(ia+1)%2048]*fx)*(1-fy)+(tex[(ib+1)%2048,ia%2048]*(1-fx)+tex[(ib+1)%2048,(ia+1)%2048]*fx)*fy
def open_old(filename):
 b=filename.read_bytes();jl=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+jl]);raw=b[28+jl:]
 def accessor(idx):
  a=j['accessors'][idx];v=j['bufferViews'][a['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']];nc={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
  assert 'byteStride' not in v
  return np.frombuffer(raw,dtype=dt,count=a['count']*nc,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,nc).copy()
 return j,accessor
class Builder:
 def __init__(self):
  self.raw=bytearray();self.j={'asset':{'version':'2.0','generator':'Map001 Wickmarsh original authored gutter; quantifiable closed cast edges'},'buffers':[{}],'bufferViews':[],'accessors':[],'meshes':[],'nodes':[],'scene':0,'scenes':[{'nodes':[]}],'materials':[]}; self.material={}
 def arr(self,data,dt,isindex=False):
  data=np.ascontiguousarray(data,dtype=dt);nd=data.shape[-1] if data.ndim>1 else 1;ct=5126 if dt=='<f4' else 5125;off=len(self.raw);self.raw.extend(data.tobytes());self.raw.extend(b'\0'*((-len(self.raw))%4));bv=self.j['bufferViews'];idx=len(bv);bv.append({'buffer':0,'byteOffset':off,'byteLength':data.nbytes,'target':34963 if isindex else 34962})
  row={'bufferView':idx,'componentType':ct,'count':len(data),'type':{1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[nd]}
  if not isindex and nd==3:row.update(min=data.min(0).astype(float).tolist(),max=data.max(0).astype(float).tolist())
  i=len(self.j['accessors']);self.j['accessors'].append(row);return i
 def mat(self,id):
  if id not in self.material:
   idx=len(self.j['materials']);self.material[id]=idx;self.j['materials'].append({'name':id,'pbrMetallicRoughness':{'baseColorFactor':{'Asphalt':[.07,.073,.075,1],'AsphaltDetail':[.07,.073,.075,1],'CastFace':[.49,.47,.44,1],'DarkBed':[.095,.088,.079,1]}[id],'metallicFactor':0.,'roughnessFactor':.86}})
  return self.material[id]
 def mesh(self,name,prim):
  ps=[]
  for at,ix,mat in prim:
   ix=np.asarray(ix,dtype='u4').ravel();assert len(ix)%3==0 and int(ix.max())<len(at['POSITION'])
   ps.append({'attributes':{k:self.arr(a,'<f4')for k,a in at.items()},'indices':self.arr(ix,'<u4',True),'material':self.mat(mat)})
  n=len(self.j['nodes']);self.j['nodes'].append({'name':name,'mesh':len(self.j['meshes'])});self.j['scenes'][0]['nodes'].append(n);self.j['meshes'].append({'name':name,'primitives':ps})
 def write(self,path):
  self.j['buffers'][0]['byteLength']=len(self.raw);j=json.dumps(self.j,separators=(',',':')).encode();j+=b' '*((-len(j))%4);r=struct.pack('<III',0x46546c67,2,28+len(j)+len(self.raw))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(self.raw),b'BIN\0')+self.raw;path.write_bytes(r);return {'bytes':len(r),'sha256':sha(r)}
def finish(v,uv,idx):
 v=np.asarray(v,float);uv=np.asarray(uv,float);idx=np.asarray(idx,int).reshape(-1,3);e1=v[idx[:,1]]-v[idx[:,0]];e2=v[idx[:,2]]-v[idx[:,0]];area=np.cross(e1,e2);mag=np.linalg.norm(area,axis=1);assert np.min(mag)>1e-10
 normals=np.zeros_like(v);[np.add.at(normals,idx[:,i],area) for i in range(3)];ll=np.linalg.norm(normals,axis=1);assert np.min(ll)>1e-11;normals/=ll[:,None]
 # Authored UV tangent frame: true UV0 derivatives projected onto the geometric normal.
 du1=uv[idx[:,1]]-uv[idx[:,0]];du2=uv[idx[:,2]]-uv[idx[:,0]];det=du1[:,0]*du2[:,1]-du1[:,1]*du2[:,0];good=abs(det)>1e-10;tan=np.zeros_like(v);bit=np.zeros_like(v);tt=(du2[:,1,None]*e1-du1[:,1,None]*e2)/np.where(good,det,1.)[:,None];bb=(du1[:,0,None]*e2-du2[:,0,None]*e1)/np.where(good,det,1.)[:,None]
 for i in range(3):np.add.at(tan,idx[:,i],tt*mag[:,None]);np.add.at(bit,idx[:,i],bb*mag[:,None])
 tan-=normals*np.sum(normals*tan,axis=1)[:,None];ll=np.linalg.norm(tan,axis=1);bad=ll<1e-10
 if np.any(bad):
  alt=np.tile([1.,0,0],(len(v),1));alt[abs(normals[:,0])>.8]=[0,0,1];tan[bad]=np.cross(alt[bad],normals[bad]);ll=np.linalg.norm(tan,axis=1)
 tan/=ll[:,None];sgn=np.where(np.sum(np.cross(normals,tan)*bit,axis=1)<0,-1.,1.);return {'POSITION':v,'NORMAL':normals,'TEXCOORD_0':uv,'TANGENT':np.column_stack((tan,sgn))},idx
def grid(nx,nz,sample):
 vs=[];us=[];idx=[]
 for z in range(nz):
  for x in range(nx):v,uv=sample(x,z);vs.append(v);us.append(uv)
 for z in range(nz-1):
  for x in range(nx-1):
   k=z*nx+x;idx.extend(((k,k+1,k+nx+1),(k,k+nx+1,k+nx)))
 return vs,us,idx
def slab(i,near):
 # Chamfer and profile landmarks survive both LODs. Crossfall is independently continuous; small per-station chip is only at the outer apron of panel two.
 xs=np.unique(np.concatenate(([0,.0025,.0065,.011,.024,.06,.12,.15,.18,.24,.30,.38,.46,.52,.55,.566,.573,.576],np.linspace(.011,.566,21 if near else 5))))
 ts=np.unique(np.concatenate(([0,.0022,.0055,.013,.035,.065,.097,.145,.235,.78,.942,.981,.994,.998,1.],np.linspace(.04,.97,38 if near else 7))))
 def sample(j,k):
  q=xs[j]/.576;f=ts[k];x=.010+xs[j];chip=0
  if i==2:chip=.0235*max(0,1-abs(f-.059)/.045)*(q**9)
  x-=chip;start=sloped_joint(i,x)+(0. if i==0 else .0025);end=sloped_joint(i+1,x)-(0. if i==3 else .0025);t=start+(end-start)*f
  edge=min(xs[j],.576-xs[j],(f if i else 2),(1-f if i!=3 else 2))
  cut=.0031*max(0,1-edge/.0065)
  if i==2:cut+=.0039*max(0,1-abs(f-.059)/.045)*(q**16)
  u,v=surf_uv(i,x,t);h=macro(x,t)-cut+(true_sample(u,v)-.52)*.00275*smooth(edge/.009)*smooth(min(t,4-t)/.036)
  return [x,h,-t],[u,1.-v]
 nx,nz=len(xs),len(ts);v,u,tris=grid(nx,nz,sample);V=list(v);U=list(u);T=list(tris)
 # Keep top, side walls and bottom watertight in position; use separate shaded seams and a separately UVed nonzero-depth bottom (not open, intersecting through the cast face).
 boundary=list(range(nx))+[z*nx+nx-1 for z in range(1,nz)]+[(nz-1)*nx+j for j in range(nx-2,-1,-1)]+[z*nx for z in range(nz-2,0,-1)];n=len(boundary)
 for k,a in enumerate(boundary):
  b=boundary[(k+1)%n];p0,p1=np.array(v[a]),np.array(v[b]);p2=p1.copy();p3=p0.copy();p2[1]=-.056;p3[1]=-.056;off=len(V);V.extend([p1,p0,p3,p2]);d=np.linalg.norm(p1-p0);U.extend([[d/.35,1.],[0,1.],[0,.7],[d/.35,.7]]);T.extend([(off,off+1,off+2),(off,off+2,off+3)])
 # A fan on an inspected star-shaped boundary is sufficient for the hidden flat base. Check every signed triangle before emitting it; replaces two high-density hidden grids without losing the outline or the top relief.
 off=len(V);center=np.mean(np.array(v)[boundary],axis=0);center[1]=-.056;V.append(center.tolist());U.append([center[0],-center[2]])
 for b in boundary:V.append([v[b][0],-.056,v[b][2]]);U.append([v[b][0],-v[b][2]])
 for k in range(n):
  a=off+1+(k+1)%n;b=off+1+k
  assert np.cross(np.subtract(V[a],V[off]),np.subtract(V[b],V[off]))[1]<-1e-8
  T.append((off,a,b))
 return finish(V,U,T)
def bed(near):
 xs=PINS;ts=np.linspace(0,4,41 if near else 21)
 def sample(j,k):
  x=float(xs[j]);t=float(ts[k]);r=smooth(min(x,.6-x)/.012)*smooth(min(t,4-t)/.025);return [x,macro(x,t)-.010*r,-t],[x/1.4,t/1.4]
 return finish(*grid(len(xs),len(ts),sample))
reg={'id':'D-ROAD-005','name':'Wickmarsh Lane','revision':'recovery R1; new independent authored source; not claimed identical to the pre-reset foundation','scale':'8 m x 4 m. Godot Y up, -Z travel; straight ports x=0…8, z=0 and -4. Original left .60 m asphalt replaced, not layered. Rest of original photographed roadway unchanged.','concrete_height_source_sha256':sha(photofile.read_bytes()),'channel_samples_m':np.column_stack([PINS,PROFILE]).tolist(),'tiers':{}}
for tier in ['Near','Far']:
 src=foundation/f'D-ROAD-001-{tier}.glb';assert sha(src.read_bytes())==donors[tier];j,read=open_old(src);w=Builder();old=[];tri={}
 for h,part in enumerate(j['meshes'][0]['primitives']):
  at={k:read(a) for k,a in part['attributes'].items()};faces=read(part['indices']).reshape(-1,3);cut=at['POSITION'][faces][:,:,0];keep=np.min(cut,axis=1)>=.59999
  crossing=(np.min(cut,axis=1)<.59999)&(np.max(cut,axis=1)>.60001);assert not crossing.any()
  select=faces[keep];verts,re=np.unique(select,return_inverse=True);ret={a:vals[verts]for a,vals in at.items()};old.append((ret,re.reshape(-1,3),'Asphalt' if h==0 else 'AsphaltDetail'));tri[f'original_asphalt_{h}']=len(select)
 w.mesh('OriginalAsphalt',old)
 at,ix=bed(tier=='Near');w.mesh('RecessedBedding',[(at,ix,'DarkBed')]);tri['recessed_bed']=len(ix)
 for i in range(4):
  at,ix=slab(i,tier=='Near');w.mesh(f'GutterCast0{i+1}',[(at,ix,'CastFace')]);tri[f'closed_casting_{i+1}']=len(ix)
 srcpath=out/f'Wickmarsh-{tier}.glb';entry=w.write(srcpath);entry.update(triangles=tri,total_triangles=sum(tri.values()),source_original_road_sha256=donors[tier]);reg['tiers'][tier]=entry
(out/'physical-source-register.json').write_text(json.dumps(reg,indent=2)+'\n');print({k:(v['bytes'],v['total_triangles'])for k,v in reg['tiers'].items()})
