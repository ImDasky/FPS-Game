"""One finite settled panel in the existing Wickmarsh road; basal shape and standings are derived from the exact R1 casting, and every water-footprint triangle is clipped against the REAL, already displaced original surface. No painted mask or arbitrary rectangle. The independent observer/physics verify the surface; the remaining 5 parts in each tier are untouched."""
from pathlib import Path
import sys,struct,json,hashlib
import numpy as n
R1,OUT=map(Path,sys.argv[1:3]);OUT.mkdir(exist_ok=True,parents=True)
HASH={'Near':'','Far':''};source=json.loads((R1/'physical-source-register.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest()
WATER=-.0327
def fall(x,t):
 # Smooth compact sag, zero at every outside/end joint; natural short retained basin, not one straight wet stripe.
 a=n.maximum(0,1-((x-.155)/.153)**2);b=n.maximum(0,1-((t-2.50)/.459)**2);return -.0071*(a*a)*(b*b)
def parse(f):
 body=f.read_bytes();head=struct.unpack_from('<I',body,12)[0];j=json.loads(body[20:20+head]);raw=body[28+head:]
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];return n.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],count=a['count']*{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1).copy()
 m=next(m for m in j['meshes'] if m['name']=='GutterCast03')['primitives'][0];return {k:acc(x)for k,x in m['attributes'].items()},acc(m['indices']).ravel().reshape(-1,3)
def frames(v,u,tri):
 p=v[tri];e1=p[:,1]-p[:,0];e2=p[:,2]-p[:,0];a=n.cross(e1,e2);mag=n.linalg.norm(a,axis=1);N=n.zeros_like(v);T=n.zeros_like(v);B=n.zeros_like(v);uv=u[tri];da=uv[:,1]-uv[:,0];db=uv[:,2]-uv[:,0];den=da[:,0]*db[:,1]-da[:,1]*db[:,0];den[n.abs(den)<1e-10]=1.;tt=(db[:,1,None]*e1-da[:,1,None]*e2)/den[:,None];bb=(da[:,0,None]*e2-db[:,0,None]*e1)/den[:,None]
 for k in range(3):n.add.at(N,tri[:,k],a);n.add.at(T,tri[:,k],tt*mag[:,None]);n.add.at(B,tri[:,k],bb*mag[:,None])
 N/=n.maximum(1e-14,n.linalg.norm(N,axis=1))[:,None];T-=N*n.sum(N*T,axis=1)[:,None];sm=n.linalg.norm(T,axis=1)<1e-12
 if sm.any():
  V=n.tile([1.,0,0],(len(T),1));V[n.abs(N[:,0])>.8]=[0,0,1];T[sm]=n.cross(V[sm],N[sm])
 T/=n.maximum(1e-14,n.linalg.norm(T,axis=1))[:,None];return N,n.column_stack((T,n.where(n.sum(n.cross(N,T)*B,axis=1)<0,-1.,1.)))
def wet_foot(v,ix):
 # clip each face against horizontal level; triangulated footprints of different source faces are adjacent, never overlap.
 V=[];tris=[];seen={};origins=[];maxdepth=0.
 def vertex(p):
  key=tuple(n.round(p[[0,2]]*1e8).astype('i8'))
  if key not in seen:seen[key]=len(V);V.append([p[0],WATER,p[2]])
  return seen[key]
 for fi,ids in enumerate(ix):
  po=v[ids];normal=n.cross(po[1]-po[0],po[2]-po[0]);nmag=n.linalg.norm(normal)
  if nmag<1e-15 or normal[1]/nmag<.7 or n.min(po[:,1])>=WATER-1e-9:continue
  result=[]
  for a,b in zip(po,n.roll(po,-1,axis=0)):
   ain=a[1]<WATER;bin=b[1]<WATER
   if ain:result.append(a)
   if ain!=bin:result.append(a+(b-a)*(WATER-a[1])/(b[1]-a[1]))
  if len(result)<3:continue
  q=[vertex(p)for p in result]
  for i in range(1,len(q)-1):
   if len(set([q[0],q[i],q[i+1]]))<3:continue
   vv=n.array([V[q[0]],V[q[i]],V[q[i+1]]]);ar=n.cross(vv[1]-vv[0],vv[2]-vv[0])[1]
   if ar<1e-12:continue
   tris.append((q[0],q[i],q[i+1]));origins.append(fi)
  maxdepth=max(maxdepth,WATER-n.min(po[:,1]))
 V=n.array(V);tris=n.array(tris);origins=n.array(origins)
 # The first pass revealed tiny unrelated wet sheets in the horizontal chamfer at both expansion joints (real low surfaces, wrong basin). Keep only the water-connected footprint containing the greatest plan area. No hand-cropped contour.
 parent=list(range(len(V)))
 def root(i):
  while parent[i]!=i:
   parent[i]=parent[parent[i]];i=parent[i]
  return i
 for a,b,c in tris:
  parent[root(b)]=root(a);parent[root(c)]=root(a)
 cluster=n.array([root(a) for a in tris[:,0]]);pp=V[tris];ar=n.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0])[:,1]/2;groups={int(i):float(ar[cluster==i].sum()) for i in n.unique(cluster)};primary=max(groups,key=groups.get);sel=cluster==primary;counts=len(groups);excluded_area=float(ar[~sel].sum())
 tris=tris[sel];origins=origins[sel];used,mapping=n.unique(tris,return_inverse=True);V=V[used];tris=mapping.reshape(-1,3);origins=origins.tolist()
 # Recompute depth for this catchment only, not excluded crevice films.
 depth_src=v[ix[n.array(origins)]][:,:,1];maxdepth=float(WATER-depth_src.min())
 p=V[tris];area=n.sum(n.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,1])*.5
 return V,tris,origins,{'connected_basin_count':1,'candidate_components_before_isolation':counts,'unrelated_chamfer_wet_area_removed_m2':excluded_area,'vertices':len(V),'triangles':len(tris),'physical_plan_area_m2':float(area),'maximum_true_depth_m':float(maxdepth),'bounds':n.stack([V.min(0),V.max(0)]).tolist(),'water_level_metres':WATER}
def export(f,parts):
 j={'asset':{'version':'2.0','generator':'Wickmarsh physically retained water revision'},'buffers':[{}],'bufferViews':[],'accessors':[],'nodes':[],'meshes':[],'scenes':[{'nodes':[]}],'scene':0,'materials':[{'name':'CastFace','pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.86}},{'name':'GravityWater','alphaMode':'BLEND','pbrMetallicRoughness':{'baseColorFactor':[.50,.66,.72,.26],'metallicFactor':0,'roughnessFactor':.08}}]};raw=bytearray()
 def acc(value,index):
  a=n.ascontiguousarray(value,dtype='<u4' if index else '<f4');v=len(j['bufferViews']);o=len(raw);raw.extend(a.tobytes());raw.extend(b'\0'*((-len(raw))%4));j['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':a.nbytes,'target':34963 if index else 34962});i=len(j['accessors']);r={'bufferView':v,'componentType':5125 if index else 5126,'count':len(a),'type':{1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[1 if a.ndim==1 else a.shape[1]]}
  if a.ndim==2 and a.shape[1]==3:r.update(min=a.min(0).astype(float).tolist(),max=a.max(0).astype(float).tolist())
  j['accessors'].append(r);return i
 for k,(name,a,ix) in enumerate(parts):
  j['nodes'].append({'name':name,'mesh':k});j['scenes'][0]['nodes'].append(k);j['meshes'].append({'name':name,'primitives':[{'attributes':{q:acc(v,False)for q,v in a.items()},'indices':acc(ix.ravel(),True),'material':k}]})
 j['buffers'][0]['byteLength']=len(raw);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);b=struct.pack('<III',0x46546c67,2,28+len(js)+len(raw))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(raw),b'BIN\0')+raw;f.write_bytes(b);return {'bytes':len(b),'sha256':sha(b)}
out={'scope':'one 1m casting inside the original 8×4m Wickmarsh; now locally settled to form a small natural retained basin. Five other mesh roles and both connected grid ports are unmodified. No extra inventory slot or ground collision for water.','level_m':WATER,'tiers':{}}
for tier in ['Near','Far']:
 f=R1/('Wickmarsh-'+tier+'.glb');assert sha(f.read_bytes())==source['tiers'][tier]['sha256'];a,ix=parse(f);v=a['POSITION'].astype(float);clean=v.copy();moved=fall(v[:,0],-v[:,2]);moved[v[:,1]<-.053]=0;v[:,1]+=moved;N,T=frames(v,a['TEXCOORD_0'].astype(float),ix);mod=n.abs(moved)>1e-12
 # All unaffected normals/tangents, incl edges/underside, remain byte-identical. Smooth surface neighbours of deformed triangles require corrected tangent space too.
 touched=n.unique(ix[n.any(mod[ix],axis=1)].ravel());a['POSITION']=v.astype('f4');a['NORMAL'][touched]=N[touched].astype('f4');a['TANGENT'][touched]=T[touched].astype('f4');W,tris,which,proof=wet_foot(a['POSITION'].astype(float),ix);wv=len(W)
 wa={'POSITION':W,'NORMAL':n.tile([0.,1.,0.],(wv,1)),'TEXCOORD_0':W[:,[0,2]]*n.array([1.,-1.]),'TANGENT':n.tile([1.,0.,0.,1.],(wv,1))}
 p=OUT/f'WickmarshRecoveryBasin-{tier}.glb';r=export(p,[('SettledCast03',a,ix),('GravityWater',wa,tris)]);r.update(source_exact_SHA=source['tiers'][tier]['sha256'],source_casting_triangles=len(ix),changed_vertices=int(mod.sum()),max_actual_settlement_m=float(-moved.min()),basin=proof);out['tiers'][tier]=r
 proofpath=OUT/f'{tier}-wetted-reference-triangle-ids.json';proofpath.write_text(json.dumps({'source_stone_scene':p.name,'source_surface_triangle_by_water_triangle':which})+'\n')
(OUT/'R2-basin-registration.json').write_text(json.dumps(out,indent=2)+'\n');print([(k,v['basin']['physical_plan_area_m2'],v['basin']['maximum_true_depth_m'],v['basin']['triangles'])for k,v in out['tiers'].items()])
