from pathlib import Path
P=Path(__file__).resolve().parents[1];D=P/'production'
for name in ('Outer','Inner','Core','Tape'):
 f=('PressedInner' if name=='Inner' else name if name=='Outer' else 'Inner')
 color={'Outer':'1, 1, 1', 'Inner':'1, 1, 1','Core':'0.808, 0.767, 0.695','Tape':'0.940, 0.875, 0.780'}[name]
 s='[gd_resource type="StandardMaterial3D" load_steps=4 format=3]\n\n'
 for typ,pn in [('Color','color'),('Rough','rough'),('Normal','normal')]:
  s+=f'[ext_resource type="Texture2D" path="../maps/{f}_{typ}.png" id="{pn}"]\n'
 s+=f'\n[resource]\nresource_name = "Original_Harrow_{name}"\nalbedo_color = Color({color}, 1)\nalbedo_texture = ExtResource("color")\nroughness = 1.0\nroughness_texture = ExtResource("rough")\nroughness_texture_channel = 0\nmetallic = 0.0\nnormal_enabled = true\nnormal_scale = 0.65\nnormal_texture = ExtResource("normal")\ntexture_filter = 5\n'
 (D/'materials'/f'{name}.tres').write_text(s)
def make_scene():
 tiers=('Near','Far');kinds=('Outer','Inner','Core','Tape')
 s='[gd_scene load_steps=13 format=3]\n\n'
 for k in kinds:s+=f'[ext_resource type="Material" path="materials/{k}.tres" id="mat_{k}"]\n'
 for t in tiers:
  for k in kinds:s+=f'[ext_resource type="ArrayMesh" path="meshes/{t}_{k}.obj" id="mesh_{t}_{k}"]\n'
 s+='\n[node name="Harrow_OpenShippingCarton_002" type="Node3D"]\nmetadata/asset_id = "F-DAMAGED_CARDBOARD-002"\nmetadata/units = "metres"\nmetadata/collision_policy = "Decorative passive floor dressing, no character collision or hidden floor"\nmetadata/origin = "bottom center"\n'
 for t in tiers:
  for k in kinds:
   s+=f'\n[node name="{t}_{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("mesh_{t}_{k}")\nmaterial_override = ExtResource("mat_{k}")\n'
   s+=('visibility_range_end = 2.8\nvisibility_range_end_margin = 0.15\n' if t=='Near' else 'visibility_range_begin = 2.8\nvisibility_range_begin_margin = 0.15\nvisibility_range_end = 21.0\nvisibility_range_end_margin = 0.6\n')
 (D/'F-DAMAGED_CARDBOARD-002.tscn').write_text(s)
if __name__=='__main__':make_scene()
