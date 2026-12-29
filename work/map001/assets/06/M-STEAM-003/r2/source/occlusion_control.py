"""Original passive ceiling solid-vs-open optical ray control. No real ventilation model, renderer image or gameplay claim."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1];q=r/'source/optical_seat.py';ns={'__file__':str(q)};exec(compile(q.read_text().split("for n in ['seat','entry']:")[0],str(q),'exec'),ns)
np=ns['np'];Vector=ns['Vector'];tree=ns['tree'];P=ns['P'];transport=ns['transport'];norm=ns['norm']
sets=[];total=0
for x in [1.72,1.85,2.18,2.32,2.46]:
 eye=np.array([x,3.45,-2.05])
 targets=np.array([[a,b,c] for a in np.linspace(2.0,2.46,25) for b in np.linspace(2.865,2.981,7) for c in np.linspace(-2.05,-1.86,9)])
 V=norm(targets-eye);depth=np.asarray([(lambda t:t if t is not None else 50.)(tree.ray_cast(Vector(eye),Vector(v),50)[3]) for v in V])
 for phase in [0.,.17,.34,.51,.68,.85]:
  A,_=transport(eye-P,V,depth,phase);wrong,_=transport(eye-P,V,np.full(len(V),50.),phase)
  mask=(wrong>.008)&(depth<.80)&((eye[1]+depth*V[:,1])>2.999)
  if mask.any():
   assert max(A[mask])<1e-6
   ct=int(mask.sum());total+=ct;sets.append({'actual_eye_xyz':eye.tolist(),'phase':phase,'positive_wrong_no_depth_rays':ct,'corrected_max_alpha':float(max(A[mask]))})
assert total>1000
(r/'evidence/actual-original-ceiling-opaque-controls.json').write_text(json.dumps({'basis':'Exact original actual native exported passive ceiling (nontransparent meshes) BVH above-slot viewpoints, analytical wisp source. Deliberately negative comparison with opacity cutoff removed. Data-only proof.','rejected_wrong_visibility_count':total,'sets':sets},indent=2)+'\n')
print('actual ceiling rejects',total,'sets',len(sets))
