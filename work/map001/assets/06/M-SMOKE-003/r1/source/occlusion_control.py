"""Actual original wall blocking test; ray receipt only, not a fabricated image."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
q=r/'source/optical_room.py';ns={'__file__':str(q)};src=q.read_text().split("for n in ['alcove','doorway']:")[0];exec(compile(src,str(q),'exec'),ns)
np=ns['np'];tree=ns['tree'];Vector=ns['Vector'];P=ns['P'];transport=ns['transport'];norm=ns['norm']
results=[]
for x in [.10,.26,.43,.59,.76]:
 eye=np.array([x,1.62,.61]);targets=np.array([[a,y,z] for a in np.linspace(.72,1.78,31) for y in np.linspace(1.20,1.85,17) for z in [-3.43,-3.67]])
 V=norm(targets-eye);depth=np.array([(lambda v:v if v is not None else 50.)(tree.ray_cast(Vector(eye),Vector(d),50)[3]) for d in V])
 for phase in [.08,.25,.42,.56,.75,.91]:
  correct,_=transport(eye-P,V,depth,phase);wrong,_=transport(eye-P,V,np.full(len(V),50.),phase)
  ctrl=(wrong>.01)&(depth<.9)
  if ctrl.any():
   assert np.max(correct[ctrl])<1e-9
   results.append({'actual_eye_xyz':eye.tolist(),'phase':phase,'wrong_visible_rays_gt_1pct':int(ctrl.sum()),'max_correct_opacity':float(correct[ctrl].max()),'nearest_opaque_hit_m':float(depth[ctrl].min()),'farthest_opaque_hit_m':float(depth[ctrl].max())})
count=sum(x['wrong_visible_rays_gt_1pct'] for x in results)
assert count>500 and len(results)>15
f=r/'evidence/actual-wall-occlusion-negative.json';f.write_text(json.dumps({'scope':'Exact original Wicklow opaque mesh triangle intersections for actual x=.10-.76 left side approaches; independent wrong-depth controls. No screenshot claim.','blocked_rays':count,'samples':results},indent=2)+'\n');print(count,'actual opaque-wall rejects',len(results),'sets')
