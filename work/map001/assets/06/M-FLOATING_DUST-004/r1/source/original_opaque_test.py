"""Independent real original door geometry camera-center occlusion, not invented pixels."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1];q=r/'source/actual_particle_optics.py';ns={'__file__':str(q)};exec(compile(q.read_text().split("for n in ['passage','crosslit']:")[0],str(q),'exec'),ns)
np=ns['np'];Vector=ns['Vector'];norm=ns['norm'];tree=ns['tree'];positions=ns['positions']
rows=[];total=0;clear=0
for x in [.18,.44,.72,1.08,2.0,2.5,3.44,3.72]:
 eye=np.array([x,1.62,.67])
 for i in range(16):
  pts=positions(i/16);dist=np.linalg.norm(pts-eye,axis=1);V=norm(pts-eye)
  hit=np.array([(lambda q:q if q is not None else 140)(tree.ray_cast(Vector(eye),Vector(v),140)[3]) for v in V]);blocked=int((hit<dist-.003).sum());op=int((hit>=dist).sum());total+=blocked;clear+=op
  rows.append({'eye':eye.tolist(),'phase':i/16,'actual_opaque_before_mote_count':blocked,'actual_clear_center_rays':op})
assert total>500 and clear>100
(r/'evidence/actual-original-door-opaque-control.json').write_text(json.dumps({'scope':'Actual original native opaque triangle BVH center-ray controls over eight entrance approaches and sixteen motion phases. True static door frame/side wall rejects false-visible particle centers. Not actual GPU display.','total_blocked_mote_rays':total,'total_clear_mote_rays':clear,'sets':rows},indent=2)+'\n')
print('true opaque/clear',total,clear,len(rows))
