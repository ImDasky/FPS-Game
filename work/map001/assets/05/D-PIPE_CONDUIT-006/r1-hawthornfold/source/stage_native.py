"""Build the native reusable decoration and exact selected stock fixture; externally referenced original receiver bodies, no duplication in deliverables."""
from pathlib import Path
import json,sys
r=Path(sys.argv[1]);p=r/'production';reg=json.loads((p/'Hawthornfold-physical-register.json').read_text());refs=json.loads((r/'source/receiver-pins.json').read_text());t=reg['receiver_native_position'];v='Vector3('+','.join(str(i)for i in t)+')'
for role,(a,b,c,metal,rough) in reg['role_specs'].items():
 txt='[gd_resource type="StandardMaterial3D" load_steps=4 format=3]\n'
 for i,f in enumerate(['Base','Rough','Normal']):txt+=f'[ext_resource type="Texture2D" path="res://hawthornfold/finish/Hawthornfold_{f}.jpg" id="{i+1}"]\n'
 txt+=f'''
[resource]
albedo_color = Color({a},{b},{c},1)
albedo_texture = ExtResource("1")
metallic = {metal}
roughness = {rough}
roughness_texture = ExtResource("2")
roughness_texture_channel = 0
normal_enabled = true
normal_scale = 0.8
normal_texture = ExtResource("3")
'''
 (p/'finish'/('MAT_Hawthornfold_'+role+'.tres')).write_text(txt)
s='extends Node3D\n'
for role in reg['role_specs']:s+=f'const {role.upper()}=preload("res://hawthornfold/finish/MAT_Hawthornfold_{role}.tres")\n'
s+='''func _ready()->void:
 for t in ["Near","Far"]:
  for m:MeshInstance3D in get_node(t).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name)
   m.set_surface_override_material(0, DECORATIVECURVE if n.begins_with("DecorativeCurve") else (FORMEDJOINTANDENDEDGES if n.begins_with("FormedJointAndEndEdges") else MOUNTINGCLIPANDPADS))
   m.visibility_range_begin=12. if t=="Far" else 0.
   m.visibility_range_end=12. if t=="Near" else 0.
   m.custom_aabb=AABB(Vector3(-.70,-.07,0),Vector3(1.18,.36,.13))
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
'''
(p/'hawthornfold_lod.gd').write_text(s)
s='''[gd_scene load_steps=4 format=3]
[ext_resource type="PackedScene" path="res://hawthornfold/Hawthornfold-Near.glb" id="n"]
[ext_resource type="PackedScene" path="res://hawthornfold/Hawthornfold-Far.glb" id="f"]
[ext_resource type="Script" path="res://hawthornfold/hawthornfold_lod.gd" id="s"]
[node name="HawthornfoldInertDecoration" type="Node3D"]
script = ExtResource("s")
metadata/scope = "Noninteractive sealed static game art. No operational features or collision for this exact high-wall placement."
[node name="Near" parent="." instance=ExtResource("n")]
[node name="Far" parent="." instance=ExtResource("f")]
''';(p/'PF_URB_HawthornfoldDecorativeCorner.tscn').write_text(s)
s='''[gd_scene load_steps=8 format=3]
[ext_resource type="PackedScene" path="res://hawthornfold/PF_URB_HawthornfoldDecorativeCorner.tscn" id="art"]
[ext_resource type="PackedScene" path="res://PF_ExactWicklowCollisionReceiver.tscn" id="wall"]
[ext_resource type="Material" path="res://MAT_URB_Plaster_Painted_001.tres" id="plaster"]
[ext_resource type="Material" path="res://MAT_URB_Stone_Plinth_001.tres" id="stone"]
'''
for i,x in enumerate(refs['visual_receiver']['mesh_bodies']):s+='[ext_resource type="Mesh" path="res://assets/map001/architecture/A-WALL-008/'+x['filename']+'" id="wall'+str(i)+'"]\n'
s+='[node name="HawthornfoldActualWicklowFixture" type="Node3D"]\n[node name="OriginalWallCollision" parent="." instance=ExtResource("wall")]\n'
for i,x in enumerate(refs['visual_receiver']['mesh_bodies']):s+='[node name="ActualWallVisual'+str(i)+'" type="MeshInstance3D" parent="."]\nmesh=ExtResource("wall'+str(i)+'")\nmaterial_override=ExtResource("'+('plaster'if 'SplayedOpening' in x['filename']else 'stone')+'")\n'
s+='[node name="Decoration" parent="." instance=ExtResource("art")]\nposition = '+v+'\n';(p/'PF_Map001_HawthornfoldActualReceiver.tscn').write_text(s)
