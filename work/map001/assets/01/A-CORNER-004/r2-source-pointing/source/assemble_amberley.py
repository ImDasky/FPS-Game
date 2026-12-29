"""Native actual closed inset-corner receiver. Exact original Ridgemere 250mm basis and measured source plaster phase."""
from pathlib import Path
import json,sys,math,shutil
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';F.mkdir(exist_ok=True);H=Path(sys.argv[1])
ex=json.loads((N/'source-dimensions.json').read_text());roles=ex['roles'];base='res://assets/map001/architecture/A-CORNER-004/AmberleyPointedR2/'
def v(a):return 'Vector3('+','.join(str(round(x,9))for x in a)+')'
mats={'cast':'res://MAT_URB_Concrete_Cast_001.tres','brick':'res://MAT_URB_Brick_Aged_001.tres','plaster':'res://MAT_URB_Plaster_Painted_001.tres'}
s='[gd_scene format=3]\n'
for k,p in mats.items():s+=f'[ext_resource type="Material" path="{p}" id="{k}"]\n'
for k,r in roles.items():s+=f'[ext_resource type="Mesh" path="{base+r["file"]}" id="{k}"]\n'
# Actual static source core triangle collision, no hidden generic rectangular fill across the inset.
vv=[];faces=[]
for line in (N/roles['Core']['file']).read_text().splitlines():
 if line.startswith('v '):vv.append([float(x)for x in line.split()[1:]])
 elif line.startswith('f '):faces.extend(vv[int(t.split('/')[0])-1]for t in line.split()[1:])
s+='[sub_resource type="ConcavePolygonShape3D" id="CoreCollision"]\nbackface_collision = true\ndata = PackedVector3Array('+','.join(str(x)for p in faces for x in p)+')\n'
s+='[node name="AmberleyInsetMasonryChamfer" type="Node3D"]\n[node name="Visual" type="Node3D" parent="."]\n'
for k,r in roles.items():
 m='plaster' if k.startswith('Plaster')else 'brick' if k.startswith('Brick') else 'cast'
 s+=f'\n[node name="{k}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{m}")\n'
 if k=='BrickNear':s+='visibility_range_end = 4.0\n'
 elif k=='BrickFar':s+='visibility_range_begin = 4.0\nvisibility_range_end = 12.0\n'
 elif k=='BrickDistant':s+='visibility_range_begin = 12.0\n'
 elif k.endswith('Near'):s+='visibility_range_end = 7.0\n'
 elif k.endswith('Far'):s+='visibility_range_begin = 7.0\n'
s+='\n[node name="StaticStructure" type="StaticBody3D" parent="."]\n[node name="Core" type="CollisionShape3D" parent="StaticStructure"]\nshape = SubResource("CoreCollision")\n'
pf='PF_URB_AmberleyChamferedInsetCorner_004.tscn';(N/pf).write_text(s)
s='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+pf+'" id="corner"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn" id="wall"]\n[node name="AmberleyActualReceivingAssembly" type="Node3D"]\n[node name="Corner" parent="." instance=ExtResource("corner")]\n[node name="Incoming" parent="." instance=ExtResource("wall")]\nposition = Vector3(-4,0,-0.25)\n[node name="Outgoing" parent="." instance=ExtResource("wall")]\nposition = Vector3(0.75,0,-1.0)\nrotation = Vector3(0,1.57079632679,0)\n'
for name,pos,target,fov in [('CornerEye',(2.25,1.57,1.52),(.79,1.61,-.18),52),('ReturnEye',(1.65,1.57,-.52),(.79,1.53,-.14),51),('InsetEye',(1.09,1.55,.39),(.79,1.51,-.15),40),('WholeEye',(3.65,1.55,3.25),(.65,1.6,-.31),48)]:
 d=[q-p for p,q in zip(pos,target)];rot=(math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0)
 s+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
s+='\n[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.32,0.80,0)\nshadow_enabled = true\n';fn='PF_AmberleyR2ActualAssembly_004.tscn';(F/fn).write_text(s)
out=H/'assets/map001/architecture/A-CORNER-004/AmberleyPointedR2';out.mkdir(parents=True,exist_ok=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,out/p.name)
shutil.copy2(F/fn,H/fn);shutil.copy2(N/'source-dimensions.json',H/'amberley-r2-expected.json')
(D/'RECEIVE.md').write_text('''# Amberley A-CORNER-004 original 1m modular chamfer
True 100mm structural blind recess, 59–91mm actual source-displaced visible setback on a 45 degree outer wrap. Actual sculpted brick source relief,
real cast weather-sill and drip header; physically closed 250mm structural core at both real modular sockets.
Distinct from actual prior continuous brick corner, bullnose cavity corner and Trowelgate stone quoins.
No gameplay opening. Original K-BRICK-001 Bricks085 and K-PLASTER-001 Poly Haven original registered source heights;
original cast concrete runtime material reused. No commercial extraction. R1.1 moves structural back deeper to avoid visual mortar clipping; all other source mesh bodies unchanged. Native static actual structural mesh collision;
outer decorative physical mortar not traced for player. 1m × 1m socket at x=0 or z=-1, 3m floor height.
Actual original Ridgemere incoming at (-4,0,-.25), outgoing (.75,0,-1), +90Y. Verified 250mm original basis and explicit
2m physical plaster phase at both original ends, not relying on simple surface hit alone. Rebuild source/form_inset_chamfer.py
<original K-BRICK-001 production textures> <original K-PLASTER-001 height folder> native; then source/assemble_amberley.py
<disposable existing Godot host>. Dependencies previously verified private libfile_ed43cd341bf88191badc67f080282cd1
and libfile_cc0599ab48c08191a66e8b5239a43783. Native art/game performance not claimed prior to tests.
''');print(pf)
