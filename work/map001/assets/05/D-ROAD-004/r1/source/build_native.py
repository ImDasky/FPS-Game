"""Generate the portable Godot candidate under res://hollis. Does not edit an existing road or its physics."""
import pathlib,argparse
from PIL import Image
def gen(out,stock):
 out.mkdir(parents=True,exist_ok=True);(out/'textures').mkdir(exist_ok=True)
 # Full originals are immutable separately. These level-zero runtime images simply normalize their original 16-bit ingested RGB to 8-bit samples, retain all 1024^2 texels and preserve the authored ARM channels.
 for role in ['diff','nor_gl','arm']:
  with Image.open(stock/('metal_plate_'+role+'_1k.png')) as im:im.convert('RGB').save(out/'textures'/('HollisTread_'+role+'.png'),compress_level=8)
 (out/'HollisTread.tres').write_text('''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]

[ext_resource type="Texture2D" path="res://hollis/textures/HollisTread_diff.png" id="col"]
[ext_resource type="Texture2D" path="res://hollis/textures/HollisTread_arm.png" id="arm"]
[ext_resource type="Texture2D" path="res://hollis/textures/HollisTread_nor_gl.png" id="nor"]

[resource]
albedo_texture = ExtResource("col")
roughness = 1.0
roughness_texture = ExtResource("arm")
roughness_texture_channel = 1
metallic = 1.0
metallic_texture = ExtResource("arm")
metallic_texture_channel = 2
ao_enabled = true
ao_texture = ExtResource("arm")
ao_texture_channel = 0
normal_enabled = true
normal_texture = ExtResource("nor")
normal_scale = 0.28
texture_filter = 5
''')
 (out/'RepairAggregate.tres').write_text('''[gd_resource type="StandardMaterial3D" load_steps=5 format=3]

[ext_resource type="Texture2D" path="res://textures/Asphalt033_2K-PNG_Color.png" id="col"]
[ext_resource type="Texture2D" path="res://textures/Asphalt033_2K-PNG_Roughness.png" id="rough"]
[ext_resource type="Texture2D" path="res://textures/Asphalt033_2K-PNG_NormalGL.png" id="nor"]
[ext_resource type="Texture2D" path="res://textures/Asphalt033_2K-PNG_AmbientOcclusion.png" id="ao"]

[resource]
albedo_color = Color(0.9063, 0.8962, 0.8808, 1)
albedo_texture = ExtResource("col")
roughness = 1.0
roughness_texture = ExtResource("rough")
normal_enabled = true
normal_scale = 0.55
normal_texture = ExtResource("nor")
ao_enabled = true
ao_texture = ExtResource("ao")
texture_filter = 5
''')
 (out/'hollis_lod.gd').write_text('''@tool
extends Node3D
const ROAD = preload("res://MAT_URB_Asphalt033.tres")
const DETAIL = preload("res://MAT_URB_AsphaltDetail.tres")
const TREAD = preload("res://hollis/HollisTread.tres")
const BED = preload("res://hollis/RepairAggregate.tres")
const ZINC = preload("res://MAT_URB_Zinc_Weathered_001.tres")
func mesh_nodes(node:Node)->Array[MeshInstance3D]:
    var out:Array[MeshInstance3D]=[]
    if node is MeshInstance3D: out.append(node as MeshInstance3D)
    for c in node.get_children():out.append_array(mesh_nodes(c))
    return out
func _ready()->void:
    # Shared center across all submeshes and LODs. Use the known whole module, rather than each small receiver's own centre.
    var bounds = AABB(Vector3(0,-.04,-4),Vector3(8,.055,4))
    for tier in ["Near","Far"]:
        for m in mesh_nodes(get_node(tier)):
            var k=String(m.name)
            var surface = ROAD if k=="ExistingRoad" else DETAIL if k=="ExistingAsphaltMicrodetail" else BED if k=="RepairBed" else TREAD if k.ends_with("Tread") else ZINC
            m.set_surface_override_material(0,surface)
            m.custom_aabb = bounds
            if tier=="Near":m.visibility_range_end=20.
            else:m.visibility_range_begin=20.
''')
 (out/'PF_URB_Hollis_Utility_Road_4m.tscn').write_text('''[gd_scene load_steps=5 format=3]

[ext_resource type="PackedScene" path="res://hollis/Hollis-Near.glb" id="near"]
[ext_resource type="PackedScene" path="res://hollis/Hollis-Far.glb" id="far"]
[ext_resource type="Script" path="res://hollis/hollis_lod.gd" id="script"]

[sub_resource type="BoxShape3D" id="grade"]
size = Vector3(8, 0.12, 4)

[node name="HollisUtilityRoad4m" type="Node3D"]
script = ExtResource("script")

[node name="Near" parent="." instance=ExtResource("near")]

[node name="Far" parent="." instance=ExtResource("far")]

[node name="RoadGrade" type="StaticBody3D" parent="."]
collision_layer = 1
collision_mask = 0

[node name="GradeBox" type="CollisionShape3D" parent="RoadGrade"]
position = Vector3(4, -0.06, -2)
shape = SubResource("grade")

[node name="EntrySnap" type="Marker3D" parent="."]
position = Vector3(4, 0, 0)

[node name="ExitSnap" type="Marker3D" parent="."]
position = Vector3(4, 0, -4)
''')
 (out/'PF_Map001_Hollis_Street_Proof.tscn').write_text('''[gd_scene load_steps=5 format=3]

[ext_resource type="PackedScene" path="res://StreetSegment_001.tscn" id="original"]
[ext_resource type="PackedScene" path="res://hollis/PF_URB_Hollis_Utility_Road_4m.tscn" id="hollis"]
[ext_resource type="PackedScene" path="res://D-CURB-001.tscn" id="curb"]
[ext_resource type="PackedScene" path="res://D-SIDEWALK-001.tscn" id="walk"]

[node name="HollisStreetModuleProof" type="Node3D"]

[node name="Incoming" parent="." instance=ExtResource("original")]
position = Vector3(0,0,4)

[node name="Outgoing" parent="." instance=ExtResource("original")]
position = Vector3(0,0,-4)

[node name="Hollis" parent="." instance=ExtResource("hollis")]

[node name="RightCurb" parent="." instance=ExtResource("curb")]
position = Vector3(8,0,0)

[node name="RightWalk" parent="." instance=ExtResource("walk")]
position = Vector3(8,0,0)

[node name="LeftCurb" parent="." instance=ExtResource("curb")]
position = Vector3(0,0,-4)
rotation = Vector3(0,3.141592654,0)

[node name="LeftWalk" parent="." instance=ExtResource("walk")]
position = Vector3(0,0,-4)
rotation = Vector3(0,3.141592654,0)
''')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--stock',type=pathlib.Path,required=True);a=p.parse_args();gen(a.out,a.stock)
