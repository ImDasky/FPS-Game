"""Native non-enterable 4m modular zinc rainscreen service façade, original 250mm A-WALL-007 paired sockets.
Usage: python assemble_westbrook.py <disposable Godot host> <verified canonical K-METAL-001 R2 production dir>.
Exact existing stock staged only if not already present in the disposable host; no stock included in new asset archive/Git.
"""
from pathlib import Path
import json,sys,math,shutil,hashlib
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';H,Z=map(Path,sys.argv[1:]);ex=json.loads((N/'source-dimensions.json').read_text());roles=ex['roles'];base='res://assets/map001/architecture/A-WALL-012/Westbrook/'
locks=json.loads((D/'checks/dependency-lock.json').read_text());sourceby={x['name']:x for x in locks['deps']}
for name in ['MAT_URB_Zinc_Weathered_001.tres','TEX_URB_Zinc_Weathered_001_BaseColor.png','TEX_URB_Zinc_Weathered_001_NormalGL.png','TEX_URB_Zinc_Weathered_001_Roughness.png','TEX_URB_Zinc_Weathered_001_AO.png','TEX_URB_Zinc_Weathered_001_Metallic.png']:
 src=Z/name if name.endswith('.tres') else Z/'textures'/name
 dst=H/name if name.endswith('.tres') else H/'textures'/name
 assert hashlib.sha256(src.read_bytes()).hexdigest()==sourceby[name]['sha256']
 if not dst.exists():shutil.copy2(src,dst)
 else:assert src.read_bytes()==dst.read_bytes(),dst
def v(a):return 'Vector3('+','.join(str(round(x,9))for x in a)+')'
mats={'cast':'res://MAT_URB_Concrete_Cast_001.tres','brick':'res://MAT_URB_Brick_Aged_001.tres','plaster':'res://MAT_URB_Plaster_Painted_001.tres','zinc':'res://MAT_URB_Zinc_Weathered_001.tres'}
s='[gd_scene format=3]\n'
for k,p in mats.items():s+=f'[ext_resource type="Material" path="{p}" id="{k}"]\n'
for k,r in roles.items():s+=f'[ext_resource type="Mesh" path="{base+r["file"]}" id="{k}"]\n'
s+='[sub_resource type="BoxShape3D" id="FullClosedWall"]\nsize = Vector3(4,3,0.25)\n'
s+='\n[node name="WestbrookVentilatedServiceFacade012" type="Node3D"]\nmetadata/asset_id = "A-WALL-012"\nmetadata/construction = "4m by 3m solid 250mm socket; actual hollow thin-sheet rainscreen, rails, baffles, slotted vents in front of closed masonry. No door or enterable cavity."\n[node name="Visual" type="Node3D" parent="."]\n'
for k,r in roles.items():
 m='plaster' if k.startswith('Plaster') else 'brick' if k.startswith('Masonry') else 'cast' if k.startswith('Plinth') or k=='Core' else 'zinc'
 s+=f'\n[node name="{k}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{m}")\n'
 dis=5 if k.startswith('Cassette') else 7
 if k.endswith('Near'):s+=f'visibility_range_end = {dis}.0\n'
 if k.endswith('Far'):s+=f'visibility_range_begin = {dis}.0\n'
s+='\n[node name="ClosedPlayerEnvelope" type="StaticBody3D" parent="."]\n[node name="ClosedWall" type="CollisionShape3D" parent="ClosedPlayerEnvelope"]\nshape = SubResource("FullClosedWall")\nposition = Vector3(2,1.5,-0.125)\n'
pf='PF_URB_WestbrookVentilatedServiceFacade_012.tscn';(N/pf).write_text(s)
g='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+pf+'" id="wall"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn" id="prior"]\n[node name="WestbrookPairedActualReceiver" type="Node3D"]\n[node name="Westbrook" parent="." instance=ExtResource("wall")]\n[node name="Incoming" parent="." instance=ExtResource("prior")]\nposition = Vector3(-4,0,-0.25)\n[node name="Outgoing" parent="." instance=ExtResource("prior")]\nposition = Vector3(4,0,-0.25)\n'
for name,pos,target,fov in [
 ('StreetEye',(1.92,1.55,3.70),(2,1.55,-.02),61),
 ('JointEye',(1.03,1.52,.78),(1.23,1.39,-.02),52),
 ('RakingEye',(.42,1.56,.37),(1.35,1.44,-.015),52),
 ('VentEye',(1.55,.72,.76),(1.66,.454,-.02),48),
 ('AssemblyEye',(2.78,1.55,5.8),(2,1.58,-.01),64)]:
 d=[q-p for p,q in zip(pos,target)];rot=(math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0)
 g+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
g+='\n[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.32,0.80,0)\nshadow_enabled = true\n';fn='PF_WestbrookPairedActualReceiver_012.tscn';(F/fn).write_text(g)
out=H/'assets/map001/architecture/A-WALL-012/Westbrook';out.mkdir(exist_ok=True,parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,out/p.name)
shutil.copy2(F/fn,H/fn);shutil.copy2(N/'source-dimensions.json',H/'westbrook-expected.json')
print(pf,fn)
