"""Stage new supplemental 1.5m wings and 4 original held Brackenwell corner instances as a 4m square isolated contact fixture. No old source changes. Geometry-only room test, no playable access."""
from pathlib import Path
import math,hashlib,json,sys,shutil
D=Path(__file__).resolve().parents[1];N=D/'native';stock,host=map(Path,sys.argv[1:]);assert not host.exists();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();L=json.loads((D/'source/existing-stock-lock.json').read_text());assert all(sha(stock/p)==v['sha256']for p,v in L['files'].items())
for p in stock.rglob('*'):
 if not p.is_file():continue
 q=p.relative_to(stock)
 if '.godot'in q.parts or p.suffix=='.log':continue
 dst=host/q;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
j=json.loads((N/'geometry.json').read_text())
for variant in ['A','B']:
 s='[gd_scene format=3]\n[ext_resource type="Material" path="res://MAT_URB_Plaster_Painted_001.tres" id="plaster"]\n[ext_resource type="Material" path="res://assets/map001/architecture/A-INT-008/Briarwell/MAT_URB_BriarwellWood092Varnish_008.tres" id="wood"]\n'
 for role in ['Core','WoodNear','WoodFar','Plaster'+variant+'Near','Plaster'+variant+'Far']:s+=f'[ext_resource type="Mesh" path="{j["roles"][role]["file"]}" id="{role}"]\n'
 for name,size in [('Core','1.5,3,0.15'),('Skirt','1.5,0.09,0.018'),('Cap','1.5,0.051,0.028')]:s+=f'[sub_resource type="BoxShape3D" id="{name}"]\nsize = Vector3({size})\n'
 s+='[node name="BriarwellShortWing'+variant+'" type="Node3D"]\nmetadata/scope = "Supplemental 1.5m original wainscot straight wing, 3 true .5m bays, no baseline inventory increment."\n'
 s+='[node name="Core" type="MeshInstance3D" parent="."]\nmesh = ExtResource("Core")\nmaterial_override = ExtResource("plaster")\n'
 for tier in ['Near','Far']:
  s+=f'[node name="{tier}" type="Node3D" parent="."]\n'
  for role,material in [('Plaster','plaster'),('Wood','wood')]:
   rid=role+(variant if role=='Plaster' else '')+tier
   s+=f'[node name="{role}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{rid}")\nmaterial_override = ExtResource("{material}")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 5.0\n'
 s+='[node name="StaticWing" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for name,at in [('Core','.75,1.5,.075'),('Skirt','.75,.045,.157'),('Cap','.75,.999,.162')]:
  at=','.join(str(float(v))for v in at.split(','))
  s+=f'[node name="{name}" type="CollisionShape3D" parent="StaticWing"]\nposition = Vector3({at})\nshape = SubResource("{name}")\n'
 (N/f'PF_URB_BriarwellShortWing{variant}_001.tscn').write_text(s)
dest=host/'assets/map001/architecture/Supplemental/BriarwellShortWing';dest.mkdir(parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,dest/p.name)
s='''[gd_scene format=3]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-CORNER-006/Brackenwell/PF_URB_BrackenwellReentrantDadoCorner_006.tscn" id="corner"]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/Supplemental/BriarwellShortWing/PF_URB_BriarwellShortWingA_001.tscn" id="A"]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/Supplemental/BriarwellShortWing/PF_URB_BriarwellShortWingB_001.tscn" id="B"]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-ROOF-003/Kirkstead/PF_URB_KirksteadLayeredRoof_003.tscn" id="roof"]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn" id="floor"]
[node name="BriarwellShortWingFullPerimeterDiagnostic001" type="Node3D"]
metadata/scope = "4m closed perimeter geometric contact fixture, two phases each 1.5m, four already held corner candidates, exact old floor/roof; intentionally no door/access; no playable or integrated room."
[node name="ExistingRoof" parent="." instance=ExtResource("roof")]
'''
vv=lambda a:'Vector3('+','.join(str(round(x,9))for x in a)+')'
corners=[(3.5,0,0.),(4,3.5,-math.pi/2),(.5,4,-math.pi),(0,.5,math.pi/2)]
wings=[(.5,0,0.),(4,.5,-math.pi/2),(3.5,4,-math.pi),(0,3.5,math.pi/2)]
vectors=[(1,0),(0,1),(-1,0),(0,-1)]
for i,(x,z,angle)in enumerate(corners):s+=f'[node name="Corner{i}" parent="." instance=ExtResource("corner")]\nposition = {vv((x,-3.16,z))}\nrotation = {vv((0,angle,0))}\n'
for i,(x,z,angle)in enumerate(wings):
 dx,dz=vectors[i]
 for k,phase in enumerate(['A','B']):s+=f'[node name="Wing{i}{phase}" parent="." instance=ExtResource("{phase}")]\nposition = {vv((x+1.5*k*dx,-3.16,z+1.5*k*dz))}\nrotation = {vv((0,angle,0))}\n'
for x in range(2):
 for z in range(2):s+=f'[node name="Floor{x}_{z}" parent="." instance=ExtResource("floor")]\nposition = {vv((2*x,-3.16,2*z))}\n'
for name,at,tgt,fov in [('Eye',(1.20,-1.61,2.86),(3.75,-2.18,.24),64),('CornerEye',(2.92,-2.15,.91),(3.84,-2.12,.20),60),('MidEye',(2.02,-2.15,1.15),(2.02,-2.26,.15),53)]:
 p=[b-a for a,b in zip(at,tgt)];rot=(math.atan2(p[1],math.hypot(p[0],p[2])),math.atan2(-p[0],-p[2]),0.);s+=f'[node name="{name}" type="Camera3D" parent="."]\nposition = {vv(at)}\nrotation = {vv(rot)}\nfov = {fov}.0\nnear = 0.025\nfar = 36.0\n'
f='PF_BriarwellShortWingFullPerimeterDiagnostic001.tscn';(D/'fixtures'/f).write_text(s);(host/f).write_text(s)
print('staged exact',len(L['files']),'existing 2m, new held corner and shared stock')
