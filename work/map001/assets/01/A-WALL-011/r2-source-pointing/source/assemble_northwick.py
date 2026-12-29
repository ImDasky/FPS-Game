"""Native actual closed upper spandrel receiver. Exact original Ridgemere 250mm basis and measured source plaster phase."""
from pathlib import Path
import json,sys,math,shutil
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';F.mkdir(exist_ok=True);H=Path(sys.argv[1])
ex=json.loads((N/'source-dimensions.json').read_text());roles=ex['roles'];base='res://assets/map001/architecture/A-WALL-011/NorthwickPointedR2/'
def v(a):return 'Vector3('+','.join(str(round(x,9))for x in a)+')'
mats={'cast':'res://MAT_URB_Concrete_Cast_001.tres','brick':'res://MAT_URB_Brick_Aged_001.tres','plaster':'res://MAT_URB_Plaster_Painted_001.tres'}
s='[gd_scene format=3]\n'
for k,p in mats.items():s+=f'[ext_resource type="Material" path="{p}" id="{k}"]\n'
for k,r in roles.items():s+=f'[ext_resource type="Mesh" path="{base+r["file"]}" id="{k}"]\n'
# Actual static source core triangle collision, no hidden generic rectangular fill across the inset.
vv=[];faces=[]
for role in ['Core','Trim']:
 vv=[]
 for line in (N/roles[role]['file']).read_text().splitlines():
  if line.startswith('v '):vv.append([float(x)for x in line.split()[1:]])
  elif line.startswith('f '):faces.extend(vv[int(t.split('/')[0])-1]for t in line.split()[1:])
s+='[sub_resource type="ConcavePolygonShape3D" id="CoreCollision"]\nbackface_collision = true\ndata = PackedVector3Array('+','.join(str(x)for p in faces for x in p)+')\n'
s+='[node name="NorthwickUpperSpandrel" type="Node3D"]\n[node name="Visual" type="Node3D" parent="."]\n'
for k,r in roles.items():
 m='plaster' if k.startswith('Plaster')else 'brick' if k.startswith('Brick') else 'cast'
 s+=f'\n[node name="{k}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{m}")\n'
 if k=='BrickNear':s+='visibility_range_end = 4.0\n'
 elif k=='BrickFar':s+='visibility_range_begin = 4.0\nvisibility_range_end = 12.0\n'
 elif k=='BrickDistant':s+='visibility_range_begin = 12.0\n'
 elif k.endswith('Near'):s+='visibility_range_end = 7.0\n'
 elif k.endswith('Far'):s+='visibility_range_begin = 7.0\n'
s+='\n[node name="StaticStructure" type="StaticBody3D" parent="."]\n[node name="Core" type="CollisionShape3D" parent="StaticStructure"]\nshape = SubResource("CoreCollision")\n'
pf='PF_URB_NorthwickUpperSpandrel_011.tscn';(N/pf).write_text(s)
s='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+pf+'" id="corner"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn" id="wall"]\n[node name="AmberleyActualReceivingAssembly" type="Node3D"]\n[node name="UpperBay" parent="." instance=ExtResource("corner")]\n[node name="Incoming" parent="." instance=ExtResource("wall")]\nposition = Vector3(-4,0,-0.25)\n[node name="Outgoing" parent="." instance=ExtResource("wall")]\nposition = Vector3(4,0,-0.25)\n'
s+='\n[node name="ActualLowerStorey" parent="." instance=ExtResource("wall")]\nposition = Vector3(0,-3,-.25)\n'
s=s.replace('Vector3(0,-3,-.25)','Vector3(0,-3,-0.25)')
for name,pos,target,fov in [('WallEye',(3.65,1.58,3.55),(2.,1.85,-.08),52),('RecessEye',(.88,1.58,.74),(1.46,2.03,-.08),52),('LedgeEye',(1.08,1.55,.41),(1.49,1.19,.02),51),('GroundEye',(4.4,-1.45,5.9),(1.8,.6,-.01),60)]:
 d=[q-p for p,q in zip(pos,target)];rot=(math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0)
 s+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
s+='\n[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.32,0.80,0)\nshadow_enabled = true\n';fn='PF_NorthwickR2ActualAssembly_004.tscn';(F/fn).write_text(s)
out=H/'assets/map001/architecture/A-WALL-011/NorthwickPointedR2';out.mkdir(parents=True,exist_ok=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,out/p.name)
shutil.copy2(F/fn,H/fn);shutil.copy2(N/'source-dimensions.json',H/'northwick-r2-expected.json')
(D/'RECEIVE.md').write_text("""# Northwick A-WALL-011
Original contemporary upper-storey facade bay of 4m x3m, 250mm full mating depth, physical
blind brick spandrel with 130mm structural back and true varying 16bit source displacement.
Real molded closed cast sill/under-drip and upper head and stepped sides, no new gameplay opening.
Original Ridgemere neighboring walls mounted with actual local depth offset at (-4,0,-.25)
and (4,0,-.25). Diagnostic lower storey is another actual original wall y=-3.
Shared original K-BRICK-001/K-PLASTER-001 height/PBR and K-CONCRETE-001 cast material.
Same original 2m plaster texture phase and exact metre grid. Source kernel shared/reused from
verified Amberley R1.1 where practical. Rebuild form_upper_spandrel.py <brick original>
<plaster original> native; then assemble_northwick.py <existing disposable Godot 4.8 receiver>.
No actual live map placement, real structure/safety certification, independently certified AAA or
GPU performance claim. Private original dependency archives libfile_ed43cd341bf88191badc67f080282cd1
and libfile_cc0599ab48c08191a66e8b5239a43783.
""");print(pf)
