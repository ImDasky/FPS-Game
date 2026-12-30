"""Distinct inheriting receiver/corrected source materials only; original period fields remain unchanged. Existing ordinary library paths relative to canonical Map001/r1/production."""
from pathlib import Path
r=Path(__file__).resolve().parents[1];P=r/'production';q='../../r1/production/'
for tier,nm in [('Near','TEX_Bramridge_TrueGeometryResidualNormalGL.png'),('Far','dirty_tiles_nor_gl_2k.jpg')]:
 (P/f'MAT_Bramridge_{tier}_ActualScanCleanVariant.tres').write_text(f'''[gd_resource type="ShaderMaterial" load_steps=7 format=3]

[ext_resource type="Shader" path="SH_Bramridge_RegisteredCleanOptics.gdshader" id="s"]
[ext_resource type="Texture2D" path="{q}dirty_tiles_diff_2k.jpg" id="c"]
[ext_resource type="Texture2D" path="{q}{nm}" id="n"]
[ext_resource type="Texture2D" path="{q}dirty_tiles_arm_2k.jpg" id="r"]
[ext_resource type="Texture2D" path="TEX_Bramridge_ActualScan_OpticalStainRepairCrop_RGBA.png" id="cc"]
[ext_resource type="Texture2D" path="TEX_Bramridge_ActualScan_RoughnessRepairCrop.png" id="rr"]

[resource]
resource_name = "Bramridge actual registered {tier} alternate clean tile"
shader = ExtResource("s")
shader_parameter/color_scan = ExtResource("c")
shader_parameter/normal_scan = ExtResource("n")
shader_parameter/arm_scan = ExtResource("r")
shader_parameter/corrected_color_crop = ExtResource("cc")
shader_parameter/corrected_roughness_crop = ExtResource("rr")
''')
a=['[gd_scene load_steps=4 format=3]','',f'[ext_resource type="PackedScene" path="{q}PF_Bramridge_OpticalTierFloorPeriod.tscn" id="1_base"]','[ext_resource type="Material" path="MAT_Bramridge_Near_ActualScanCleanVariant.tres" id="2_Near"]','[ext_resource type="Material" path="MAT_Bramridge_Far_ActualScanCleanVariant.tres" id="2_Far"]','','[node name="BramridgeAlternateCleanTilePeriod" instance=ExtResource("1_base")]','metadata/scan_variant = "An intentionally clean optical version of a single existing physical tile. Alternate for selected periods. Assumes canonical 2.26m source dimensions and existing host structural collision."']
for z in [1,2]:
 for i,tier in enumerate(['Near','Far']):a+=['',f'[node name="Tile3{z}{tier}" parent="." index="{2*(3+4*z)+i}"]',f'material_override = ExtResource("2_{tier}")']
(P/'PF_Bramridge_AlternateCleanTilePeriod.tscn').write_text('\n'.join(a)+'\n')
# Actual native 2x2 example, one intact period, three corrected. Layout is an example not a new game map/UI configuration. All relative period placements are exact.
a=['[gd_scene load_steps=3 format=3]','',f'[ext_resource type="PackedScene" path="{q}PF_Bramridge_OpticalTierFloorPeriod.tscn" id="orig"]','[ext_resource type="PackedScene" path="PF_Bramridge_AlternateCleanTilePeriod.tscn" id="clean"]','','[node name="BramridgeActualFourPeriodVariantFixture" type="Node3D"]','metadata/inspection_only = true']
for z in range(2):
 for x in range(2):
  typ='orig'if(x,z)==(0,0)else'clean';a+=['',f'[node name="Period{x}{z}" parent="." instance=ExtResource("{typ}")]',f'position = Vector3({x*2.26}, 0, {z*2.26})']
(P/'PF_Bramridge_ActualFourPeriodVariantFixture.tscn').write_text('\n'.join(a)+'\n')
