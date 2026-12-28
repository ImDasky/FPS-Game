"""Generate the two native held near-material overrides from frozen R4; keep ALL original gameplay/rendered geometry and all other materials, keep R4 screen-displacement unchanged. A single 24x24 RGB linear data sample changes absorption only. When run from the repository r4 and r5 are siblings."""
from pathlib import Path
import os,hashlib,re,json
P=Path(__file__).resolve().parents[1];R4=Path(os.environ.get('COMBER_R4',P.parent/'r4')).resolve();M=P/'production/materials'
old=(R4/'production/materials/Comber_CloseOptical.gdshader').read_text()
assert old.count('vec3 attenuation=exp(-absorption_per_m*travel);')==1
shader=old.replace('uniform sampler2D mesh_caliper', 'uniform sampler2D escape_path_lut : hint_default_white, repeat_disable, filter_linear;\nuniform sampler2D mesh_caliper')
shader=shader.replace('vec3 attenuation=exp(-absorption_per_m*travel);','''// One linear geometry-derived angular lookup, not a camerabaked tint. Refracted screen coordinates remain unchanged.
 vec3 optical_path_rgb=texture(escape_path_lut,UV).rgb;
 float inside_path_encoding=(nv<=0.51)
  ? mix(optical_path_rgb.r,optical_path_rgb.g,clamp((nv-0.14)/0.37,0.0,1.0))
  : mix(optical_path_rgb.g,optical_path_rgb.b,clamp((nv-0.51)/0.38,0.0,1.0));
 float absorption_travel=travel*exp2(-1.25+3.25*inside_path_encoding);
 vec3 attenuation=exp(-absorption_per_m*absorption_travel);''')
(M/'Comber_EscapePath.gdshader').write_text(shader)
for nm in ('AmberHeel','OliveShoulder'):
 old=(R4/f'production/materials/{nm}_Optic.tres').read_text()
 st=old.replace('load_steps=5','load_steps=6').replace('Comber_CloseOptical.gdshader','Comber_EscapePath.gdshader').replace('path="../maps/', 'path="../../../r4/production/maps/')
 st=st.replace('[resource]',f'[ext_resource type="Texture2D" path="../maps/{nm}_OpticalPath.png" id="path"]\n\n[resource]').replace(f'Comber_{nm}_near_opaque_screen_optical',f'Comber_{nm}_near_mesh_path_absorption')
 (M/(nm+'_EscapePath.tres')).write_text(st+'shader_parameter/escape_path_lut = ExtResource("path")\n')
scene='''[gd_scene load_steps=4 format=3]

[ext_resource type="PackedScene" path="../../r4/production/F-GLASS_PILE-002.tscn" id="base"]
[ext_resource type="Material" path="materials/AmberHeel_EscapePath.tres" id="amber"]
[ext_resource type="Material" path="materials/OliveShoulder_EscapePath.tres" id="olive"]

[node name="Comber_TumbledBottleGlass" instance=ExtResource("base")]
metadata/optics_scope = "Fitted escape-path attenuation on two close fragments only; screen displacement, far fallback, collision, other materials and all geometry inherit R4. Native GPU pixels pending."

[node name="Near_AmberHeel" parent="." index="0"]
material_override = ExtResource("amber")

[node name="Near_OliveShoulder" parent="." index="2"]
material_override = ExtResource("olive")
'''
(P/'production/F-GLASS_PILE-002.tscn').write_text(scene)
