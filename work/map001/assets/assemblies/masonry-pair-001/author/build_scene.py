from pathlib import Path
import json,math
p=Path(__file__).resolve().parents[1];r=json.load(open(p/'author/layout.json'));s=['[gd_scene load_steps=3 format=3]']
for i,q in enumerate(r['components']):s.append(f'[ext_resource type="PackedScene" path="../../../{q["source_scene"]}" id="{i+1}"]')
s+=['[node name="Map001SupplementaryMasonryPair" type="Node3D"]','metadata/support_id = "MAP001-SUPPORT-MASONRY-PAIR-001"','metadata/counts_toward_baseline = false','metadata/use = "Original archived held source pair; only reusable decoration placement fixture, grade pivot zero; no new mesh, texture, collider, or gameplay. Not integrated."']
for i,q in enumerate(r['components']):
 a=math.radians(q['yaw_deg']);c,d=math.cos(a),math.sin(a);values=[c,0,d,0,1,0,-d,0,c,*q['local_position_m']];s+=[f'[node name="{q["name"]}" parent="." instance=ExtResource("{i+1}")]','transform = Transform3D('+', '.join(f'{x:.10f}'for x in values)+')']
(p/'production/PF_Map001_SupplementaryMasonryPair_001.tscn').write_text('\n\n'.join(s)+'\n')
