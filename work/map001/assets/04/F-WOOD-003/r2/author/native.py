"""Native scene and explicit Godot import settings for the original bytes."""
from pathlib import Path
from hashlib import md5
import sys,json
P=Path(__file__).resolve().parents[1];A=P/'production'
(A/'MAT_Avenwood.tres').write_text('''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="maps/Avenwood_Color.png" id="1"]
[ext_resource type="Texture2D" path="maps/Avenwood_Roughness.png" id="2"]
[ext_resource type="Texture2D" path="maps/Avenwood_NormalGL.png" id="3"]
[resource]
albedo_texture = ExtResource("1")
metallic = 0.0
roughness = 1.0
roughness_texture = ExtResource("2")
roughness_texture_channel = 0
normal_enabled = true
normal_scale = 0.78
normal_texture = ExtResource("3")
''')
(A/'F-WOOD-003.tscn').write_text('''[gd_scene load_steps=4 format=3]
[ext_resource type="Material" path="../../r1/production/MAT_Avenwood.tres" id="1"]
[ext_resource type="ArrayMesh" path="meshes/SM_Avenwood_Near.obj" id="2"]
[ext_resource type="ArrayMesh" path="meshes/SM_Avenwood_Far.obj" id="3"]

[node name="Avenwood_WeatheredSplitOffcut" type="Node3D"]
metadata/asset_id = "F-WOOD-003"
metadata/use = "Inert low-height ground dressing, static visual only; not a gameplay obstacle."

[node name="Near" type="MeshInstance3D" parent="."]
mesh = ExtResource("2")
material_override = ExtResource("1")
visibility_range_end = 2.65

[node name="Far" type="MeshInstance3D" parent="."]
mesh = ExtResource("3")
material_override = ExtResource("1")
visibility_range_begin = 2.65
visibility_range_end = 12.0
''')
