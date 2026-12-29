"""Native Godot 4.8 solid staggered corner + two actual existing wall receiver fixture."""
from pathlib import Path
import sys,math,json,shutil
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';F.mkdir(exist_ok=True);H=Path(sys.argv[1])
rep=json.loads((N/'source-dimensions.json').read_text());roles=rep['roles'];base='res://assets/map001/architecture/A-CORNER-003/TrowelgateR3/'
def v(a):return 'Vector3('+','.join(str(round(x,9))for x in a)+')'
mats={'core':'res://MAT_URB_Concrete_Cast_001.tres','stone':'res://MAT_URB_Stone_Plinth_001.tres','plaster':'res://MAT_URB_Plaster_Painted_001.tres'}
s='[gd_scene format=3]\n'
for k,p in mats.items():s+=f'[ext_resource type="Material" path="{p}" id="{k}"]\n'
for k,row in roles.items():s+=f'[ext_resource type="Mesh" path="{base+row["file"]}" id="{k}"]\n'
# Incoming and outgoing L arm collision, exactly at standard 0.5m corner sockets. No collider spans the inner re-entrant pocket.
cols={'Front':((.25,1.5,-.125),(.5,3,.25)),'Return':((.375,1.5,-.375),(.25,3,.25))}
for k,(pos,size)in cols.items():s+=f'[sub_resource type="BoxShape3D" id="COL{k}"]\nsize = {v(size)}\n'
s+='\n[node name="TrowelgateExteriorQuoinCorner" type="Node3D"]\n[node name="Visual" type="Node3D" parent="."]\n'
for k,row in roles.items():
 mat='core' if k=='Core' else 'stone' if k.startswith('Quoin') else 'plaster'
 s+=f'\n[node name="{k}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{mat}")\n'
 if k.endswith('Near'):s+='visibility_range_end = 6.0\n'
 if k.endswith('Far'):s+='visibility_range_begin = 6.0\n'
s+='\n[node name="CornerCollision" type="StaticBody3D" parent="."]\n'
for k,(pos,size)in cols.items():s+=f'\n[node name="{k}" type="CollisionShape3D" parent="CornerCollision"]\nshape = SubResource("COL{k}")\nposition = {v(pos)}\n'
pf='PF_URB_TrowelgateQuoinCorner_003.tscn';(N/pf).write_text(s)
g='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+pf+'" id="turn"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn" id="wall"]\n[node name="TrowelgateR3ActualAssembly" type="Node3D"]\n[node name="Turn" parent="." instance=ExtResource("turn")]\n[node name="Incoming" parent="." instance=ExtResource("wall")]\nposition = Vector3(-4,0,-0.25)\n[node name="Outgoing" parent="." instance=ExtResource("wall")]\nposition = Vector3(0.25,0,-0.5)\nrotation = Vector3(0,1.57079632679,0)\n[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.32,0.80,0)\nshadow_enabled = true\n'
for name,pos,target,fov in [('CornerEye',(2.44,1.57,1.78),(.4,1.53,-.15),53),('QuoinEye',(1.23,1.52,.66),(.409,1.51,-.077),43),('SideEye',(2.25,1.51,-1.05),(.46,1.54,-.2),47),('WholeEye',(3.6,1.54,3.25),(.15,1.53,-.45),52)]:
 dx,dy,dz=[q-p for p,q in zip(pos,target)];r=(math.atan2(dy,math.hypot(dx,dz)),math.atan2(-dx,-dz),0)
 g+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(r)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
fixture='PF_TrowelgateR3Assembly_003.tscn';(F/fixture).write_text(g)
doc='''# A-CORNER-003 Trowelgate
Contemporary plastered masonry on a 0.5m × 0.5m 90-degree modular return, nominal 3m storey; actual alternately
staggered pale stone quoins with closed wrap geometry, 8mm recessed mortar beds, physical shaped outer arris and
19mm plaster coat. Existing CC0 Poly Haven Worn Rock Natural 01 and Painted Plaster Wall, source tile 2m;
physical stone relief normalized gain 20mm, plaster 5mm dose, NOT calibrated supplier displacement.
No commercial extraction. Use native unmodified existing matte stone/plaster and cast mortar material.
Incoming socket x=0, z -0.25..0; outgoing socket z=-0.5, x .25.. .5. +Y up metres. Original prior wall
A-WALL-007 incoming at (-4,0,-.25), outgoing at (.25,0,-.5), rotated +90 degrees about Y.
Run source/form_quoin_return.py <verified stone donor originals> <verified plaster source> native.
Install with source/assemble_corner.py <disposable original Godot receiver>. Native impostor not used.
Existing verified private donor archive libfile_6cf0b44bb84881918a0b285e225829d4 (stone height)
and libfile_cc0599ab48c08191a66e8b5239a43783 (plaster native/raw height, actual A-WALL-007).
R3 preserves the exact corrected R2 basis and plaster source. Three restrained physical external bevel losses; original material and core unchanged. Source geometry authored in original module and shared material families; not an actual assembled map, art approval,
GPU measurement, gameplay logic, or destruction-ready variation. All draw meshes saved before rendering.
'''
(D/'RECEIVE.md').write_text(doc)
out=H/'assets/map001/architecture/A-CORNER-003/TrowelgateR3';out.mkdir(parents=True,exist_ok=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,out/p.name)
shutil.copy2(F/fixture,H/fixture);shutil.copy2(N/'source-dimensions.json',H/'trowelgate-r3-expected.json')
print(pf)
