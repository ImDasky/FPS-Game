"""Same-ID isolated source contrast correction. Shape/support/cap and original source stay unchanged."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1];p=r.parent/'r1';j=json.loads((p/'source/registration.json').read_text())
j.update(revision='R2',density=2.2,scene_linear_art_source=[.26,.24,.205],maximum_art_density=2.4,revision_reason='R1 authentic source changed only 311/57 pixels >1 display level and never >4; this controlled artistic response correction preserves original geometry, phase, alpha cap, native effect registration and actual room. This is dimensionless decorative art opacity, not real gas concentration.')
(r/'source/registration.json').write_text(json.dumps(j,indent=2)+'\n')
s=(p/'production/larkmere_seat_veil.gdshader').read_text().replace('uniform vec3 veil_source_linear=vec3(.19,.177,.155);','uniform vec3 veil_source_linear=vec3(.26,.24,.205);').replace('uniform float density=.87;','uniform float density=2.2;')
(r/'production/larkmere_seat_veil_r2.gdshader').write_text(s)
g=(p/'production/Larkmere.gd').read_text().replace('@export_range(0.0,1.2,0.01) var visual_density:float=.87','@export_range(0.0,2.4,0.01) var visual_density:float=2.2').replace('clampf(v,0.,1.2)','clampf(v,0.,2.4)')
assert 'var visual_density:float=2.2' in g and 'clampf(v,0.,2.4)' in g
(r/'production/LarkmereR2.gd').write_text(g)
t=(p/'production/PF_URB_LarkmereSeatVeil_003.tscn').read_text().replace('path="Larkmere.gd"','path="LarkmereR2.gd"').replace('path="larkmere_seat_veil.gdshader"','path="larkmere_seat_veil_r2.gdshader"').replace('Vector3(0.19,0.177,0.155)','Vector3(0.26,0.24,0.205)').replace('LarkmereSeatVeil003','LarkmereSeatVeil003R2')
(r/'production/PF_URB_LarkmereSeatVeil_003_R2.tscn').write_text(t)
s=(p/'inspection/native_room.gd').read_text().replace('res://larkmere/PF_URB_LarkmereSeatVeil_003.tscn','res://larkmere_r2/PF_URB_LarkmereSeatVeil_003_R2.tscn').replace('Vector3(.19,.177,.155)','Vector3(.26,.24,.205)').replace('get_shader_parameter("density")-.87','get_shader_parameter("density")-2.2').replace('a.visual_density=.87','a.visual_density=2.2')
(r/'inspection/native_room.gd').write_text(s)
