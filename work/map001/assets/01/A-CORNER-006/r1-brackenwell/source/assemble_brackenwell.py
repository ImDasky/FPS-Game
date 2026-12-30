"""Stage isolated actual source fixture. Prior actual original donor refs locked; no duplicate donor shipping."""
from pathlib import Path
import sys,json,hashlib,shutil
D=Path(__file__).resolve().parents[1];N=D/'native';stock,host=map(Path,sys.argv[1:3]);assert not host.exists();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();lk=json.loads((D/'source/existing-stock-lock.json').read_text());assert all(sha(stock/p)==v['sha256']for p,v in lk['files'].items())
for p in stock.rglob('*'):
 if not p.is_file():continue
 q=p.relative_to(stock)
 if '.godot'in q.parts or p.suffix=='.log':continue
 dest=host/q;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
j=json.loads((N/'geometry.json').read_text());p='[gd_scene format=3]\n[ext_resource type="Material" path="res://MAT_URB_Plaster_Painted_001.tres" id="plaster"]\n[ext_resource type="Material" path="res://assets/map001/architecture/A-INT-008/Briarwell/MAT_URB_BriarwellWood092Varnish_008.tres" id="wood"]\n'
for name,r in j['roles'].items():p+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{name}"]\n'
# Nominal box proxy footprints exactly meet original endpoints. Two rectangles tile each L strip, no corner overlap volume within each nominal strip.
shapes=[]
for group,d0,d1,y0,y1 in [('Core',0.,.15,0.,3.),('Skirt',.148,.166,0.,.09),('Cap',.148,.176,.9735,1.0245)]:
 for i,(x0,x1,z0,z1)in enumerate([(0.,.5-d0,d0,d1),(.5-d1,.5-d0,d1,.5)]):
  nm=group+str(i);size=(x1-x0,y1-y0,z1-z0);at=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);shapes.append((nm,at));p+=f'[sub_resource type="BoxShape3D" id="{nm}"]\nsize = Vector3({",".join(str(round(v,8))for v in size)})\n'
p+='[node name="BrackenwellReentrantDadoCorner006" type="Node3D"]\nmetadata/asset_id = "A-CORNER-006"\nmetadata/usage = "Original 0.5m reentrant physical dado corner; static original modular trim nominal sockets, no real construction. Room-facing +Z incoming and -X outgoing."\n'
for tier in ['Near','Far']:
 p+=f'[node name="{tier}" type="Node3D" parent="."]\n'
 for role,material in [('Plaster','plaster'),('Wood','wood')]:
  p+=f'[node name="{role}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{role+tier}")\nmaterial_override = ExtResource("{material}")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 5.0\n'
p+='[node name="Core" type="MeshInstance3D" parent="."]\nmesh = ExtResource("Core")\nmaterial_override = ExtResource("plaster")\n[node name="StaticCorner" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
for nm,at in shapes:p+=f'[node name="{nm}" type="CollisionShape3D" parent="StaticCorner"]\nposition = Vector3({",".join(str(round(v,8))for v in at)})\nshape = SubResource("{nm}")\n'
prefab='PF_URB_BrackenwellReentrantDadoCorner_006.tscn';(N/prefab).write_text(p);dest=host/'assets/map001/architecture/A-CORNER-006/Brackenwell';dest.mkdir(parents=True)
for q in N.iterdir():
 if q.suffix in ['.obj','.tscn','.import']:shutil.copy2(q,dest/q.name)
s='''[gd_scene format=3]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-CORNER-006/Brackenwell/PF_URB_BrackenwellReentrantDadoCorner_006.tscn" id="new"]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-INT-008/Briarwell/PF_URB_BriarwellWainscotPartition_008.tscn" id="wall"]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-ROOF-003/Kirkstead/PF_URB_KirksteadLayeredRoof_003.tscn" id="roof"]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn" id="floor"]
[node name="BrackenwellOriginalBriarwellReceiver" type="Node3D"]
metadata/scope = "Two original intact 2m walls and one new corner; actual existing roof/floor datum; intentionally open diagnostic L, not prior failed room correction."
[node name="Incoming" parent="." instance=ExtResource("wall")]
position = Vector3(0.05,-3.16,0.15)
[node name="Brackenwell" parent="." instance=ExtResource("new")]
position = Vector3(2.05,-3.16,0.15)
[node name="Outgoing" parent="." instance=ExtResource("wall")]
position = Vector3(2.55,-3.16,0.65)
rotation = Vector3(0,-1.570796327,0)
[node name="ExistingRoof" parent="." instance=ExtResource("roof")]
'''
for x in range(2):
 for z in range(2):s+=f'[node name="Floor{x}_{z}" parent="." instance=ExtResource("floor")]\nposition = Vector3({2*x},-3.16,{2*z})\n'
# True looking into the reentrant inside corner; eye close to old furniture height convention.
for name,at,tgt,fov in [('Eye',(1.2,-1.61,1.75),(2.28,-1.93,.38),60),('JointEye',(1.82,-2.20,.86),(2.09,-2.25,.32),52),('CornerEye',(1.93,-2.23,.85),(2.38,-2.30,.32),52),('OutgoingEye',(1.86,-2.23,1.12),(2.40,-2.24,.68),49)]:
 import math
 p=[b-a for a,b in zip(at,tgt)];rot=(math.atan2(p[1],math.hypot(p[0],p[2])),math.atan2(-p[0],-p[2]),0.)
 s+=f'[node name="{name}" type="Camera3D" parent="."]\nposition = Vector3({",".join(str(round(v,8))for v in at)})\nrotation = Vector3({",".join(str(round(v,8))for v in rot)})\nfov = {fov}.0\nnear = 0.025\nfar = 36.0\n'
f='PF_BrackenwellOriginalBriarwellReceiver_006.tscn';(D/'fixtures'/f).write_text(s);(host/f).write_text(s);print('staged',len(lk['files']),'unchanged original file bodies and 5 new meshes')
