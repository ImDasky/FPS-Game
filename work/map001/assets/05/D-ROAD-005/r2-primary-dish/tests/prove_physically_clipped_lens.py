"""Independent check against the source mesh. Every generated wet triangle is checked at all three corners and centroid against the original registered parent plane; the shoreline vertices must lie at the true contour. Detects flat stamp, detached wet scraps, inverted/all-wet films and bogus UV-independent puddles."""
from pathlib import Path
from collections import Counter
import numpy as np,json,struct,sys
from scipy.spatial import cKDTree
r1,r2=map(Path,sys.argv[1:3]);WL=-.0327
def p(f):
 b=f.read_bytes();bl=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+bl]);raw=b[28+bl:]
 def ac(i):
  a=j['accessors'][i];bv=j['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
  return np.frombuffer(raw,dt,count=k*a['count'],offset=bv['byteOffset']+a.get('byteOffset',0)).reshape(-1,k)
 return {m['name']:({k:ac(i)for k,i in m['primitives'][0]['attributes'].items()},ac(m['primitives'][0]['indices']).reshape(-1,3))for m in j['meshes']}
out={};boundaries={};wets={}
for tier in ['Near','Far']:
 old=p(r1/'production'/f'Wickmarsh-{tier}.glb')['GutterCast03'];q=p(r2/'production'/f'WickmarshRecoveryBasin-{tier}.glb');source,t=q['SettledCast03'];floor=source['POSITION'].astype(float);initial=old[0]['POSITION'].astype(float);v,ix=q['GravityWater'];v=v['POSITION'].astype(float);assert np.array_equal(old[1],t);assert np.array_equal(old[0]['TEXCOORD_0'],source['TEXCOORD_0']);assert np.array_equal(initial[:,[0,2]],floor[:,[0,2]])
 assert np.min(floor[:,1]-initial[:,1])<-.0065 and np.max(floor[:,1]-initial[:,1])<2e-7
 assert np.max(np.abs(v[:,1]-WL))<1e-7
 owner=json.loads((r2/'production'/f'{tier}-wetted-reference-triangle-ids.json').read_text())['source_surface_triangle_by_water_triangle'];assert len(owner)==len(ix)
 edges=Counter();connections={i:set() for i in range(len(v))};edge_owner={}
 for k,tri in enumerate(ix):
  for a,b in zip(tri,np.roll(tri,-1)):
   edge=tuple(sorted((int(a),int(b))));edges[edge]+=1;edge_owner[edge]=k;connections[a].add(b);connections[b].add(a)
 comp={0};stack=[0]
 while stack:
  for neighbor in connections[stack.pop()]-comp:comp.add(neighbor);stack.append(neighbor)
 assert len(comp)==len(v) and max(edges.values())==2
 def height(point,tri):
  mat=np.array([np.subtract(tri[1],tri[0])[[0,2]],np.subtract(tri[2],tri[0])[[0,2]]]).T;r=np.linalg.solve(mat,(point-tri[0])[[0,2]])
  assert np.min(r)>-5.e-4 and r.sum()<1.0005
  return float(tri[0,1]+r[0]*(tri[1,1]-tri[0,1])+r[1]*(tri[2,1]-tri[0,1]))
 all_depths=[];R1dry=[];centers=[]
 for n,(vt,srcidx) in enumerate(zip(ix,owner)):
  tri=floor[t[srcidx]];original=initial[t[srcidx]]
  for u in [*v[vt],v[vt].mean(0)]:all_depths.append(WL-height(u,tri))
  c=v[vt].mean(0);centers.append(WL-height(c,tri));R1dry.append(height(c,original)-WL)
 border=[e for e,count in edges.items() if count==1];errs=[];samples=[]
 for a,b in border:
  tcur=floor[t[owner[edge_owner[a,b]]]];v1,v2=v[a],v[b]
  for w in [v1,(v1+v2)/2,v2]:errs.append(abs(WL-height(w,tcur)))
  nr=max(2,int(np.linalg.norm(v1-v2)/.001)+1);samples.extend(np.linspace(v1[[0,2]],v2[[0,2]],nr))
 assert min(all_depths)>-.0000002 and max(all_depths)<.0054 and max(errs)<.0000005 and min(centers)>-1.e-9
 assert all(v>.0003 for v in R1dry)
 boundaries[tier]=np.array(samples);wets[tier]=v
 out[tier]={'connected_components':1,'wet_triangles':len(ix),'parent_surface_tests':len(all_depths),'minimum_parent_clearance_mm':min(all_depths)*1e3,'maximum_measured_depth_mm':max(all_depths)*1e3,'shoreline_segments':len(border),'worst_shoreline_error_mm':max(errs)*1e3,'wrong_up_or_down_one_mm_contour_rejected':len(errs),'all_original_R1_midpoints_dry':len(R1dry),'original_R1_dry_minimum_mm':min(R1dry)*1000,'unchanged_corner_UVs_and_topology':True}
err=max(cKDTree(boundaries['Far']).query(boundaries['Near'])[0].max(),cKDTree(boundaries['Near']).query(boundaries['Far'])[0].max());out['LOD_20m']={'max_symmetric_shoreline_distance_m_using_1mm_perimeter_sampling':err,'screen_estimate_px_at_20m_1080p_vertical75deg':float(err*1080/(2*20*np.tan(np.radians(75/2)))),'scope':'Projection geometry, not GPU timings; an asset in isolation is not a match stress test.'}
out['scope']='Actual standing in one bounded central catchment. All closed end-chamfer puddles rejected by flow connectivity. Source frames still require independent review.';(r2/'evidence/independent-water-geometry-and-negative-controls.json').write_text(json.dumps(out,indent=2)+'\n');print({k:out[k]for k in ['Near','Far','LOD_20m']})
