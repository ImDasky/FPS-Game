from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[1]
q=root/'production';t=q/'Map001/Props/C-CABINET_WARDROBE-002'
root_uri='res://Map001/Props/C-CABINET_WARDROBE-002/'
def w(f,text):f.write_text(text.strip()+'\n')
material='[gd_resource type="StandardMaterial3D" load_steps=5 format=3]\n\n'+''.join('[ext_resource type="Texture2D" path="'+root_uri+'textures/Velin_'+c+'.png" id="'+c+'"]\n'for c in['BaseColor','NormalGL','Roughness','Metallic'])+"""
[resource]
albedo_texture = ExtResource("BaseColor")
roughness_texture = ExtResource("Roughness")
roughness_texture_channel = 0
metallic = 1.0
metallic_texture = ExtResource("Metallic")
metallic_texture_channel = 0
normal_enabled = true
normal_scale = 1.0
normal_texture = ExtResource("NormalGL")
texture_filter = 4
texture_repeat = false
"""
w(t/'MAT_VelinFlatFile.tres',material)
scene='[gd_scene load_steps=8 format=3]\n\n'+''.join('[ext_resource type="ArrayMesh" path="'+root_uri+'meshes/SM_VelinFlatFile_'+lod+'.obj" id="'+lod+'"]\n'for lod in['Near','Far'])+'[ext_resource type="Material" path="'+root_uri+'MAT_VelinFlatFile.tres" id="mat"]\n'+"""
[sub_resource type="BoxShape3D" id="carcass"]
size = Vector3(1.028, 0.634, 0.684)

[sub_resource type="BoxShape3D" id="top"]
size = Vector3(1.036, 0.010, 0.693)

[sub_resource type="BoxShape3D" id="plinth"]
size = Vector3(0.938, 0.076, 0.594)

[sub_resource type="BoxShape3D" id="sole"]
size = Vector3(0.05, 0.0038, 0.041)

[node name="VelinFlatFile" type="Node3D"]

[node name="Near" type="MeshInstance3D" parent="."]
mesh = ExtResource("Near")
material_override = ExtResource("mat")
visibility_range_end = 12.0
visibility_range_end_margin = 0.35

[node name="Far" type="MeshInstance3D" parent="."]
mesh = ExtResource("Far")
material_override = ExtResource("mat")
visibility_range_begin = 12.0
visibility_range_begin_margin = 0.35

[node name="StaticMovement" type="StaticBody3D" parent="."]
collision_layer = 1
collision_mask = 0

[node name="Case" type="CollisionShape3D" parent="StaticMovement"]
position = Vector3(0, 0.399, 0)
shape = SubResource("carcass")

[node name="Cap" type="CollisionShape3D" parent="StaticMovement"]
position = Vector3(0, 0.717, 0)
shape = SubResource("top")

[node name="Setback" type="CollisionShape3D" parent="StaticMovement"]
position = Vector3(0, 0.039, -0.0015)
shape = SubResource("plinth")
"""
for sx in [-1,1]:
 for sz in [-1,1]:
  name=('West'if sx<0 else 'East')+('Front'if sz>0 else 'Back')
  scene+=f'\n[node name="Foot{name}" type="CollisionShape3D" parent="StaticMovement"]\nposition = Vector3({sx*.437}, 0.0019, {sz*.268})\nshape = SubResource("sole")\n'
w(t/'PF_VelinFlatFile.tscn',scene);w(q/'project.godot','''config_version=5
[application]
config/name="Map001 art · Velin flat-file inspection"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
[threading]
worker_pool/max_threads=2''')
print('Native editable prefab, shared four-channel shader binding, selected explicit near/far.')
