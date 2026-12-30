"""Independent actual native source/control coordinate/triangle/UV correspondence and source-derived physical displacement. Shared anchor exact between Near/Far, grade vertices untouched. No visual or safety/engineering claim."""
from pathlib import Path
import os,hashlib,json,numpy as np,collections
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';cfg=json.load(open(D/'proof/authored-three-distinct-marker-source.json'));receipt=json.load(open(D/'proof/actual-native-marker-validation.json'));raw=Path(os.environ['MARKER_NATIVE_ARRAYS']).read_bytes();assert hashlib.sha256(raw).hexdigest()==receipt['actual_native_arrays_sha256'];native=json.loads(raw);control=Path(os.environ['MARKER_CONTROL_ROOT'])
def obj(p):
 v=[];u=[];f=[]
 for line in p.read_text().splitlines():
  if line.startswith('v '):v.append(list(map(float,line.split()[1:])))
  elif line.startswith('vt '):u.append(list(map(float,line.split()[1:])))
  elif line.startswith('f '):f.append([[int(i)-1 for i in x.split('/')]for x in line.split()[1:]])
 return np.asarray(v),np.asarray(u),np.asarray(f)
def topology(v,f):
 edges=collections.defaultdict(list)
 for t in f:
  for a,b in zip(t,np.roll(t,-1)):edges[tuple(sorted((a,b)))].append(a<b)
 return len(edges),all(len(x)==2 and x[0]!=x[1]for x in edges.values()),len(v)-len(edges)+len(f)
checks=[];reports={}
def rec(n,ok,obs):checks.append({'name':n,'pass':bool(ok),'observed':obs})
def actual_native(V,U,F,n,pref):
 v,ix=np.unique(V,axis=0,return_inverse=True);nv=np.array(n['native_vertices']);ni=np.array(n['native_indices']);nu=np.array(n['native_uv']);dist,k=cKDTree(v).query(nv);back,kback=cKDTree(nv).query(V)
 rec(pref+' actual native position exact serialized source',dist.max()<2e-7 and back.max()<2e-7,[float(dist.max()),float(back.max())])
 vf=F[:,:,0];ue=F[:,:,1];canonical=ix[vf];native_faces=k[ni];A=collections.Counter(tuple(sorted(f))for f in canonical);B=collections.Counter(tuple(sorted(f))for f in native_faces)
 rec(pref+' actual native indexed source triangle multiset exact',A==B,[len(vf),len(ni)])
 se,sc,sE=topology(v,canonical);ne,nc,nE=topology(v,native_faces)
 rec(pref+' actual native source closed orientable topology Euler2',sc and nc and sE==nE==2 and se==ne,[se,ne,sE,nE])
 candidates=collections.defaultdict(list)
 for i,f in enumerate(canonical):candidates[tuple(sorted(f))].append(i)
 mx=0.;bad=0
 for i,f0 in enumerate(native_faces):
  cand=candidates[tuple(sorted(f0))]
  if not cand:bad+=1;continue
  j=cand.pop();um=U[ue[j]].copy();um[:,1]=1.-um[:,1];mapping={int(x):um[l]for l,x in enumerate(canonical[j])}
  for t,k0 in enumerate(f0):
   d=np.max(abs(nu[ni[i,t]]-mapping[int(k0)]));mx=max(mx,float(d));bad+=d>2e-7
 rec(pref+' exact actual per-corner native UV including V flip',bad==0 and not any(candidates.values()),[mx,int(bad)])
 return nv[kback],{'native_source_max_m':float(max(dist.max(),back.max())),'native_uv_max_error':float(mx),'native_triangle_count':len(ni),'native_closed_edges':ne}
for q in cfg['assets']:
 aid=q['asset_id'];r={};path=assets/'02'/aid/'r1-native-draft'/'production/Map001/Props'/aid/'meshes';both={}
 for tier in ['Near','Far']:
  a=q['tiers'][tier];c=q['control_source_hashes'][tier];p=path/a['mesh_file'];p0=control/c['mesh_file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256']and hashlib.sha256(p0.read_bytes()).hexdigest()==c['sha256']
  V,U,F=obj(p);V0,U0,F0=obj(p0);assert V.shape==V0.shape
  rec(aid+'/'+tier+' actual matched authored height control same vertex order topology and UV source',np.array_equal(F[:,:,0],F0[:,:,0])and np.array_equal(U[F[:,:,1]],U0[F0[:,:,1]]),[len(V),len(F)])
  nv,m=actual_native(V,U,F,native[aid][tier]['source'],aid+'/'+tier+' source')
  nc,m0=actual_native(V0,U0,F0,native[aid][tier]['control'],aid+'/'+tier+' no-height control')
  delta=np.linalg.norm(nv-nc,axis=1);exp=np.linalg.norm(V-V0,axis=1);err=np.max(abs(delta-exp));grade=abs(V0[:,1])<1e-7
  rec(aid+'/'+tier+' actual physical source-derived native displacement real against imported zeroheight, fixed grade vertices',np.max(delta)>0.0005 and np.sum(delta>1e-5)>10 and err<2e-7 and np.max(delta[grade])<2e-7,[float(delta.max()),float(err),int(np.sum(delta>1e-5)),int(grade.sum()),float(delta[grade].max())])
  both[tier]={'candidate':nv,'control':nc,'source':V,'delta':delta}
  r[tier]={'actual_native_source':m,'actual_native_zeroheight_control':m0,'actual_native_displacement_max_mm':float(delta.max()*1000),'actual_native_displacement_nonzero_above_10micron':int(np.sum(delta>1e-5)),'actual_fixed_native_grade_vertices':int(grade.sum()),'actual_native_fixed_grade_max_change_mm':float(delta[grade].max()*1000),'actual_native_displacement_matches_serialized_geometry_max_error_m':float(err)}
 a=q['tiers']['Near'];b=q['tiers']['Far'];Nr=a['outline_count'];Fr=b['outline_count'];Rb=b['ring_count'];assert Nr==2*Fr and a['ring_count']==2*Rb-1
 mapping=[(2*i*Nr+2*j,i*Fr+j)for i in range(Rb)for j in range(Fr)]+[(len(both['Near']['candidate'])-2,len(both['Far']['candidate'])-2),(len(both['Near']['candidate'])-1,len(both['Far']['candidate'])-1)]
 ni,fi=np.asarray(mapping).T;delta=np.linalg.norm(both['Near']['candidate'][ni]-both['Far']['candidate'][fi],axis=1);zero=np.linalg.norm(both['Near']['control'][ni]-both['Far']['control'][fi],axis=1)
 rec(aid+' actual identical physically displaced authored common Near/Far anchor points and matched control anchors',np.max(delta)<2e-7 and np.max(zero)<2e-7,[len(ni),float(delta.max()),float(zero.max())])
 far=both['Far']['candidate'];pd=np.asarray(q['actual_source_static_convex_points']);dist=cKDTree(far).query(pd)[0];rec(aid+' actual source-derived static proxy points all real native Far coordinates and within full geometry bounds',np.max(dist)<2e-7 and np.all(pd.min(0)>=far.min(0)-2e-7)and np.all(pd.max(0)<=far.max(0)+2e-7),[len(pd),float(np.max(dist))])
 r['actual_common_anchor_count']=len(ni);r['actual_common_native_relief_anchor_max_m']=float(delta.max());r['actual_common_native_control_anchor_max_m']=float(zero.max());r['actual_source_proxy_native_points']=len(pd);reports[aid]=r
out={'scope':'Actual imported native source and physical zeroheight geometry comparison, actual closed topology, native UV coordinates and exact common-authored LOD anchors. Original source field actual measured geometric displacement, no optical or vehicle safety claim.','native_arrays_sha256':hashlib.sha256(raw).hexdigest(),'checks_total':len(checks),'checks_failed':sum(not x['pass']for x in checks),'checks':checks,'assets':reports}
(D/'proof/actual-independent-native-source-relief.json').write_text(json.dumps(out,indent=2)+'\n');print('independent',out['checks_total'],out['checks_failed'],[(a,x['Near']['actual_native_displacement_max_mm'],x['Far']['actual_native_displacement_max_mm'],x['actual_common_anchor_count'],x['actual_common_native_relief_anchor_max_m'])for a,x in reports.items()]);assert out['checks_failed']==0
