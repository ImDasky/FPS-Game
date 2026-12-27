"""Write native project resources, leaving source photos and other material slots untouched."""
from pathlib import Path
import sys,json
p=Path(sys.argv[1])/'production';p.mkdir(parents=True,exist_ok=True)
for role,normal in [('Near','NearMatched'),('Far','FarMatched'),('Flat','Flat')]:
 lines=['[gd_resource type="StandardMaterial3D" format=3]','','[ext_resource type="Texture2D" path="Serrin_BaseColor.png" id="1"]','[ext_resource type="Texture2D" path="Serrin_ORM.png" id="2"]',f'[ext_resource type="Texture2D" path="Serrin_Normal{normal}GL.png" id="3"]','','[resource]',f'resource_name = "Serrin mineral finish / {role}"','albedo_texture = ExtResource("1")','metallic = 0.0','metallic_specular = 0.35','roughness = 1.0','roughness_texture = ExtResource("2")','roughness_texture_channel = 1','ao_enabled = true','ao_light_affect = 0.0','ao_texture = ExtResource("2")','ao_texture_channel = 0','normal_enabled = true','normal_scale = 1.0','normal_texture = ExtResource("3")','texture_filter = 4','uv1_triplanar = false','']
 (p/('MAT_URB_Serrin_'+role+'.tres')).write_text('\n'.join(lines))
(p/'MAT_URB_Serrin_Cut.tres').write_text('[gd_resource type="StandardMaterial3D" format=3]\n\n[resource]\nresource_name = "Undecorated mineral witness section"\nalbedo_color = Color(0.32, 0.31, 0.29, 1.0)\nroughness = 0.86\nmetallic = 0.0\n')
def scene(control):
 q=['[gd_scene format=3]',''];classes=['FlatControl'] if control else ['Near','Far']
 for i,cl in enumerate(classes):
  mat='Flat' if cl=='FlatControl' else cl
  q.extend([f'[ext_resource type="ArrayMesh" path="SM_URB_Serrin_{cl}.obj" id="mesh{i}"]',f'[ext_resource type="Material" path="MAT_URB_Serrin_{mat}.tres" id="mat{i}"]'])
 q+=['[ext_resource type="Material" path="MAT_URB_Serrin_Cut.tres" id="cut"]','','[node name="Serrin" type="Node3D"]']
 for i,cl in enumerate(classes):
  q+=['',f'[node name="{cl}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("mesh{i}")',f'surface_material_override/0 = ExtResource("mat{i}")','surface_material_override/1 = ExtResource("cut")']
  if not control:q+=[('visibility_range_end = 2.25' if cl=='Near' else 'visibility_range_begin = 2.25')]
 (p/('PF_URB_Serrin_'+('FlatControl' if control else 'BoardCast_003')+'.tscn')).write_text('\n'.join(q)+'\n')
scene(False);scene(True)

