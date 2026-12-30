"""Actual compatible shader-bound floor receiver assets; all shared source bodies remain in original canonical directories. These fixtures are not additional baseline assets."""
from pathlib import Path
r=Path(__file__).resolve().parents[1];P=r/'production';cer='../../../K-CERAMIC_TILE-002/r1/production/';con='../../../K-CONCRETE-001/revision/production/textures/'
cbase='TEX_URB_Concrete_Cast_001_'
for key,norm,col,rough,ao,period,strength,spec,cen,weights in [
 ('BramridgeNear',cer+'TEX_Bramridge_TrueGeometryResidualNormalGL.png',cer+'dirty_tiles_diff_2k.jpg',cer+'dirty_tiles_arm_2k.jpg',cer+'dirty_tiles_arm_2k.jpg',2.26,.86,.4,.342,'0,1,0,0'),
 ('BramridgeFar',cer+'dirty_tiles_nor_gl_2k.jpg',cer+'dirty_tiles_diff_2k.jpg',cer+'dirty_tiles_arm_2k.jpg',cer+'dirty_tiles_arm_2k.jpg',2.26,.86,.4,.342,'0,1,0,0'),
 ('Concrete040',con+cbase+'NormalGL.png',con+cbase+'BaseColor.png',con+cbase+'Roughness.png',con+cbase+'AO.png',1.4,.46,.5,.50,'1,0,0,0')]:
 a=['[gd_resource type="ShaderMaterial" load_steps=8 format=3]','[ext_resource type="Shader" path="SH_Hartward_BoundReceiverDirt.gdshader" id="s"]']
 files=[('c',col),('n',norm),('r',rough),('o',ao),('dc','TEX_Hartward_PartialDirtFootprint_AlbedoAlpha.png'),('dr','TEX_Hartward_PartialDirtFootprint_ORM.png')]
 a += [f'[ext_resource type="Texture2D" path="{v}" id="{k}"]'for k,v in files];a+=['','[resource]',f'resource_name = "Hartward actual shared receiver {key}"','shader = ExtResource("s")'];a += [f'shader_parameter/{k} = ExtResource("{v}")'for k,v in [('base_color','c'),('base_normal','n'),('base_roughness','r'),('base_ao','o'),('dirt_color','dc'),('dirt_orm','dr')]];a += [f'shader_parameter/base_roughness_weights = Vector4({weights})','shader_parameter/base_ao_weights = Vector4(1,0,0,0)',f'shader_parameter/receiver_period_m = Vector2({period},{period})',f'shader_parameter/stamp_center_uv = Vector2({cen},{cen})','shader_parameter/stamp_extent_m = Vector2(0.1765625,0.1898046875)','shader_parameter/stamp_angle_rad = 0.0',f'shader_parameter/stamp_strength = {strength}',f'shader_parameter/receiver_specular = {spec}'];(P/f'MAT_Hartward_{key}.tres').write_text('\n'.join(a)+'\n')
(P/'PF_Hartward_BramridgeReceiver.tscn').write_text(f'''[gd_scene load_steps=4 format=3]
[ext_resource type="PackedScene" path="{cer}PF_Bramridge_OpticalTierFloorPeriod.tscn" id="1"]
[ext_resource type="Material" path="MAT_Hartward_BramridgeNear.tres" id="2"]
[ext_resource type="Material" path="MAT_Hartward_BramridgeFar.tres" id="3"]
[node name="HartwardActualShallowCeramicReceiver" instance=ExtResource("1")]
metadata/inspection_only = true
[node name="Tile11Near" parent="." index="10"]
material_override = ExtResource("2")
[node name="Tile11Far" parent="." index="11"]
material_override = ExtResource("3")
''')
(P/'PF_Hartward_Concrete040Receiver.tscn').write_text('''[gd_scene load_steps=3 format=3]

[ext_resource type="Material" path="MAT_Hartward_Concrete040.tres" id="1"]
[sub_resource type="PlaneMesh" id="ActualConcreteReceiverPlane"]
size = Vector2(1.4,1.4)
orientation = 1

[node name="HartwardActualConcreteReceiver" type="MeshInstance3D"]
mesh = SubResource("ActualConcreteReceiverPlane")
material_override = ExtResource("1")
metadata/inspection_only = true
metadata/source_receiver = "Same real CC0 Concrete040 1.4 m material period; diagnostic flat visual coupon, not new physical geometry."
''')
