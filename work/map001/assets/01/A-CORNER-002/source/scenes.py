from pathlib import Path
from math import *
s=Path(__file__).resolve().parent;d=s/'native'
def vec(p):return 'Vector3('+','.join(f'{v:.6f}' for v in p)+')'
def mesh(fn,part,lod):
 return '[gd_resource type="PrimitiveMesh" load_steps=2 format=3]\n[ext_resource type="Script" path="rounded_return.gd" id="author"]\n[resource]\nscript = ExtResource("author")\npart = '+str(part)+'\ndistant = '+str(lod).lower()+'\n'
names=['OuterBullnose','InnerCove','StudChannels'];parts={}
for i,n in enumerate(names):
 for l in [0,1] if i<2 else [0]:
  fn=f'SM_URB_RoundedReturn_{n}'+('_LOD1' if l else '')+'_002.tres';(d/fn).write_text(mesh(fn,i,l==1));parts[n+str(l)]=fn
A=['[gd_scene format=3]']+[f'[ext_resource type="PrimitiveMesh" path="{fn}" id="{k}"]' for k,fn in parts.items()]+['[ext_resource type="Material" path="res://MAT_URB_Plaster_Painted_001.tres" id="plaster"]','[ext_resource type="Material" path="res://assets/map001/architecture/A-INT-003/MAT_URB_Hidden_Primed_Channel_003.tres" id="rail"]']
# Outside facing concave floor-plan shape split into 7 convex horizontal bands; actual end sockets stay full width.
rows=[]
for it in range(9):
 if it==0:aa=(0,.15);bb=(0,0)
 elif it==8:aa=(.50,-.50);bb=(.35,-.5)
 else:
  a=(it-1)/6*pi/2;aa=(.473+.027*sin(a),.123+.027*cos(a));bb=(.344+.006*sin(a),-.006+.006*cos(a))
 rows.append([aa,bb])
for i in range(len(rows)-1):
 p=[*rows[i],*rows[i+1]];arr=[v for h in (0,3) for x,z in p for v in (x,h,z)]
 A+=['[sub_resource type="ConvexPolygonShape3D" id="C'+str(i)+'"]','points = PackedVector3Array('+','.join(f'{v:.8f}' for v in arr)+')']
A+=['[node name="RoundedInteriorReturn" type="Node3D"]','metadata/asset_id = "A-CORNER-002"','metadata/convention = "Horizontal entry at (0,0,0)..(0,0,.15) toward +X; turn to -Z; exit (.35,0,-.5)..(.50,0,-.5); 3m floor. No live-map changes."']
for l,lev in enumerate(('Near','Far')):
 A+=['[node name="'+lev+'" type="Node3D" parent="."]']
 for i,n in enumerate(names):
  A+=[f'[node name="{n}" type="MeshInstance3D" parent="{lev}"]',f'mesh=ExtResource("{n}{l if i<2 else 0}")',f'material_override=ExtResource("{ "plaster" if i<2 else "rail"}")',('visibility_range_end = 11.0' if l==0 else 'visibility_range_begin = 11.0')]
A+=['[node name="WallCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
for i in range(len(rows)-1):A+=[f'[node name="Slice{i}" type="CollisionShape3D" parent="WallCollision"]',f'shape=SubResource("C{i}")']
f='PF_URB_Rounded_Interior_Return_002.tscn';(d/f).write_text('\n'.join(A)+'\n')
B=['[gd_scene format=3]',f'[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-CORNER-002/{f}" id="turn"]','[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn" id="straight"]','[ext_resource type="Script" path="apply_receiver_phase.gd" id="phase"]','[node name="ServiceRoomCornerWing" type="Node3D"]','script=ExtResource("phase")','[node name="Turn" parent="." instance=ExtResource("turn")]','[node name="Incoming" parent="." instance=ExtResource("straight")]','position = Vector3(-2,0,0)','[node name="Outgoing" parent="." instance=ExtResource("straight")]','position = Vector3(0.35,0,-0.50)','rotation = Vector3(0,1.570796327,0)']
(s/'fixtures/PF_URB_Rounded_Return_Two_Prior_Walls_002.tscn').write_text('\n'.join(B)+'\n')
