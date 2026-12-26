from pathlib import Path
import json
from form import PORES,pore_point,layerparam,stock_glaze,fxyz,glo,y_z
P=Path(__file__).resolve().parents[1];D=P/'production'
for key,typ in [('Body','Clay'),('Glaze','Glaze')]:
 pairs=[('Color','base'),('Rough','rough'),('Normal','normal')]+([('AO','occlusion')] if key=='Body' else [])
 s=f'[gd_resource type="StandardMaterial3D" load_steps={len(pairs)+1} format=3]\n\n'
 for ch,r in pairs:s+=f'[ext_resource type="Texture2D" path="../maps/{typ}_{ch}.png" id="{r}"]\n'
 s+=f'\n[resource]\nresource_name = "Bracken_{typ}_003"\nalbedo_texture = ExtResource("base")\nroughness_texture = ExtResource("rough")\nroughness_texture_channel = 0\nnormal_enabled = true\nnormal_texture = ExtResource("normal")\nnormal_scale = {0.62 if key=="Body" else 0.70}\nroughness = 1.0\nmetallic = 0.0\nmetallic_specular = {0.46 if key=="Body" else 0.55}\ntexture_filter = 5\ntexture_repeat = false\n'
 if key=='Body':s+='ao_enabled = true\nao_texture = ExtResource("occlusion")\nao_texture_channel = 0\n'
 (D/'materials'/f'{key}.tres').write_text(s)
s='[gd_scene load_steps=7 format=3]\n\n'
for k in ('Body','Glaze'):
 s+=f'[ext_resource type="Material" path="materials/{k}.tres" id="m_{k}"]\n'
 for t in ['Near','Far']:s+=f'[ext_resource type="ArrayMesh" path="meshes/{t}_{k}.obj" id="{t}_{k}"]\n'
s+='\n[node name="Bracken_GlazedFacingBrickHeel_003" type="Node3D"]\nmetadata/asset_id = "F-BRICK-003"\nmetadata/units = "metres"\nmetadata/origin = "bottom center datum"\nmetadata/collision_policy = "Decorative static fragment, no blocking or rigid body, no live destruction event"\n'
for t in ['Near','Far']:
 for k in ['Body','Glaze']:
  s+=f'\n[node name="{t}_{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{t}_{k}")\nmaterial_override = ExtResource("m_{k}")\n'
  s+=('visibility_range_end = 2.4\nvisibility_range_end_margin = 0.12\n' if t=='Near' else 'visibility_range_begin = 2.4\nvisibility_range_begin_margin = 0.12\nvisibility_range_end = 14.0\nvisibility_range_end_margin = 0.3\n')
(D/'F-BRICK-003.tscn').write_text(s)
probes={'coat':[],'pores':[]}
for w in [.09,.16,.235,.32,.42,.48,.548,.59,.651,.70]:
 s,r=layerparam(w);q=fxyz(1,s,r);probes['coat'].append({'w':w,'y':q[1],'intact_x':-.041+.029*w,'chip_x':q[0]-.46*glo(w),'distance_inside_stock_mm':glo(w)*460})
for p0 in PORES:
 s,r=p0[:2];y,z=y_z(s,r);ring=[y_z(*pore_point(p0,k*2*3.141592653589793/13,1.03)) for k in range(13)];probes['pores'].append({'center_yz':[y,z],'ring_yz':ring,'nominal_depth_mm':p0[5]*1000,'nominal_x_before_pore':fxyz(1,s,r)[0]})
(P/'proof'/'design-witnesses.json').write_text(json.dumps(probes,indent=2)+'\n')
