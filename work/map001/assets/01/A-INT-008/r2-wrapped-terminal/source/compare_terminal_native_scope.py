"""Independent comparison of exact actual native Godot geometry/material/camera buffers by scene path.
Usage: python compare_terminal_native_scope.py <R1 array dump> <R2 array dump>.
"""
from pathlib import Path
import json,sys
d1,d2=map(Path,sys.argv[1:]);a,b=[json.loads((d/'native-geometry-manifest.json').read_text()) for d in [d1,d2]]
assert a['cameras']==b['cameras'];assert a['materials']==b['materials']
A={x['path']:x for x in a['objects']};B={x['path']:x for x in b['objects']};assert A.keys()==B.keys()
changed=[];matched=[];samebuffer=0;rangechange={}
for n,x in A.items():
 y=B[n];assert x['world']==y['world'] and len(x['parts'])==len(y['parts'])
 if x['range_m_from_actual_street_eye']!=y['range_m_from_actual_street_eye']:
  assert n=='Terminal/ReturnWood';rangechange[n]=[x['range_m_from_actual_street_eye'],y['range_m_from_actual_street_eye']]
 same=True
 for (k,h),(k2,h2) in zip(x['parts'],y['parts']):
  assert h==h2
  for e in ['.xyz','.norm','.uv','.idx']:
   if (d1/(k+e)).read_bytes()!=(d2/(k2+e)).read_bytes():same=False
   else:samebuffer+=1
 if same:matched.append(n)
 else:changed.append(n)
assert changed==['Terminal/ReturnWood'],changed
scope={"scope":"Actual native Godot geometry/material/camera buffer readback compared independently by scene path. All non-target placements and four buffer types byte-identical, same transforms and original actual camera/light scene placement. R2 only Terminal/ReturnWood changed. AABB center distance naturally changes for target geometry; placement itself exact.","unchanged_placements":matched,"changed_placements":changed,"target_aabb_range_change_m":rangechange,"actual_camera_count":len(a['cameras']),"actual_material_instances":len(a['materials']),"equal_buffer_comparisons":samebuffer}
print(json.dumps(scope,indent=2))
