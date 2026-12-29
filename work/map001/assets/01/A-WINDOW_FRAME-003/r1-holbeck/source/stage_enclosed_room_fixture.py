"""Only additional diagnostic context: genuine pre-existing Map001 room assets behind the actual panes."""
from pathlib import Path
import sys,shutil
D=Path(__file__).resolve().parents[1];H=Path(sys.argv[1]);F=D/'fixtures'
s=(F/'PF_HolbeckNativeOpeningFixture_003.tscn').read_text()
p=s.index('[node name')
m={
'wall':'res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn',
'floor':'res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn',
'desk':'res://Map001/Props/C-TABLE-005/PF_ElsenWritingTable.tscn',
'chair':'res://Map001/Props/C-CHAIR-003/PF_IdraOccasionalChair.tscn'}
for k,u in m.items():assert(H/u.removeprefix('res://')).is_file(),u
s=s[:p]+''.join(f'[ext_resource type="PackedScene" path="{x}" id="{k}"]\n'for k,x in m.items())+s[p:]
for name,kind,pos,rot in [('ExistingRearPartition','wall',(-.4,-.86,-2.2),(0,0,0)),('ExistingRearPartitionLeft','wall',(-2.4,-.86,-2.2),(0,0,0)),('ExistingRearPartitionRight','wall',(1.6,-.86,-2.2),(0,0,0)),('ExistingLeftReturn','wall',(-.7,-.86,-.25),(0,1.57079632679,0)),('ExistingRightReturn','wall',(1.78,-.86,-2.25),(0,-1.57079632679,0)),('ExistingRowanFloor','floor',(-.4,-.86,-2.2),(0,0,0)),('ExistingRowanFloorLeft','floor',(-2.4,-.86,-2.2),(0,0,0)),('ExistingElsenDesk','desk',(.34,-.86,-1.58),(0,0,0)),('ExistingIdraChair','chair',(.90,-.86,-1.0),(0,3.141592653,0))]:
 s+=f'\n[node name="{name}" parent="." instance=ExtResource("{kind}")]\nposition = Vector3{pos}\nrotation = Vector3{rot}\n'
s=s.replace('Vector3(','Vector3(')
fn='PF_HolbeckEnclosedRoomFixture_003.tscn';(F/fn).write_text(s);(H/fn).write_text(s)
