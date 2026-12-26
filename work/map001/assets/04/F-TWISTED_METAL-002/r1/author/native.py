from pathlib import Path
P=Path(__file__).resolve().parents[1];dst=P/'production';root='res://work/map001/assets/04/F-TWISTED_METAL-002/r1/production'
mat='[gd_resource type="ORMMaterial3D" load_steps=4 format=3]\n\n'
for i,k in enumerate(['BaseColor','NormalGL','ORM']):mat+=f'[ext_resource type="Texture2D" path="{root}/maps/TEX_Halden_{k}.png" id="{i+1}"]\n'
mat+='\n[resource]\nresource_name = "Halden original cut enamel sign"\nalbedo_texture = ExtResource("1")\nnormal_enabled = true\nnormal_scale = 0.62\nnormal_texture = ExtResource("2")\norm_texture = ExtResource("3")\ntexture_repeat = false\ntexture_filter = 4\n'
(dst/'MAT_Halden_Enamel.tres').write_text(mat)
scene='[gd_scene load_steps=4 format=3]\n\n'
for i,tier in enumerate(('Near','Far')):scene+=f'[ext_resource type="ArrayMesh" path="{root}/mesh/SM_Halden_{tier}.obj" id="m{i+1}"]\n'
scene+=f'[ext_resource type="Material" path="{root}/MAT_Halden_Enamel.tres" id="mat"]\n\n[node name="Halden_Sign_Offcut" type="Node3D"]\nmetadata/asset_id = "F-TWISTED_METAL-002"\nmetadata/installation = "static, loose commercial street dressing only"\n'
for i,tier in enumerate(('Near','Far')):
 scene+=f'\n[node name="{tier}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("m{i+1}")\nmaterial_override = ExtResource("mat")\nvisibility_range_begin = {0. if i==0 else 3.8}\nvisibility_range_end = {3.8 if i==0 else 18.}\n'
(dst/'F-TWISTED_METAL-002.tscn').write_text(scene)
