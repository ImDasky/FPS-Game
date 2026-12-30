"""Compare actual original and revised exported source vertices in matching registered order, retaining the previous source and exact same topology. Not a render or art-quality estimate."""
from pathlib import Path
import numpy as np,json
p=Path(__file__).resolve().parents[1];base=p.parent/'r1'
def load(root,tier):
 v=[];f=[]
 for l in (root/'production/meshes'/f'SM_URB_Farthill_{tier}.obj').read_text().splitlines():
  if l.startswith('v '):v.append([float(x)for x in l.split()[1:]])
  if l.startswith('f '):f.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
 return np.array(v),np.array(f)
result={}
for tier,n,m in [('Near',30,32),('Far',16,16)]:
 a,fa=load(base,tier);b,fb=load(p,tier);assert fa.shape==fb.shape and np.array_equal(fa,fb);assert a.shape==b.shape;n0=(m+1)*(n+1);pr=2*(m+n);arr=(b-a)*1000
 fl=a[:n0];fr=b[:n0];profile_set=np.array([j*(n+1)+k for j in range(m+1)for k in range(n+1)if j/m<=.88]);moved_from_upper=np.sum(abs(arr[:n0,1])>.01);assert np.max(np.abs((fr-fl)[profile_set,1:]))<1e-9 # lower surface profile and sampled actual photo height remain exact.
 fronts=np.array([j*(n+1)for j in range(m+1)] + [j*(n+1)+n for j in range(m+1)]);local_x=arr[fronts,0];band=arr[2*n0:];r={'same_indexed_triangles':len(fa),'same_actual_source_vertex_order':len(a),'lower_profile_yz_unchanged_count':len(profile_set),'lower_profile_yz_max_delta_mm':float(np.max(np.abs((fr-fl)[profile_set,1:]))*1000),'physical_broken_flank_max_lateral_change_mm':float(np.max(abs(local_x))),'upper_front_vertices_physically_lowered_gt_0_01mm':int(moved_from_upper),'max_top_fracture_y_offset_mm':float(np.max(np.abs(arr[:n0,1]))),'intermediate_actual_body_wall_edge_band_vertices_changed_gt_0_01mm':int(np.sum(np.linalg.norm(band,axis=1)>.01))};result[tier]=r
(p/'proof/actual-source-geometry-comparison.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
