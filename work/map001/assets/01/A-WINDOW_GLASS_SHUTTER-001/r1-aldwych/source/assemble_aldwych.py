"""Stage exact original Ridgemere wall and existing licensed/original stock plus this stationary shutter artwork. No game/receiver assets overwritten."""
from pathlib import Path
import math,hashlib,json,sys
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';H=Path(sys.argv[1]);j=json.loads((N/'geometry.json').read_text());lk=json.loads((D/'source/stock-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for group in ['materials','receivers']:
 for p,e in lk[group].items():assert sha(H/p)==e['sha256'],p
def safe(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,p
 else:p.write_bytes(b)
mat='MAT_URB_AldwychStainedWood092_001.tres';text='''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-003/textures/Wood092_Color.png" id="col"]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-003/textures/Wood092_NormalGL.png" id="nrm"]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-003/textures/Wood092_Roughness.png" id="rgh"]
[resource]
resource_name = "Aldwych fictional soft satin brown exterior timber stain | existing CC0 Wood092"
albedo_color = Color(0.51, 0.42, 0.32, 1)
albedo_texture = ExtResource("col")
metallic = 0.0
roughness = 0.94
roughness_texture = ExtResource("rgh")
roughness_texture_channel = 0
normal_enabled = true
normal_texture = ExtResource("nrm")
normal_scale = 0.76
texture_repeat = true
'''
safe(N/mat,text.encode())
g='[gd_scene format=3]\n[ext_resource type="Material" path="'+mat+'" id="wood"]\n[ext_resource type="Material" path="res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres" id="powder"]\n[ext_resource type="Material" path="res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Buffer.tres" id="rubber"]\n'
for k,v in j['roles'].items():g+=f'[ext_resource type="Mesh" path="{v["file"]}" id="{k}"]\n'
g+='[sub_resource type="BoxShape3D" id="ClosedDecorativeLeafEnvelope"]\nsize = Vector3(0.32,1.34,0.046)\n[node name="AldwychParkedPair001" type="Node3D"]\nmetadata/asset_id = "A-WINDOW_GLASS_SHUTTER-001"\nmetadata/usage = "Fixed decorative louvre leaves only. No hinge operation, destruction or gameplay. Local receiver placement uses nominal exterior face +Z .25, actual measured seats."\n'
for tier in ['Near','Far','Common']:
 g+=f'[node name="{tier}" type="Node3D" parent="."]\n'
 for n in ['Timber','Slats','Hardware']if tier!='Common'else ['SeatPads']:
  role=n+tier if tier!='Common'else n;mt='wood'if n in ['Timber','Slats']else'powder'if n=='Hardware'else'rubber'
  g+=f'[node name="{n}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{role}")\nmaterial_override = ExtResource("{mt}")\n'
  if tier!='Common':g+=('visibility_range_end'if tier=='Near'else'visibility_range_begin')+' = 12.0\n'
g+='[node name="FixedLeafContact" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
for i,(a,b)in enumerate(j['leaf_x_m']):g+=f'[node name="Leaf{i}" type="CollisionShape3D" parent="FixedLeafContact"]\nposition = Vector3({(a+b)/2},1.67,0.315)\nshape = SubResource("ClosedDecorativeLeafEnvelope")\n'
pref='PF_URB_AldwychStationaryLouvrePair_001.tscn';safe(N/pref,g.encode());base='assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/'
s='[gd_scene format=3]\n[ext_resource type="PackedScene" path="res://'+base+pref+'" id="new"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn" id="wall"]\n[node name="AldwychActualRidgemereReceiver" type="Node3D"]\n[node name="OriginalRidgemere" parent="." instance=ExtResource("wall")]\n[node name="Aldwych" parent="." instance=ExtResource("new")]\n[node name="OriginalWestNeighbor" parent="." instance=ExtResource("wall")]\nposition = Vector3(-4,0,0)\n'
vv=lambda x:'Vector3('+','.join(str(round(y,9))for y in x)+')'
for name,at,tgt,fov in [('Eye',(1.95,1.55,2.50),(1.42,1.72,.28),58),('SeatEye',(.83,1.22,.72),(.95,1.18,.28),45),('SlatEye',(.80,1.61,.57),(.85,1.65,.31),48),('Oblique',(2.22,1.70,1.12),(1.37,1.71,.32),59),('Assembly',(1.35,1.88,4.30),(.82,1.49,.18),59)]:
 q=[b-a for a,b in zip(at,tgt)];rt=(math.atan2(q[1],math.hypot(q[0],q[2])),math.atan2(-q[0],-q[2]),0);s+=f'[node name="{name}" type="Camera3D" parent="."]\nposition = {vv(at)}\nrotation = {vv(rt)}\nfov = {fov}\nnear = 0.025\nfar = 36.0\n'
fx='PF_AldwychActualRidgemereReceiver_001.tscn';safe(F/fx,s.encode())
for p in N.iterdir():
 if p.suffix in ['.obj','.tres','.tscn','.import']:safe(H/base/p.name,p.read_bytes())
safe(H/fx,(F/fx).read_bytes());safe(H/'aldwych-expected.json',(N/'geometry.json').read_bytes());print('staged',pref,fx)
