"""Negative true opaque-door camera center rays for decorative actual native captured glint meshes."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1];f=r/'source/actual_native_glint_optics.py';ns={'__file__':str(f)};exec(compile(f.read_text().split("for n in ['street','side']:")[0],str(f),'exec'),ns)
np=ns['np'];tree=ns['tree'];Vector=ns['Vector'];norm=ns['norm'];frames=ns['frames']
rows=[];total=0;clear=0
for x in [.28,.54,.87,1.12,1.8,2.3,3.1]:
 eye=np.array([x,1.62,-1.42])
 for f in frames[::10]:
  a=[np.asarray(q['world'][3]) for q in f['native_mesh_instances'] if q['opacity']>.05]
  if not a:continue
  D=np.array(a)-eye;dist=np.linalg.norm(D,axis=1);V=norm(D);h=np.array([(lambda d:d if d is not None else 140.)(tree.ray_cast(Vector(eye),Vector(q),140)[3]) for q in V])
  blocked=int((h<dist-.02).sum());ok=int((h>dist).sum());total+=blocked;clear+=ok;rows.append({'actual_eye_xyz':eye.tolist(),'phase':f['phase'],'actual_opaque_blocked':blocked,'actual_clear':ok})
assert total>100 and clear>50
(r/'evidence/actual-original-wall-opaque-negative.json').write_text(json.dumps({'scope':'True original Wicklow opaque native mesh-array geometry rejects deliberately wrong visibility of real captured 3D glints from inside solid pier. Center ray control not screenshot.','actual_rejects':total,'clear_controls':clear,'sets':rows},indent=2)+'\n')
print('actual true wall glint center negatives',total,'clear',clear)
