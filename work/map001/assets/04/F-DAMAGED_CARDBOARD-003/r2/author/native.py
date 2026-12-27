from pathlib import Path
P=Path(__file__).resolve().parents[1];D=P/'production';dest=D/'materials';dest.mkdir(exist_ok=True)
for k in ('Face','Reverse','Core','Adhesive'):
 role='Face'if k=='Face'else'Reverse';st='[gd_resource type="ORMMaterial3D" load_steps=4 format=3]\n\n'
 for i,map in enumerate(['Color','Normal','ORM']):st+=f'[ext_resource type="Texture2D" path="../maps/{role}_{map}.png" id="t{i+1}"]\n'
 tint={'Face':'1,1,1','Reverse':'1,1,1','Core':'0.79,0.70,0.56','Adhesive':'0.69,0.50,0.31'}[k]
 st+=f'\n[resource]\nresource_name = "Mallow_{k}"\nalbedo_color = Color({tint},1)\nalbedo_texture = ExtResource("t1")\nnormal_enabled = true\nnormal_scale = 0.6\nnormal_texture = ExtResource("t2")\norm_texture = ExtResource("t3")\ntexture_filter = 5\ntexture_repeat = false\n';(dest/(k+'.tres')).write_text(st)
q='[gd_scene load_steps=13 format=3]\n\n'
for k in ('Face','Reverse','Core','Adhesive'):q+=f'[ext_resource type="Material" path="materials/{k}.tres" id="{k}"]\n'
for t in ('Near','Far'):
 for k in ('Face','Reverse','Core','Adhesive'):q+=f'[ext_resource type="ArrayMesh" path="meshes/{t}_{k}.obj" id="{t}_{k}"]\n'
q+='\n[node name="Mallow_Collapsed_Produce_End" type="Node3D"]\nmetadata/asset_id = "F-DAMAGED_CARDBOARD-003"\nmetadata/use = "Dry flattened paper produce-container end; loose passive floor decoration only"\n'
for t in ('Near','Far'):
 for k in ('Face','Reverse','Core','Adhesive'):
  q+=f'\n[node name="{t}_{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{t}_{k}")\nmaterial_override = ExtResource("{k}")\nvisibility_range_begin = {0. if t=="Near" else 3.4}\nvisibility_range_end = {3.4 if t=="Near" else 18.0}\n'
(D/'F-DAMAGED_CARDBOARD-003.tscn').write_text(q)
