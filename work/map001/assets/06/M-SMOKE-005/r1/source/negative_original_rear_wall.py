"""Actual original blind Cresset brick rear wall, true opaque negative control for purely decorative bounded effect."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1];q=r/'source/optical_original_service.py';ns={'__file__':str(q)};exec(compile(q.read_text().split("for n in ['yard','offset']:")[0],str(q),'exec'),ns)
np=ns['np'];Vector=ns['Vector'];tree=ns['tree'];P=ns['P'];transport=ns['transport'];norm=ns['norm']
sets=[];total=0
for x in [.9,1.65,2.35,3.1,4.3]:
 eye=np.array([x,1.62,-18.])
 targets=np.array([[a,b,c] for a in np.linspace(1.29,2.49,25) for b in np.linspace(2.55,2.995,9) for c in np.linspace(-.64,.49,7)])
 V=norm(targets-eye);dep=np.array([(lambda t:t if t is not None else 140.)(tree.ray_cast(Vector(eye),Vector(v),140)[3]) for v in V])
 for phase in [0.,.17,.34,.51,.68,.85]:
  A,_=transport(eye-P,V,dep,phase);wrong,_=transport(eye-P,V,np.full(len(V),140.),phase)
  mask=(wrong>.012)&((eye[2]+dep*V[:,2])<-.68)&(dep<35.)
  if mask.any():
   assert max(A[mask])<1e-7
   ct=int(mask.sum());total+=ct;sets.append({'eye_xyz':eye.tolist(),'phase':phase,'wrong_visibility_rays':ct,'correct_actual_alpha_max':float(max(A[mask]))})
assert total>500
(r/'evidence/actual-original-backwall-negative.json').write_text(json.dumps({'scope':'Actual original Far Cresset physical receiver ray triangle cutoffs from behind blind brick wall, positive wrong-depth controls all zero when correct actual opaque cutoff used. Data-only, not native GPU.','total_actual_original_wall_rejections':total,'sets':sets},indent=2)+'\n')
print('actual original service rear-wall rejects',total,len(sets))
