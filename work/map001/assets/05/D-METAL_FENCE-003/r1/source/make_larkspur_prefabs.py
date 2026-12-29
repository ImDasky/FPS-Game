from pathlib import Path
import sys,math
r=Path(sys.argv[1]);d=r/'production'
lod='''extends Node3D
const COAT=preload("res://larkspur/materials/LarkspurRailEnamel.tres")
const WELD=preload("res://larkspur/materials/LarkspurWeldEnamel.tres")
const ZINC=preload("res://larkspur/materials/LarkspurExposedZinc.tres")
func _ready()->void:
 var near_mesh={}
 for tier in ["Near","Far"]:
  for mesh:MeshInstance3D in get_node(tier).find_children("*","MeshInstance3D",true,false):
   var text=String(mesh.name)
   var role="WeldEnamel" if text.begins_with("WeldEnamel") else ("ZincHardware" if text.begins_with("ZincHardware") else "RailEnamel")
   for i in mesh.mesh.get_surface_count():
    mesh.set_surface_override_material(i,COAT if role=="RailEnamel" else(WELD if role=="WeldEnamel"else ZINC))
   mesh.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   if tier=="Near":near_mesh[role]=mesh;mesh.visibility_range_end=14.
   else:
    mesh.visibility_range_begin=14.
    if near_mesh.has(role):
     var m:MeshInstance3D=near_mesh[role];var bounds=m.mesh.get_aabb().merge(mesh.mesh.get_aabb());m.custom_aabb=bounds;mesh.custom_aabb=bounds
'''
(d/'larkspur_lod.gd').write_text(lod)
for name,stem,size,pos in [('PF_URB_LarkspurLowRail2m','LarkspurPanel','Vector3(2.024, 0.966, 0.056)','Vector3(0.988, 0.483, 0)'),('PF_URB_LarkspurTerminalPost','LarkspurTerminalPost','Vector3(0.048, 0.966, 0.048)','Vector3(0, 0.483, 0)')]:
 txt=f'''[gd_scene load_steps=5 format=3]
[ext_resource type="PackedScene" path="res://larkspur/{stem}-Near.glb" id="near"]
[ext_resource type="PackedScene" path="res://larkspur/{stem}-Far.glb" id="far"]
[ext_resource type="Script" path="res://larkspur/larkspur_lod.gd" id="s"]
[sub_resource type="BoxShape3D" id="player_fixture"]
size = {size}
[node name="{stem}" type="Node3D"]
script = ExtResource("s")
[node name="Near" parent="." instance=ExtResource("near")]
[node name="Far" parent="." instance=ExtResource("far")]
[node name="SimplifiedStaticPlayerBarrier" type="StaticBody3D" parent="."]
collision_layer = 1
collision_mask = 0
[node name="Shape" type="CollisionShape3D" parent="SimplifiedStaticPlayerBarrier"]
position = {pos}
shape = SubResource("player_fixture")
'''
 if stem=='LarkspurPanel':
  txt+='[node name="EntryGridPost" type="Marker3D" parent="."]\n[node name="NextSharedPost" type="Marker3D" parent="."]\nposition = Vector3(2,0,0)\n'
 (d/(name+'.tscn')).write_text(txt)
fixture='''[gd_scene load_steps=4 format=3]
[ext_resource type="PackedScene" path="res://larkspur/PF_URB_LarkspurLowRail2m.tscn" id="rail"]
[ext_resource type="PackedScene" path="res://larkspur/PF_URB_LarkspurTerminalPost.tscn" id="post"]
[ext_resource type="PackedScene" path="res://D-SIDEWALK-001.tscn" id="walk"]
[node name="TrueLarkspurSidewalkAssembly" type="Node3D"]
'''
for i,z in enumerate([4.,0.,-4.]):fixture+=f'[node name="OriginalWalk{i}" parent="." instance=ExtResource("walk")]\nposition = Vector3(0,0,{z})\n'
for i,z in enumerate([-.25,-2.25,-4.25]):
 ref='post'if i==2 else'rail';fixture+=f'[node name="RailGrid{i}" parent="." instance=ExtResource("{ref}")]\nposition = Vector3(1.65,0.1,{z})\nrotation = Vector3(0,{math.pi/2},0)\n'
(d/'PF_Map001_Larkspur_Real_Aligned_Courtyard_Sidewalk.tscn').write_text(fixture)
