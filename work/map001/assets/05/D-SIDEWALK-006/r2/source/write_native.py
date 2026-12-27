"""Emit native reusable scene. R4 surrounding finish and small K-METAL-001 zinc component
are shared dependencies, not new materials. Only the lid texture and small local patch setting are new."""
from pathlib import Path
r=Path(__file__).resolve().parents[1];P=r/'production'
def w(rel,txt):(P/rel).write_text(txt.strip()+'\n')
w('MAT_Larkspur_Aggregate.tres',"""[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="res://larkspur/maps/aggregate-color.png" id="c"]
[ext_resource type="Texture2D" path="res://larkspur/maps/aggregate-normalgl.png" id="n"]
[ext_resource type="Texture2D" path="res://larkspur/maps/aggregate-orm.png" id="o"]
[resource]
albedo_texture = ExtResource("c")
metallic = 0.0
roughness_texture = ExtResource("o")
roughness_texture_channel = 1
normal_enabled = true
normal_scale = 0.72
normal_texture = ExtResource("n")
ao_enabled = true
ao_texture = ExtResource("o")
ao_texture_channel = 0
texture_repeat = false
""")
w('MAT_Larkspur_BondedPatch.tres',"""[gd_resource type="StandardMaterial3D" load_steps=5 format=3]
[ext_resource type="Texture2D" path="res://textures/TEX_URB_Concrete_Cast_001_BaseColor.png" id="c"]
[ext_resource type="Texture2D" path="res://textures/TEX_URB_Concrete_Cast_001_NormalGL.png" id="n"]
[ext_resource type="Texture2D" path="res://textures/TEX_URB_Concrete_Cast_001_Roughness.png" id="r"]
[ext_resource type="Texture2D" path="res://textures/TEX_URB_Concrete_Cast_001_AO.png" id="a"]
[resource]
albedo_color = Color(0.89, 0.905, 0.902, 1)
albedo_texture = ExtResource("c")
metallic = 0.0
roughness_texture = ExtResource("r")
roughness_texture_channel = 0
normal_enabled = true
normal_scale = 0.62
normal_texture = ExtResource("n")
ao_enabled = true
ao_texture = ExtResource("a")
ao_texture_channel = 0
uv1_scale = Vector3(0.7142857,0.7142857,0.7142857)
uv1_triplanar = true
uv1_world_triplanar = true
""")
roles={'CastField':'MAT_URB_Sidewalk_ConcreteShared.tres','SeatedJoints':'MAT_URB_Sidewalk_Joint.tres','OldPatch':'larkspur/MAT_Larkspur_BondedPatch.tres','GalvanizedRim':'MAT_URB_Zinc_Weathered_001.tres','RemovableAggregate':'larkspur/MAT_Larkspur_Aggregate.tres','LidSockets':'MAT_URB_Zinc_Weathered_001.tres'}
lines=['[gd_scene format=3]','']
for name,mat in roles.items():
 for tier in ['Near','Far']:
  fmt='tres' if name in ['RemovableAggregate','LidSockets'] else 'obj';lines+=[f'[ext_resource type="ArrayMesh" path="res://larkspur/{name}-{tier}.{fmt}" id="{name}{tier}"]']
 lines+=[f'[ext_resource type="Material" path="res://{mat}" id="M{name}"]']
def box(name,x0,x1,t0,t1,bottom,top):
 return [name,(x1-x0,top-bottom,t1-t0),((x0+x1)/2,(top+bottom)/2,-(t0+t1)/2)]
cx,ct=1.13,2.96;xx,xt=.3275+.00205,.3735+.00205
ss=[box('WestWalk',.2,cx-xx,0,4,-.03,.100),box('EastWalk',cx+xx,2,0,4,-.03,.100),box('NorthWalk',cx-xx,cx+xx,0,ct-xt,-.03,.100),box('SouthWalk',cx-xx,cx+xx,ct+xt,4,-.03,.100),box('SleeveBase',cx-xx,cx+xx,ct-xt,ct+xt,.048,.052),box('LidProxy',cx-xx,cx+xx,ct-xt,ct+xt,.07160,.0983)]
v=lambda a:'Vector3('+', '.join(f'{x:.7f}'for x in a)+')'
for name,size,off in ss:lines+=['',f'[sub_resource type="BoxShape3D" id="{name}"]','size = '+v(size)]
lines+=['','[node name="LarkspurCourtInspectionBay" type="Node3D"]']
for tier in ['Near','Far']:
 lines+=['',f'[node name="{tier}" type="Node3D" parent="."]']
 for name in roles:
  parent=tier+"/RemovableAggregate" if name=="LidSockets" else tier
  lines+=['',f'[node name="{name}" type="MeshInstance3D" parent="{parent}"]',f'mesh = ExtResource("{name}{tier}")',f'material_override = ExtResource("M{name}")',f'visibility_range_begin = {0.0 if tier=="Near"else 13.0}',f'visibility_range_end = {13.0 if tier=="Near"else 85.0}']
lines+=['','[node name="WalkingField" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
for name,size,off in ss:lines+=['',f'[node name="{name}" type="CollisionShape3D" parent="WalkingField"]','position = '+v(off),f'shape = SubResource("{name}")']
w('D-SIDEWALK-006.tscn','\n'.join(lines))
