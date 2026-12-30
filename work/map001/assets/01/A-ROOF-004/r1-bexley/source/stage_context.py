"""Optional read-only architecture context fixture assembled from preserved exact native Briarwell and Rowan reference bodies. Never copies them into delivered new asset; only a disposable Godot receiver."""
from pathlib import Path
import math,hashlib,json,sys
D=Path(__file__).resolve().parents[1];host,stock=map(Path,sys.argv[1:3]);L=json.loads((D/'source/context-receiver-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for p,e in L.items():
 src=stock/p;assert sha(src)==e['sha256'];dst=host/p;dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert dst.read_bytes()==src.read_bytes()
 else:dst.write_bytes(src.read_bytes())
 if Path(str(src)+'.import').is_file()and not Path(str(dst)+'.import').exists():Path(str(dst)+'.import').write_bytes(Path(str(src)+'.import').read_bytes())
p=D/'fixtures/PF_BexleyActualKirksteadReceiver_004.tscn';t=p.read_text();needle='[node name="BexleyActualRooflightJoin" type="Node3D"]'
refs='[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-INT-008/Briarwell/PF_URB_BriarwellWainscotPartition_008.tscn" id="wall"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn" id="floor"]\n'
assert t.count(needle)==1;t=t.replace(needle,refs+'[node name="BexleyOriginalRoomAndRoofStudy" type="Node3D"]')
vv=lambda a:'Vector3('+','.join(str(round(v,9))for v in a)+')'
# Original 2m ×3m partition below same exact roof datum; open diagnostic side intentionally retained to show the roof and room construction.
for i,(x,y,z,rot) in enumerate([(0,-3.16,0,0),(2,-3.16,0,0),(-.15,-3.16,4,math.pi/2),(-.15,-3.16,2,math.pi/2),(4,-3.16,4,math.pi),(2,-3.16,4,math.pi)]):
 t+=f'[node name="OriginalRoomPartition{i}" parent="." instance=ExtResource("wall")]\nposition = {vv((x,y,z))}\nrotation = {vv((0,rot,0))}\n'
for ix in range(2):
 for iz in range(2):
  t+=f'[node name="OriginalParquet{ix}_{iz}" parent="." instance=ExtResource("floor")]\nposition = {vv((2*ix,-3.16,2*iz))}\n'
for name,at,tgt,fov in [('RoomEye',(3.50,-1.61,.72),(1.85,-.10,2.10),65),('RoomOpenRoofEye',(3.28,1.55,.37),(1.97,.17,2.05),57),('RoomEdgeEye',(2.90,.60,1.12),(2.33,.27,1.80),55)]:
 q=[b-a for a,b in zip(at,tgt)];rot=(math.atan2(q[1],math.hypot(q[0],q[2])),math.atan2(-q[0],-q[2]),0);t+=f'[node name="{name}" type="Camera3D" parent="."]\nposition = {vv(at)}\nrotation = {vv(rot)}\nfov = {fov}\nnear = 0.025\nfar = 40.0\n'
name='PF_BexleyOriginalRoomAndRoofStudy.tscn';(D/'fixtures'/name).write_text(t);(host/name).write_text(t)
print('exact context',len(L))
