"""Create original plain native neutral distance test plates; they are NOT a map or
baseline environment geometry. Actual same diagnostic dimensions reused in Blender."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1];poses=[]
for distance,ratio in [(8,-.40),(28,-.135),(65,.135),(110,.40)]:
 poses.append({'id':f'D{distance}','distance_m':distance,'center':(distance*ratio,max(1.55+distance*.035,distance*.10+.04),-distance),'width':distance*.16,'height':distance*.20,'depth':.08*distance})
st='''[gd_scene load_steps=15 format=3]

[ext_resource type="Environment" path="../ENV_URB_HazeExterior_001.tres" id="preset"]
[sub_resource type="Environment" id="base"]
background_mode=1
background_color=Color(0.49,0.58,0.62,1)
ambient_light_source=2
ambient_light_color=Color(0.735,0.79,0.85,1)
ambient_light_energy=0.71
tonemap_mode=2
[sub_resource type="StandardMaterial3D" id="dark"]
albedo_color=Color(0.15,0.18,0.19,1)
roughness=0.89
[sub_resource type="StandardMaterial3D" id="light"]
albedo_color=Color(0.68,0.67,0.62,1)
roughness=0.89
[sub_resource type="StandardMaterial3D" id="pave"]
albedo_color=Color(0.36,0.38,0.38,1)
roughness=0.92
[sub_resource type="BoxMesh" id="plane"]
size=Vector3(170,0.10,160)
material=SubResource("pave")
'''
def v(a):return 'Vector3('+', '.join(f'{x:.8g}' for x in a)+')'
for i,p in enumerate(poses):
  for tone in ['dark','light']:
    st+=f'[sub_resource type="BoxMesh" id="{tone}{i}"]\nsize={v((p["width"]/2,p["height"],p["depth"]))}\nmaterial=SubResource("{tone}")\n'
st+='''[node name="DepthHazeFixture" type="Node3D"]
metadata/scope = "Synthetic neutral distance swatches for atmospheric parameter evaluation, NOT new map geometry"
[node name="BaseEnvironment" type="WorldEnvironment" parent="."]
environment=SubResource("base")
[node name="FixedDirectional" type="DirectionalLight3D" parent="."]
rotation=Vector3(-0.646,-0.646,0)
light_energy=1.28
light_color=Color(1,0.91,0.79,1)
shadow_enabled=true
[node name="NeutralGround" type="MeshInstance3D" parent="."]
position=Vector3(0,-0.05,-69)
mesh=SubResource("plane")
[node name="Eye155" type="Camera3D" parent="."]
position=Vector3(0,1.55,0)
fov=56.0
far=180.0
current=true
[node name="ProfileMarker" type="Node3D" parent="."]
metadata/fog_resource = "O-FOG-001"
'''
for i,p in enumerate(poses):
 name=p['id'];st+=f'\n[node name="{name}" type="Node3D" parent="."]\nposition={v(p["center"])}\nmetadata/plane_test_depth_m={p["distance_m"]}\n'
 for j,tone in enumerate(['dark','light']):
  pos=(-p['width']/4 if j==0 else p['width']/4,0.,0.)
  st+=f'[node name="{tone.title()}" type="MeshInstance3D" parent="{name}"]\nposition={v(pos)}\nmesh=SubResource("{tone}{i}")\n'
(r/'production/inspection/depth_fixture.tscn').write_text(st)
(r/'evidence/fixture-poses.json').write_text(json.dumps(poses,indent=2)+'\n')
