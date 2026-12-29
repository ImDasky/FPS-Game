"""Native 1m convex physical stepped masonry corner on exact A-WALL-007 Ridgemere 250mm basis."""
from pathlib import Path
import json,sys,math,shutil
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';H=Path(sys.argv[1])
ex=json.loads((N/'source-dimensions.json').read_text());roles=ex['roles'];base='res://assets/map001/architecture/A-CORNER-005/Kingswell/'
def v(a):return 'Vector3('+','.join(str(round(x,9))for x in a)+')'
mats={'cast':'res://MAT_URB_Concrete_Cast_001.tres','brick':'res://MAT_URB_Brick_Aged_001.tres','plaster':'res://MAT_URB_Plaster_Painted_001.tres'}
s='[gd_scene format=3]\n'
for k,p in mats.items():s+=f'[ext_resource type="Material" path="{p}" id="{k}"]\n'
for k,r in roles.items():s+=f'[ext_resource type="Mesh" path="{base+r["file"]}" id="{k}"]\n'
# Actual installed masonry envelope as four abutting static collider boxes.
# The visual source core is independently recessed, the installed individual brick layer closes it.
boxes={'FrontWing':(0,.535,-.25,0),'FrontPier':(.535,1.018,-.25,.018),'SidePier':(.75,1.018,-.465,-.25),'SideWing':(.75,1,-1,-.465)}
for k,(x,X,z,Z) in boxes.items():s+=f'[sub_resource type="BoxShape3D" id="Col{k}"]\nsize = {v((X-x,3,Z-z))}\n'
s+='\n[node name="KingswellConvexBondCorner005" type="Node3D"]\nmetadata/asset_id = "A-CORNER-005"\nmetadata/scope = "1m orthogonal corner, actual physical convex masonry setback and soldier course; 250mm full-depth sockets; static installed envelope; brick seams decorative."\n[node name="Visual" type="Node3D" parent="."]\n'
for k,r in roles.items():
 m='plaster' if k.startswith('Plaster') else 'brick' if k.startswith('Brick') or k=='Mortar' else 'cast'
 s+=f'\n[node name="{k}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{m}")\n'
 dis=4 if k.startswith('Brick') else 7
 if k.endswith('Near'):s+=f'visibility_range_end = {dis}.0\n'
 if k.endswith('Far'):s+=f'visibility_range_begin = {dis}.0\n'
s+='\n[node name="InstalledEnvelope" type="StaticBody3D" parent="."]\n'
for k,(x,X,z,Z) in boxes.items():s+=f'\n[node name="{k}" type="CollisionShape3D" parent="InstalledEnvelope"]\nshape = SubResource("Col{k}")\nposition = {v(((x+X)/2,1.5,(z+Z)/2))}\n'
pf='PF_URB_KingswellConvexBondCorner_005.tscn';(N/pf).write_text(s)
g='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+pf+'" id="corner"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn" id="wall"]\n[node name="KingswellActualReceivingAssembly" type="Node3D"]\n[node name="Corner" parent="." instance=ExtResource("corner")]\n[node name="Incoming" parent="." instance=ExtResource("wall")]\nposition = Vector3(-4,0,-0.25)\n[node name="Outgoing" parent="." instance=ExtResource("wall")]\nposition = Vector3(0.75,0,-1.0)\nrotation = Vector3(0,1.57079632679,0)\n'
for name,pos,target,fov in [
 ('CornerEye',(2.28,1.55,1.67),(.84,1.68,-.14),56),
 ('BondEye',(1.43,1.55,.61),(.89,1.55,-.07),49),
 ('SoldierEye',(1.70,1.55,.96),(.83,2.49,-.13),54),
 ('SideEye',(1.87,1.53,-.70),(1.,1.62,-.23),55),
 ('WholeEye',(3.58,1.53,3.23),(.77,1.58,-.22),52)]:
 d=[q-p for p,q in zip(pos,target)];rot=(math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0)
 g+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
g+='\n[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.32,0.80,0)\nshadow_enabled = true\n';fn='PF_KingswellActualReceivingAssembly_005.tscn';(F/fn).write_text(g)
out=H/'assets/map001/architecture/A-CORNER-005/Kingswell';out.mkdir(exist_ok=True,parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,out/p.name)
shutil.copy2(F/fn,H/fn);shutil.copy2(N/'source-dimensions.json',H/'kingswell-expected.json')
print(pf,fn)
