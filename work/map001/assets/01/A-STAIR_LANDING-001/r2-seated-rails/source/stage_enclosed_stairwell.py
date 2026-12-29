"""Actual prior 2m room walls as optional visual-only test context. No new asset count or gameplay modifications."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parents[1];H=Path(sys.argv[1]);F=D/'fixtures'
s=(F/'PF_MarwickR2OriginalFloorFixture_001.tscn').read_text();p=s.index('[node name')
path='res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn';assert(H/path.removeprefix('res://')).is_file()
s=s[:p]+f'[ext_resource type="PackedScene" path="{path}" id="actualwall"]\n'+s[p:]
for level in [0,1]:
 y=3*level
 for i,z in enumerate([.5,-1.5]):
  s+=f'\n[node name="ExistingLeftWall{level}_{i}" parent="." instance=ExtResource("actualwall")]\nposition = Vector3(-0.15,{y},{z})\nrotation = Vector3(0,1.570796327,0)\n'
 for i,z in enumerate([-3.5,-1.5]):
  s+=f'\n[node name="ExistingRightWall{level}_{i}" parent="." instance=ExtResource("actualwall")]\nposition = Vector3(2.65,{y},{z})\nrotation = Vector3(0,-1.570796327,0)\n'
 for i,x in enumerate([-.15,1.85]):
  s+=f'\n[node name="ExistingRearWall{level}_{i}" parent="." instance=ExtResource("actualwall")]\nposition = Vector3({x},{y},-3.65)\n'
s+='\n[node name="DiagnosticPractical" type="OmniLight3D" parent="."]\nposition = Vector3(0.72,4.65,0.65)\nlight_energy = 1.8\nomni_range = 8.0\nshadow_enabled = true\n'
pos=(.53,.84,-.62);tgt=(.107,.51,-.70);d=[b-a for a,b in zip(pos,tgt)];rot=(math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0)
s+='\n[node name="RailBaseEye" type="Camera3D" parent="."]\nposition = Vector3'+str(pos)+'\nrotation = Vector3'+str(rot)+'\nfov = 48\nnear = 0.025\nfar = 50.0\n'
name='PF_MarwickEnclosedStairwellFixture_001.tscn';(F/name).write_text(s);(H/name).write_text(s)
