"""Author the editable native Godot assembly itself; no duplicated or new mesh assets."""
from pathlib import Path
import json,math
p=Path(__file__).resolve().parents[1]; j=json.loads((p/'author/layout.json').read_text())
s=['[gd_scene load_steps=4 format=3]']
for i,q in enumerate(j['components']):s.append(f'[ext_resource type="PackedScene" path="../../../{q["scene"].split("/",1)[1]}" id="{i+1}"]')
s.extend(['[node name="Hedgemill_CurbsideLitter" type="Node3D"]','metadata/asset_id = "F-MIXED_GARBAGE-001"','metadata/revision = "R1 distinct actual three-component referencing curbside composition"','metadata/use = "Static nonblocking decorative cluster, local grade pivot zero; no support collider, scene only."','metadata/approval = "Held source components; not integrated."'])
for i,q in enumerate(j['components']):
 a=math.radians(q['yaw_deg']); c=math.cos(a); d=math.sin(a); pos=q['local_position_m']
 # Godot basis has +x -> -z under positive Y rotation.
 fmt=', '.join(f'{x:.10f}'for x in [c,0,d,0,1,0,-d,0,c,*pos])
 s.extend([f'[node name="{q["name"]}" parent="." instance=ExtResource("{i+1}")]','transform = Transform3D('+fmt+')'])
(p/'production/F-MIXED_GARBAGE-001.tscn').write_text('\n\n'.join(s[:4])+'\n\n'+'\n'.join(s[4:])+'\n')
