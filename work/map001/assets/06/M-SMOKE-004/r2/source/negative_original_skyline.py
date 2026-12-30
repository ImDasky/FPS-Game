"""True opaque skyline original-module geometry rejects corrected density; negative rays only, no fake screenshot."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1];q=r/'source/optical_skyline.py';ns={'__file__':str(q)};exec(compile(q.read_text().split("for n in ['street','offset']:")[0],str(q),'exec'),ns)
np=ns['np'];Vector=ns['Vector'];tree=ns['tree'];P=ns['P'];transport=ns['transport'];norm=ns['norm']
sets=[];total=0
for x in [14.,18.,22.,26.,30.]:
 eye=np.array([x,1.62,-92.])
 targets=np.array([[a,b,c] for a in np.linspace(-5.5,-.55,29) for b in np.linspace(9.75,11.08,9) for c in np.linspace(-45.3,-44.2,5)])
 V=norm(targets-eye);depth=np.array([(lambda t:t if t is not None else 140.)(tree.ray_cast(Vector(eye),Vector(v),140)[3]) for v in V]);far_bound=np.linalg.norm(eye-P)-5.9
 for phase in [0.,.17,.34,.51,.68,.85]:
  A,_=transport(eye-P,V,depth,phase);wrong,_=transport(eye-P,V,np.full(len(V),140.),phase)
  mask=(wrong>.012)&(depth<far_bound)
  if mask.any():
   assert max(A[mask])<1e-7
   ct=int(mask.sum());total+=ct;sets.append({'actual_eye_xyz':eye.tolist(),'phase':phase,'positive_wrong_depth_rays':ct,'corrected_max_alpha':float(max(A[mask])),'farthest_original_occluding_face_hit_m':float(max(depth[mask])),'conservative_nearest_volume_distance_m':float(far_bound)})
assert total>500
(r/'evidence/real_distant_original_module_occlusion_negative.json').write_text(json.dumps({'scope':'Actual original Ridgemere Far/Merrin mesh diagnostic skyline triangle intersections from distant opposite view. Not missing original historical J skyline. Deliberately wrong no-depth positive controls and proper corrected zero through intervening native original module geometry.','all_wrong_rays_rejected':total,'sets':sets},indent=2)+'\n')
print('woldmere actual skyline negative rejects',total,len(sets))
