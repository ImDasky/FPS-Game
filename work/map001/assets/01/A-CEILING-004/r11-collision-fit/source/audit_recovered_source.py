"""Cross-check exact regenerated source, manifold source edges, signed volume/topology, physical/UV finiteness, and separately reopened native vertex/index/UV/normal buffers before and after the collider-only change."""
from pathlib import Path
import json,hashlib,sys,collections
import numpy as np
Z=Path(__file__).resolve().parents[1];D=Z.parent/'r1-cairnwell';reg,before,after=map(Path,sys.argv[1:4]);output=Path(sys.argv[4]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
R={};fails=[]
for p in sorted((D/'native').glob('*.obj')):
 vs=[];uv=[];ix=[]
 for ln in p.read_text().splitlines():
  t=ln.split()
  if not t:continue
  if t[0]=='v':vs.append(list(map(float,t[1:])))
  elif t[0]=='vt':uv.append(list(map(float,t[1:])))
  elif t[0]=='f':ix.append([int(s.split('/')[0])-1 for s in t[1:]])
 v=np.array(vs);UV=np.array(uv);ix=np.array(ix);E=np.sort(np.vstack((ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]])),axis=1); edges,multiplicity=np.unique(E,axis=0,return_counts=True)
 xy=v[ix];twoa=np.linalg.norm(np.cross(xy[:,1]-xy[:,0],xy[:,2]-xy[:,0]),axis=1);vol=((xy[:,0]*np.cross(xy[:,1],xy[:,2])).sum(axis=1)).sum()/6.
 # Directional edge balance flags reversed faces even if incidence is two.
 directed=np.vstack((ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]));sign=np.where(directed[:,0]<directed[:,1],1,-1);dkey=np.sort(directed,axis=1);unused,inv=np.unique(dkey,axis=0,return_inverse=True);imb=np.bincount(inv,weights=sign)
 tests={'byte_identical_regeneration':(reg/p.name).read_bytes()==p.read_bytes(),'each_index_edge_incident_exactly_twice':bool((multiplicity==2).all()),'oriented_edge_balance':bool((imb==0).all()),'positive_volume':bool(vol>0),'finite_vertices_and_uv':bool(np.isfinite(v).all() and np.isfinite(UV).all()),'no_zero_area_faces':bool((twoa>1e-12).all())}
 R[p.name]={'tests':tests,'vertices':len(v),'indices_as_triangles':len(ix),'unique_edges':len(edges),'minimum_triangle_area_m2':float(twoa.min()/2),'volume_m3':float(vol),'aabb_m':[v.min(axis=0).tolist(),v.max(axis=0).tolist()],'sha256':sha(p)}
 fails.extend([p.name+': '+k for k,val in tests.items() if not val])
j=json.loads((D/'native/source-dimensions.json').read_text());allstock=sha(D/'native/source-dimensions.json')==sha(reg/'source-dimensions.json')
ids=[p.name for p in sorted(before.glob('native*'))if p.is_file()];equal={k:sha(before/k) for k in ids if sha(before/k)==sha(after/k)}; neq=sorted(set(ids)-set(equal))
if not allstock:fails.append('regenerated dimensional witness differs')
if neq:fails.append('corrected native buffers/metadata differ: '+str(neq))
a={'asset':'A-CEILING-004 Cairnwell R1→R1.1','source_meshes':R,'regenerated_dimensions_byte_identical':allstock,'native_array_before_after_identical':equal,'different_native_arrays':neq,'scan_height_source_sha256':j['source_height_sha256'],'units_note':'In legacy source-dimensions.json only the slab physical_y_p05_p95_mm field is in metres before mm conversion, despite its key. Multiply its values by 1000 for mm. Explicit min/max fields were already in mm. Native ray measurements in the fixtures report mm. Source regenerates unaltered.','failed':fails};output.write_text(json.dumps(a,indent=1)+'\n');print('Meshes',len(R),'native matching readback files',len(equal),'scan-derived source byte identical',allstock,'failures',fails)
if fails:sys.exit(4)
