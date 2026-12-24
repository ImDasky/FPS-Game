"""Original physically placed neutral receiver room used only for exposure QA."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
# Godot coordinates: X width, Y up, -Z forward. No game geometry.
mats={
 'wall':{'color':[.39,.37,.34],'rough':.86,'metal':0.},
 'floor':{'color':[.27,.28,.28],'rough':.82,'metal':0.},
 'offwhite':{'color':[.78,.77,.73],'rough':.83,'metal':0.},
 'mid':{'color':[.40,.39,.37],'rough':.78,'metal':0.},
 'charcoal':{'color':[.15,.17,.17],'rough':.82,'metal':0.},
 'steel':{'color':[.39,.40,.41],'rough':.31,'metal':.66},
 'light_cream':{'color':[.91,.89,.83],'rough':.69,'metal':0.}}
boxes=[
  ('Floor',[0,-.06,-3.65],[6.4,.12,7.3],'floor'),('Back',[0,1.5,-6.15],[6.4,3.,.15],'wall'),
  ('Left',[-3.14,1.50,-3.25],[.12,3.,5.85],'wall'),('Right',[3.14,1.50,-3.25],[.12,3.,5.85],'wall'),
  ('Ceiling',[0,3.06,-3.65],[6.4,.12,7.3],'offwhite'),
  ('NeutralReceiver',[0,1.35,-5.91],[2.55,1.2,.08],'mid'),
  ('DarkTile',[-.96,1.45,-5.80],[.50,.72,.10],'charcoal'),
  ('MidTile',[-.33,1.45,-5.80],[.50,.72,.10],'mid'),
  ('WhiteTile',[.30,1.45,-5.80],[.50,.72,.10],'offwhite'),
  ('CreamTile',[.94,1.45,-5.80],[.50,.72,.10],'light_cream'),
  ('SteelStrip',[1.62,1.45,-5.80],[.26,.72,.10],'steel'),
  ('LowShelf',[0,.69,-5.47],[2.68,.10,.55],'mid'),
  ('Baffle',[-1.6,2.24,-4.92],[.30,.90,.18],'wall'),
  ('LeftLowBlock',[-1.95,.51,-4.75],[.58,1.02,.80],'charcoal'),
  ('RightLitBlock',[1.93,.55,-4.65],[.62,1.10,.72],'light_cream')]
lights=[{'name':'BroadKey','point':[1.9,2.6,-3.8],'godot_energy':1.15,'godot_range':6.4,'color':[1.,.94,.85],'proxy_watt':460,'proxy_radius':.38},
        {'name':'SoftFill','point':[-2.1,2.0,-3.6],'godot_energy':.26,'godot_range':5.9,'color':[.81,.90,1.],'proxy_watt':68,'proxy_radius':.7}]
scene={'geometry':'neutral exposure test only; not a production map or baseline asset','camera':{'point':[0.,1.55,0.],'look':[0.,1.52,-5.5],'fov_vertical':52.0},'materials':mats,'boxes':boxes,'lights':lights}
def vec(a):return 'Vector3('+', '.join(f'{x:.8g}' for x in a)+')'
def col(a):return 'Color('+', '.join(f'{x:.8g}' for x in a)+', 1)'
s='[gd_scene format=3]\n\n'
s+='[sub_resource type="Environment" id="base"]\nbackground_mode = 1\nbackground_color = Color(0.49, 0.58, 0.62, 1)\nambient_light_source = 2\nambient_light_color = Color(0.735, 0.79, 0.85, 1)\nambient_light_energy = 0.71\ntonemap_mode = 2\n'
for n,m in mats.items():
 s+=f'\n[sub_resource type="StandardMaterial3D" id="{n}"]\nalbedo_color = {col(m["color"])}\nroughness = {m["rough"]}\nmetallic = {m["metal"]}\n'
for name,pos,size,mat in boxes:
 s+=f'\n[sub_resource type="BoxMesh" id="mesh_{name}"]\nsize = {vec(size)}\nmaterial = SubResource("{mat}")\n'
s+='\n[node name="InteriorExposureFixture" type="Node3D"]\nmetadata/scope = "Original diagnostic room only, not map asset"\n[node name="WorldEnvironment" type="WorldEnvironment" parent="."]\nenvironment = SubResource("base")\n[node name="Eye155" type="Camera3D" parent="."]\nposition = Vector3(0,1.55,0)\nrotation = Vector3(-0.00545449,0,0)\nfov = 52.0\ncurrent = true\n'
for name,pos,size,mat in boxes:
 s+=f'\n[node name="{name}" type="MeshInstance3D" parent="."]\nposition = {vec(pos)}\nmesh = SubResource("mesh_{name}")\n'
for L in lights:
 s+=f'\n[node name="{L["name"]}" type="OmniLight3D" parent="."]\nposition = {vec(L["point"])}\nlight_color = {col(L["color"])}\nlight_energy = {L["godot_energy"]}\nomni_range = {L["godot_range"]}\nshadow_enabled = true\n'
(r/'production/inspection/interior_exposure.tscn').write_text(s)
(r/'evidence/fixture-geometry.json').write_text(json.dumps(scene,indent=2)+'\n')
