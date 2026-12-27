"""Recover a fit fixture with genuine R4 street GLB triangles and Ostra/Silvo Near+Far OBJ soles.
This is a new bounded, detached game-art placement, not the lost historical transform, hardware/GPU evidence or Map001 placement.
Usage: python fit_actual_court.py FLOOR_GLB_DIR GODOT_PROP_PROJECT OUTPUT_DIR. Only outputs in OUTPUT_DIR."""
from pathlib import Path
import sys,struct,json,hashlib,math
from collections import defaultdict
import numpy as np
D,H,O=map(Path,sys.argv[1:4]);O.mkdir(exist_ok=True,parents=True)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
class Rays:
 def __init__(self,t,step=.07):
  self.g=defaultdict(list); self.t=np.asarray(t,float);self.step=step; xz=self.t[:,:,[0,2]].copy()
  self.a=xz[:,0];u=xz[:,1]-self.a;v=xz[:,2]-self.a;det=u[:,0]*v[:,1]-u[:,1]*v[:,0];good=np.abs(det)>1e-12
  self.uu=np.zeros_like(u);self.vv=np.zeros_like(v)
  self.uu[good]=np.stack([v[good,1],-v[good,0]],1)/det[good,None];self.vv[good]=np.stack([-u[good,1],u[good,0]],1)/det[good,None]
  self.y=self.t[:,0,1];self.by=self.t[:,1,1]-self.y;self.cy=self.t[:,2,1]-self.y
  for i in np.where(good)[0]:
   lo=np.floor(xz[i].min(0)/step).astype(int);hi=np.floor(xz[i].max(0)/step).astype(int)
   for x in range(lo[0],hi[0]+1):
    for z in range(lo[1],hi[1]+1):self.g[x,z].append(i)
  self.g={k:np.asarray(v,dtype=np.int64) for k,v in self.g.items()}
 def sample(self,positions,highest):
  P=np.asarray(positions);keys=np.floor(P/self.step).astype(int);order=defaultdict(list)
  for i,(x,z) in enumerate(keys):order[int(x),int(z)].append(i)
  out=np.zeros(len(P))
  for key,idx in order.items():
   ids=self.g[key];v=P[idx,None,:]-self.a[ids][None,:,:];u=np.sum(v*self.uu[ids],axis=2);w=np.sum(v*self.vv[ids],axis=2);mask=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)
   if not mask.any(axis=1).all():raise ValueError(('ray missed solid',key,P[np.asarray(idx)[~mask.any(1)]].tolist()))
   vals=self.y[ids]+u*self.by[ids]+w*self.cy[ids]
   out[idx]=np.max(np.where(mask,vals,-np.inf),1) if highest else np.min(np.where(mask,vals,np.inf),1)
  return out
def glb(f):
 b=f.read_bytes();assert b[:4]==b'glTF';lj,typ=struct.unpack_from('<II',b,12);j=json.loads(b[20:20+lj]);assert len(j['meshes'])==1 and len(j['nodes'])==1 and not any(k in j['nodes'][0] for k in ['matrix','rotation','translation','scale']);buf=memoryview(b)[28+lj:]
 def acc(i):
  a=j['accessors'][i];view=j['bufferViews'][a['bufferView']];typ={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];n={'VEC3':3,'SCALAR':1}[a['type']];off=view.get('byteOffset',0)+a.get('byteOffset',0);st=view.get('byteStride',np.dtype(typ).itemsize*n);return np.ndarray((a['count'],n),np.dtype(typ),buf,off,(st,np.dtype(typ).itemsize))
 ts=[]; assert all(x.get('mode',4)==4 for x in j['meshes'][0]['primitives'])
 for prim in j['meshes'][0]['primitives']:
  pos=acc(prim['attributes']['POSITION']);fs=acc(prim['indices']).reshape(-1,3);ts.append(pos[fs])
 return Rays(np.concatenate(ts))
def obj(f,keep):
 pts=[];F=[];g=None
 for l in f.open():
  a=l.split()
  if not a:continue
  if a[0]=='v':pts.append([float(k)for k in a[1:4]])
  elif a[:2]==['#','component']:g=a[2]
  elif a[0]=='f'and keep(g):F.append([int(i.split('/')[0])-1 for i in a[1:]])
 return Rays(np.array(pts)[np.array(F)])
tiers=['Near','Far'];surfaces={t:glb(D/f'D-SIDEWALK-001-{t}.glb') for t in tiers}
def stations(name,n,off):
 if name=='Ostra':
  return np.array([(r*math.cos((i+off)*math.tau/n),r*math.sin((i+off)*math.tau/n)) for r in [.112,.11697,.119] for i in range(n)])
 return np.array([(sx*.788+.021*math.cos((i+off)*math.tau/n),cz+.030*math.sin((i+off)*math.tau/n))for sx in [-1,1]for cz in [-.2677,.253]for i in range(n)])
def transformed(P,R,t):return P@R.T+t
def bounds(a):return np.round([a.min(),a.max()],7).tolist()
def solve(name,donor,basename,group,centers,yaw,limit):
 files={t:H/'Map001/Props'/donor/'meshes'/f'{basename}_{t}.obj'for t in tiers}
 below={t:obj(f,group) for t,f in files.items()}
 # Registration sites and withheld sites are distinct; tests are taken from the actual physical underside, not a zero plane.
 n=33 if name=='Ostra' else 17;qn=97 if name=='Ostra' else 73;fit=stations(name,n,.233);hold=stations(name,qn,.672)
 def native(loc):
  return {t:np.column_stack([loc[:,0],below[t].sample(loc,False),loc[:,1]])for t in tiers}
 A=native(fit);B=native(hold);theta=math.radians(yaw);rot=np.array([[math.cos(theta),0,math.sin(theta)],[0,1,0],[-math.sin(theta),0,math.cos(theta)]])
 def calc(P,R,T):
  return {(src,floor):(lambda w:(w[:,1]-surfaces[floor].sample(w[:,[0,2]],True))*1000)(transformed(P[src],R,T))for src in tiers for floor in tiers}
 picks=[]
 for x,z in centers:
  ref=A['Near']@rot.T;positions=ref[:,[0,2]]+[x,z];S=np.column_stack([np.tile(ref[:,0],2),np.tile(ref[:,2],2),np.ones(len(ref)*2)])
  grounds=np.concatenate([surfaces[t].sample(positions,True) for t in tiers]);a,b,c=np.linalg.lstsq(S,grounds-np.tile(ref[:,1],2),rcond=None)[0]
  up=np.array([-a,1,-b]);up/=np.linalg.norm(up);rx=rot[:,0];rx=rx-up*(rx@up);rx/=np.linalg.norm(rx);rz=np.cross(rx,up);M=np.stack([rx,up,rz],1);T=np.array([x,c,z]);h=np.concatenate(list(calc(A,M,T).values()));T[1]-=(h.max()+h.min())/2000
  h=np.concatenate(list(calc(A,M,T).values()));picks.append((float(np.max(np.abs(h))),M,T))
 picks.sort(key=lambda q:q[0]);best,M,T=picks[0];confirm=calc(B,M,T);combined=np.concatenate(list(confirm.values()));dist=float(np.max(abs(combined)));cp=calc(A,M,T);raised=calc(B,M,T+[0,.006,0]);level=calc(B,rot,np.array([T[0],.100,T[2]]));Rfail=np.mean([np.mean(q)**2 for q in level.values()])**.5
 # Right-handed rigid placement, no scaling/shearing/repairing either asset.
 assert np.allclose(M.T@M,np.eye(3),atol=1e-9) and abs(np.linalg.det(M)-1)<1e-9
 return {'asset':name,'receiver':'D-SIDEWALK-001 R4 original visual triangles Surface0/1, both LODs. Not collision-box surrogate.','inputs_sha256':{str(f.name):sha(f) for f in list(files.values())+[D/f'D-SIDEWALK-001-{t}.glb' for t in tiers]},'poses_surveyed':len(picks),'fit_stations_per_LOD':len(fit),'fresh_withheld_stations_per_LOD':len(hold),'all_four_source_and_receiver_LOD_combinations':True,'local_undersole_extents_mm':{t:bounds(B[t][:,1]*1000) for t in tiers},'rotation_columns':M.T.tolist(),'translation_m':T.tolist(),'acceptance_tolerance_mm':limit,'fit_minmax_mm':{s+'/'+t:bounds(q) for (s,t),q in cp.items()},'withheld_minmax_mm':{s+'/'+t:bounds(q) for (s,t),q in confirm.items()},'maximum_absolute_withheld_mm':dist,'unfitted_level_y100_max_abs_mm':max(np.max(abs(q))for q in level.values()),'lifted_6mm_minmax_mm':bounds(np.concatenate(list(raised.values()))),'in_tolerance':bool(dist<=limit),'bounds_on_remaining_claim':'Only tested local seating on verified static visual meshes. Does not restore historic exact binary or establish official map placement, native GPU images, performance, loading under real game or whole-object visual approval.'}
areas=[(x,z)for x in np.linspace(.48,1.70,8)for z in np.linspace(-.31,-1.31,9)]
B=solve('Ostra','B-PLANTER-003','SM_OstraBasinAndSaucer',lambda k:k=='saucer',areas,0,.055)
areas=[(x,z)for x in np.linspace(.71,1.51,8)for z in np.linspace(-2.12,-2.92,9)]
S=solve('Silvo','B-BENCH-003','SM_Silvo_steel',lambda k:k.startswith('integral_sole'),areas,90,.16)
r={'fixture':'New detached two-prop municipal mockup reconstructed after interruption. No inventory or approval change. Each pose is separately selected from disjoint regions. Do not call it the lost historical pose.','method':'Exact binary GLB indexed triangles + original OBJ source faces; fits in float64, independent ring/shoe holdout and mixed LOD crossings; real rigid transforms. Visible grade has small relief; underlying sidewalk walking collider is intentionally simplified.','results':[B,S]}
(O/'new-two-prop-R4-contact.json').write_text(json.dumps(r,indent=2)+'\n');print([(x['asset'],x['poses_surveyed'],x['fit_stations_per_LOD'],x['fresh_withheld_stations_per_LOD'],x['maximum_absolute_withheld_mm'],x['unfitted_level_y100_max_abs_mm'],x['in_tolerance'])for x in r['results']])
