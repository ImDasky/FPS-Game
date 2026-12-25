"""Build the two alternate depth-separated opaque test backgrounds, in-engine inspection camera and native source mesh bindings."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1];q=r/'production/inspection'
data={'width':.320,'height':.181,'depth':.008,'plate_z':-.052,
 'front_camera_m':[.012,.006,.42], 'camera_target_m':[0.,0.,-.008], 'fov_deg':24.2,
 'field_palette':{'A_Plate':[.57,.36,.22],'A_Folds':[.15,.275,.30],'B_Plate':[.16,.22,.235],'B_Folds':[.72,.69,.55]},
 'A':{'centers_x_m':[.024*j for j in range(-6,7)],'centers_y_m':0.,'z_m':-.028,'tilt_about_z_deg':12.,'name':'Terracotta plaster, folded blue-grey fins'},
 'B':{'centers_x_m':[.036*j+.004 for j in range(-4,5)],'centers_y_m':0.,'z_m':-.023,'tilt_about_z_deg':-22.,'name':'Blue-grey panel, lighter cream folds'}}
(q/'optical_witness_dimensions.json').write_text(json.dumps(data,indent=2)+'\n')
blocks=['[gd_scene load_steps=12 format=3]','','[ext_resource type="ArrayMesh" path="infill_coupon_256x128x6.obj" id="1"]','[ext_resource type="ShaderMaterial" path="../material/MAT_URB_EtchedIvoryInfill_003.tres" id="2"]','[ext_resource type="ArrayMesh" path="folded_louver_witness.obj" id="3"]','[ext_resource type="Script" path="view_controls.gd" id="4"]','']
for k,c in data['field_palette'].items():blocks.extend([f'[sub_resource type="StandardMaterial3D" id="{k}"]','albedo_color = Color('+', '.join(map(str,[*c,1]))+')','roughness = 0.63' if 'Plate' in k else 'roughness = 0.34',''])
blocks+=['[sub_resource type="BoxMesh" id="BackingPlate"]','size = Vector3(0.320, 0.181, 0.008)','',
 '[sub_resource type="Environment" id="StudioWorld"]','background_mode = 1','background_color = Color(0.10, 0.11, 0.12, 1)','ambient_light_source = 2','ambient_light_color = Color(0.78, 0.83, 0.84, 1)','ambient_light_energy = 0.44','','[node name="EtchedIvoryQA" type="Node3D"]','script = ExtResource("4")','','[node name="Environment" type="WorldEnvironment" parent="."]','environment = SubResource("StudioWorld")','','[node name="Camera" type="Camera3D" parent="."]','position = Vector3(0.012, 0.006, 0.42)','rotation_degrees = Vector3(-0.80, 1.61, 0)','near = 0.014','far = 6.0','fov = 24.2','current = true','','[node name="SingleInspectionKey" type="DirectionalLight3D" parent="."]','rotation_degrees = Vector3(-26, -32, 0)','light_energy = 0.72','shadow_enabled = true','','[node name="PhysicalInfill" type="MeshInstance3D" parent="."]','mesh = ExtResource("1")','material_override = ExtResource("2")','cast_shadow = 0','']
for lab in ['A','B']:
 w=data[lab];top='Backing'+lab
 blocks+=[f'[node name="{top}" type="Node3D" parent="."]','visible = '+('true' if lab=='A' else 'false'),'',
 f'[node name="OpaqueBoard" type="MeshInstance3D" parent="{top}"]',f'position = Vector3(0, 0, {data["plate_z"]})','mesh = SubResource("BackingPlate")',f'material_override = SubResource("{lab}_Plate")','']
 for i,x in enumerate(w['centers_x_m']):
  blocks += [f'[node name="Fold{i:02d}" type="MeshInstance3D" parent="{top}"]',f'position = Vector3({x:.6f}, 0, {w["z_m"]})',f'rotation_degrees = Vector3(0, 0, {w["tilt_about_z_deg"]})','mesh = ExtResource("3")',f'material_override = SubResource("{lab}_Folds")','']
(q/'inspection.tscn').write_text('\n'.join(blocks)+'\n')
