from pathlib import Path
import sys
r=Path(sys.argv[1]);p=r/'production'
s='[gd_resource type="StandardMaterial3D" load_steps=5 format=3]\n'
for i,n in enumerate(['BaseColor','NormalGL','Roughness','AO']):s+=f'[ext_resource type="Texture2D" path="res://textures/TEX_URB_Concrete_Cast_001_{n}.png" id="{i+1}"]\n'
s+='''[resource]
albedo_texture=ExtResource("1")
metallic=0.0
normal_enabled=true
normal_scale=0.65
normal_texture=ExtResource("2")
roughness_texture=ExtResource("3")
roughness_texture_channel=0
ao_enabled=true
ao_texture=ExtResource("4")
ao_texture_channel=0
texture_repeat=true
'''
(p/'finish/MAT_Alderwick_StoneSeat.tres').write_text(s)
for name,tint in [('FrameMetal',(1.,1.,1.)),('CivicOrnament',(1.08,.99,.87))]:
 s='[gd_resource type="StandardMaterial3D" load_steps=6 format=3]\n'
 for i,k in enumerate(['Base','Rough','Normal','Metal','AO']):s+=f'[ext_resource type="Texture2D" path="res://alderwick/finish/Alderwick_{k}'+('.jpg'if k=='Base'else'.png')+f'" id="{i+1}"]\n'
 s+=f'''[resource]
albedo_color=Color({','.join(str(x)for x in tint)},1)
albedo_texture=ExtResource("1")
roughness=1.0
roughness_texture=ExtResource("2")
roughness_texture_channel=0
normal_enabled=true
normal_scale=0.75
normal_texture=ExtResource("3")
metallic=1.0
metallic_texture=ExtResource("4")
metallic_texture_channel=0
ao_enabled=true
ao_texture=ExtResource("5")
ao_texture_channel=0
texture_repeat=true
''';(p/'finish'/('MAT_Alderwick_'+name+'.tres')).write_text(s)
s='extends Node3D\n'
for n in ['StoneSeat','FrameMetal','CivicOrnament']:s+=f'const {n.upper()}=preload("res://alderwick/finish/MAT_Alderwick_{n}.tres")\n'
s+='''
func _ready()->void:
 for t in ["Near","Far"]:
  for m:MeshInstance3D in get_node(t).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name)
   m.set_surface_override_material(0,STONESEAT if n.begins_with("StoneSeat") else (FRAMEMETAL if n.begins_with("FrameMetal") else CIVICORNAMENT))
   m.visibility_range_begin=18. if t=="Far" else 0.
   m.visibility_range_end=18. if t=="Near" else 0.
   m.custom_aabb=AABB(Vector3(-0.80,0,-0.13),Vector3(1.60,2.74,0.26))
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
''';(p/'alderwick_lod.gd').write_text(s)
s='''[gd_scene load_steps=6 format=3]
[ext_resource type="PackedScene" path="res://alderwick/Alderwick-Near.glb" id="n"]
[ext_resource type="PackedScene" path="res://alderwick/Alderwick-Far.glb" id="f"]
[ext_resource type="Script" path="res://alderwick/alderwick_lod.gd" id="s"]
[sub_resource type="BoxShape3D" id="base"]
size=Vector3(0.240,0.333,0.224)
[sub_resource type="BoxShape3D" id="post"]
size=Vector3(0.079,1.754,0.075)
[node name="AlderwickOpenCivicPortal" type="Node3D"]
script=ExtResource("s")
metadata/scope="Permanently open original civic ornament with no security function, doors, locks or moving equipment. Only approximate static podium/upright collision; crown is overhead decorative art."
[node name="Near" parent="." instance=ExtResource("n")]
[node name="Far" parent="." instance=ExtResource("f")]
[node name="StaticDecorativePosts" type="StaticBody3D" parent="."]
collision_layer=1
collision_mask=1
'''
for sign,x in [('Left',-.65),('Right',.65)]:
 for id,z,sh in [('Podium',.1665,'base'),('Upright',1.21,'post')]:s+=f'[node name="{sign}{id}" type="CollisionShape3D" parent="StaticDecorativePosts"]\nposition=Vector3({x},{z},0)\nshape=SubResource("{sh}")\n'
(p/'PF_URB_AlderwickOpenCivicPortal.tscn').write_text(s)
s='''[gd_scene load_steps=5 format=3]
[ext_resource type="PackedScene" path="res://alderwick/PF_URB_AlderwickOpenCivicPortal.tscn" id="art"]
[ext_resource type="PackedScene" path="res://D-SIDEWALK-001.tscn" id="walk"]
[ext_resource type="PackedScene" path="res://D-CURB-001.tscn" id="curb"]
[ext_resource type="PackedScene" path="res://D-ROAD-001.tscn" id="road"]
[node name="AlderwickActualStockFixture" type="Node3D"]
'''
for typ,aid,x in [('Walk','walk',0),('Road','road',-8),('Curb','curb',0)]:
 for i in [-1,0,1]:s+=f'[node name="{typ}{i+1}" parent="." instance=ExtResource("{aid}")]\nposition=Vector3({x},0,{i*4})\n'
s+='[node name="Portal" parent="." instance=ExtResource("art")]\nposition=Vector3(1.10,0.099,-1.0)\n';(p/'PF_Map001_AlderwickActualStockFixture.tscn').write_text(s)
