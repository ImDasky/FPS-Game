"""Actual native vertical decal and bound receiver fallback using existing canonical source geometry and textures. This is a thin weathering effect, not wet physics, a new wall or a duplicated texture set."""
from pathlib import Path
r=Path(__file__).resolve().parents[1];p=r/'production';tav='../../../K-CONCRETE-007/r1/production/';con='../../../K-CONCRETE-001/revision/production/textures/';cb='TEX_URB_Concrete_Cast_001_'
for name,color,norm,rough,ao,period,center,rw,spec,strength in [
 ('Tavernell',tav+'TEX_Tavernell_CastPanelAlbedo.jpg',tav+'TEX_Tavernell_ResidualNormalGL.png',tav+'TEX_Tavernell_ORM.png',tav+'TEX_Tavernell_ORM.png',2.1023159,(.38,.30),'0,1,0,0',.45,1.),
 ('Concrete040',con+cb+'BaseColor.png',con+cb+'NormalGL.png',con+cb+'Roughness.png',con+cb+'AO.png',1.4,(.52,.37),'1,0,0,0',.5,1.)]:
 a=['[gd_resource type="ShaderMaterial" load_steps=8 format=3]','[ext_resource type="Shader" path="SH_Linmere_VerticalBoundRunoff.gdshader" id="s"]'];a += [f'[ext_resource type="Texture2D" path="{v}" id="{k}"]'for k,v in [('c',color),('n',norm),('r',rough),('o',ao),('rc','TEX_Linmere_ActualPaleRunoff_AlbedoAlpha.png'),('ro','TEX_Linmere_ActualPaleRunoff_ORM.png')]];a+=['','[resource]',f'resource_name = "Linmere actual registered vertical residue | {name}"','shader = ExtResource("s")'];a += [f'shader_parameter/{k} = ExtResource("{v}")'for k,v in [('base_color','c'),('base_normal','n'),('base_roughness','r'),('base_ao','o'),('runoff_color','rc'),('runoff_orm','ro')]];a += [f'shader_parameter/base_roughness_weights = Vector4({rw})','shader_parameter/base_ao_weights = Vector4(1,0,0,0)',f'shader_parameter/receiver_period_m = Vector2({period},{period})',f'shader_parameter/stamp_center_uv = Vector2({center[0]},{center[1]})','shader_parameter/stamp_extent_m = Vector2(0.381865974,0.244312102)',f'shader_parameter/stamp_strength = {strength}',f'shader_parameter/receiver_specular = {spec}'];(p/f'MAT_Linmere_{name}.tres').write_text('\n'.join(a)+'\n')
(p/'PF_Linmere_TavernellReceiver.tscn').write_text(f'''[gd_scene load_steps=3 format=3]
[ext_resource type="PackedScene" path="{tav}PF_Tavernell_PhysicalSurfacePeriod.tscn" id="1"]
[ext_resource type="Material" path="MAT_Linmere_Tavernell.tres" id="2"]

[node name="LinmereActualVerticalCastReceiver" instance=ExtResource("1")]
metadata/inspection_only = true
[node name="Tile00Near" parent="." index="0"]
material_override = ExtResource("2")
[node name="Tile00Far" parent="." index="1"]
material_override = ExtResource("2")
''')
(p/'PF_Linmere_Concrete040Receiver.tscn').write_text('''[gd_scene load_steps=3 format=3]
[ext_resource type="Material" path="MAT_Linmere_Concrete040.tres" id="1"]
[sub_resource type="PlaneMesh" id="ActualSourcePlane"]
size = Vector2(1.4,1.4)
orientation = 1

[node name="LinmereActualVerticalConcreteOpticalCoupon" type="MeshInstance3D"]
rotation = Vector3(1.5707963268,0,0)
mesh = SubResource("ActualSourcePlane")
material_override = ExtResource("1")
metadata/inspection_only = true
metadata/source_receiver = "Real Concrete040 vertical optical coupon, not additional physical geometry."
''')
