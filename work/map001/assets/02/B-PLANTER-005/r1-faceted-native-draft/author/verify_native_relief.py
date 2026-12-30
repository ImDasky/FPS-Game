"""Independent actual imported native source and matched zero-height control vertex correspondence, exact serialized source triangles/control topology and actual physically displaced vectors with fixed ground sole. No rendering."""
from pathlib import Path
import json,os,hashlib,collections,numpy as np
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1];cfg=json.load(open(P/'proof/authored-geometry.json'));ctrl=json.load(open(P/'proof/actual-control-source-hashes.json'));receipt=json.load(open(P/'proof/actual-native-planter-validation.json'));r0=json.load(open(os.environ['PLANTER_NATIVE_TEMP_RESULT']));root=Path(r0['host']);control=Path(r0['control_source']);raw=(root/'actual-native-arrays.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==receipt['actual_native_array_export_sha256'];native=json.loads(raw);out={}
def parse(p,sha):
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==sha;V=[];F=[]
 for line in b.decode().splitlines():
  if line.startswith('v '):V.append(list(map(float,line.split()[1:4])))
  elif line.startswith('f '):F.append([int(a.split('/')[0])-1 for a in line.split()[1:]])
 return np.array(V),np.array(F)
def native_match(v,f,nv,nf):
 native=np.array(nv);faces=np.array(nf);unique,idx=np.unique(v,axis=0,return_inverse=True);di,ni=cKDTree(unique).query(native);back=cKDTree(native).query(unique)[0];assert di.max()<.0000002 and back.max()<.0000002
 a=collections.Counter(tuple(sorted(x))for x in idx[f]);b=collections.Counter(tuple(sorted(x))for x in ni[faces]);assert a==b
 nearest=cKDTree(native).query(v)[1];return native[nearest],{'native_to_serialized_source_max_m':float(di.max()),'serialized_source_to_native_max_m':float(back.max()),'exact_triangle_multiset':a==b,'actual_native_triangles':len(faces),'actual_native_vertices':len(native)}
for t,a in cfg['tiers'].items():
 p=P/'production/Map001/Props/B-PLANTER-005/meshes'/a['mesh_file'];q=control/ctrl[t]['mesh_file'];v,f=parse(p,a['mesh_sha256']);v0,f0=parse(q,ctrl[t]['mesh_sha256']);assert f.shape==f0.shape and np.array_equal(f,f0)and v.shape==v0.shape
 n=native[t];actual,r=native_match(v,f,n['actual_native_vertices'],n['actual_native_triangles']);actual0,r0=native_match(v0,f0,n['actual_control_vertices'],n['actual_control_triangles']);dv=actual-actual0;d0=v-v0;dd=np.linalg.norm(dv,axis=1);err=np.linalg.norm(dv-d0,axis=1);fixed=np.abs(v0[:,1])<1e-7
 assert dd.max()>.0005 and dd.max()<.002 and np.sum(dd>1e-5)>0 and err.max()<.0000003 and dd[fixed].max()<.0000002
 out[t]={'exact_authored_source_and_control_topology_identical':True,'actual_candidate_native_correspondence':r,'actual_zero_control_native_correspondence':r0,'actual_corresponding_native_physical_vertex_count':len(dd),'actual_native_physically_displaced_vertices_over_0p01mm':int(np.sum(dd>1e-5)),'actual_native_source_height_displacement_max_mm':float(dd.max()*1000.),'actual_native_source_height_displacement_mean_mm':float(dd.mean()*1000.),'actual_native_displacement_vector_vs_serialized_source_error_max_mm':float(err.max()*1000.),'actual_native_fixed_ground_sole_vertices':int(fixed.sum()),'actual_native_ground_sole_control_residual_mm':float(dd[fixed].max()*1000.)}
(P/'proof/actual-native-source-height-control-correspondence.json').write_text(json.dumps({'scope':'Exact actual imported source and matched zero-height control geometrical arrays, independent matching to original source serialized OBJ membership and actual displacement vectors; not texture or render simulation. No duplicate control mesh in production.','actual_native_array_export_sha256':hashlib.sha256(raw).hexdigest(),'tiers':out},indent=2)+'\n')
print([(t,x['actual_native_source_height_displacement_max_mm'],x['actual_native_physically_displaced_vertices_over_0p01mm'],x['actual_native_fixed_ground_sole_vertices'],x['actual_native_ground_sole_control_residual_mm'])for t,x in out.items()])
