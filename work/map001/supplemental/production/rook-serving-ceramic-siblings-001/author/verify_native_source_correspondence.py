"""Independent native/source closed topology, coordinate triangle and exact per-corner UV correspondence on actual imported indexed arrays. No optical or performance claim."""
from pathlib import Path
import os,json,hashlib,collections,numpy as np
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';cfg=json.load(open(D/'proof/authored-two-distinct-ceramic-source.json'));receipt=json.load(open(D/'proof/actual-native-ceramic-validation.json'));raw=Path(os.environ['CERAMIC_NATIVE_ARRAYS']).read_bytes();assert hashlib.sha256(raw).hexdigest()==receipt['native_arrays_sha256'];native=json.loads(raw)
def topo(v,f):
 edges=collections.defaultdict(list)
 for q in f:
  for a,b in zip(q,np.roll(q,-1)):edges[tuple(sorted((a,b)))].append(a<b)
 closed=all(len(v)==2 and v[0]!=v[1]for v in edges.values())
 return {'actual_closed_oriented_edge_count':len(edges),'actual_all_edges_opposite_two_incident':closed,'Euler':len(v)-len(edges)+len(f),'actual_oriented_volume_m3':float(np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6)}
rows=[];checks=[]
def rec(n,ok,obs):checks.append({'name':n,'pass':bool(ok),'observed':obs})
for q in cfg['assets']:
 aid=q['asset_id'];root=assets/'02'/aid/'r1-native-source-draft'/'production'
 for r in q['actual_source_meshes']:
  p=root/r['source_file'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'];v=[];uv=[];F=[]
  for line in b.decode().splitlines():
   if line.startswith('v '):v.append(list(map(float,line.split()[1:])))
   elif line.startswith('vt '):uv.append(list(map(float,line.split()[1:])))
   elif line.startswith('f '):F.append([[int(a)-1 for a in x.split('/')]for x in line.split()[1:]])
  V=np.array(v);UV=np.array(uv);f=np.array(F);vf=f[:,:,0];uvf=f[:,:,1];u,idx=np.unique(V,axis=0,return_inverse=True)
  nn=native[aid][r['lod']][r['part']];nv=np.array(nn['native_vertices']);ni=np.array(nn['native_indices']);nu=np.array(nn['native_uv']);dist,near=cKDTree(u).query(nv);back=cKDTree(nv).query(u)[0]
  rec(aid+'/'+r['lod']+'/'+r['part']+' native coordinates exact serialized positions within 0.2µm',dist.max()<2e-7 and back.max()<2e-7,[float(dist.max()),float(back.max())])
  ca=collections.Counter(tuple(sorted(t))for t in idx[vf]);cb=collections.Counter(tuple(sorted(t))for t in near[ni]);rec(aid+'/'+r['lod']+'/'+r['part']+' actual coordinate triangle multiset exact',ca==cb,[len(vf),len(ni)])
  source_topo=topo(u,idx[vf]);native_topo=topo(u,near[ni]);rec(aid+'/'+r['lod']+'/'+r['part']+' independent actual serialized and native closed topology, Euler 2',source_topo['actual_all_edges_opposite_two_incident']and native_topo['actual_all_edges_opposite_two_incident']and source_topo['Euler']==2 and native_topo['Euler']==2,[source_topo,native_topo])
  source_faces=collections.defaultdict(list)
  for i,t in enumerate(idx[vf]):source_faces[tuple(sorted(t))].append(i)
  mx=0.;bad=0
  for i,t in enumerate(near[ni]):
   k=tuple(sorted(t));opts=source_faces[k]
   if not opts:bad+=1;continue
   match=opts.pop();source_uv=UV[uvf[match]].copy();source_uv[:,1]=1.-source_uv[:,1];mapping={int(v):source_uv[j]for j,v in enumerate(idx[vf[match]])}
   for ix,vid in enumerate(t):
    delta=np.max(abs(nu[ni[i,ix]]-mapping[int(vid)]));mx=max(mx,float(delta));bad+=delta>2e-7
  rec(aid+'/'+r['lod']+'/'+r['part']+' actual original per-corner native UV role coordinates exact including OBJ V flip',bad==0 and not any(source_faces.values()),[float(mx),int(bad),len(ni)*3])
  rows.append({'asset':aid,'lod':r['lod'],'part':r['part'],'source_triangles':len(vf),'native_triangles':len(ni),'source_topology':source_topo,'native_topology':native_topo,'source_native_coordinate_max_error_m':float(max(dist.max(),back.max())),'native_UV_max_error':float(mx),'native_UV_corner_count':len(ni)*3})
out={'scope':'Independent actual original serialized source to native coordinate triangles, closed topology and exact guarded UV correspondence. No actual optics or performance approval.','native_array_sha256':hashlib.sha256(raw).hexdigest(),'checks_total':len(checks),'checks_failed':sum(not x['pass'] for x in checks),'checks':checks,'actual_meshes':rows}
(D/'proof/actual-independent-native-ceramic-source-correspondence.json').write_text(json.dumps(out,indent=2)+'\n');print('independent actual',out['checks_total'],out['checks_failed'],[(x['asset'],x['lod'],x['part'],x['source_native_coordinate_max_error_m'],x['native_UV_max_error'])for x in rows]);assert out['checks_failed']==0
