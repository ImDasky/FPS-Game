"""Native exact original exposed beam and original Merrin orthogonal receiver plus same-kit beam continuation. Stage only newly created files, exact prior stock read-only. Godot world +Y plenum -Y room."""
from pathlib import Path
import json,sys,math,hashlib
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';h=Path(sys.argv[1]);j=json.loads((N/'source-dimensions.json').read_text());lock=json.loads((D/'source/existing-dependency-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for k,e in list(lock['existing_stock_lock']['materials'].items())+list(lock['existing_stock_lock']['receivers'].items()):assert sha(h/k)==e['sha256'],k
def safe(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,p
 else:p.write_bytes(b)
def vec(a):return 'Vector3('+','.join(str(round(v,9))for v in a)+')'
base='res://assets/map001/architecture/A-CEILING-004/Cairnwell/';roles=j['roles'];g='[gd_scene format=3]\n[ext_resource type="Material" path="res://MAT_URB_Concrete_Cast_001.tres" id="concrete"]\n'
for k,v in roles.items():g+=f'[ext_resource type="Mesh" path="{v["file"]}" id="{k}"]\n'
g+='[sub_resource type="BoxShape3D" id="CeilingSlabClosed"]\nsize = Vector3(4,0.16,4)\n[sub_resource type="ConvexPolygonShape3D" id="ActualBeamClosed"]\npoints = PackedVector3Array('+','.join(str(float(v)) for z in [0,4] for x,y in j['actual_beam_profile_xy_m'] for v in (x,y,z))+')\n\n[node name="CairnwellExposedBeamSoffit004" type="Node3D"]\nmetadata/asset_id = "A-CEILING-004"\nmetadata/nominal_grid_m = Vector3(4,0.16,4)\nmetadata/beam_depth_nominal_m = 0.181\nmetadata/usage = "Original static exposed concrete downstand ceiling. Exact x slab connection to standard 4m module; z beam profile socket matches same module. Decorative backed recesses are non-traversable. Use nominal slab y=0 and beam y=-0.181 for headroom. No game system changes."\n'
for tier in ('Near','Far','Common'):
 g+=f'\n[node name="{tier}" type="Node3D" parent="."]\n'
 for role in (['Slab'+tier,'Beam'+tier] if tier!='Common' else ['Backing']):
  name=role.removesuffix(tier) if tier!='Common' else role;g+=f'\n[node name="{name}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{role}")\nmaterial_override = ExtResource("concrete")\n'
  if tier=='Near':g+='visibility_range_end = 14.0\n'
  if tier=='Far':g+='visibility_range_begin = 14.0\n'
g+='\n[node name="StaticCeiling" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="ContinuousSlab" type="CollisionShape3D" parent="StaticCeiling"]\nshape = SubResource("CeilingSlabClosed")\nposition = Vector3(2,0.08,2)\n[node name="ExactBeamEnvelope" type="CollisionShape3D" parent="StaticCeiling"]\nshape = SubResource("ActualBeamClosed")\n';fn='PF_URB_CairnwellExposedBeamSoffit_004.tscn';safe(N/fn,g.encode())
f='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+fn+'" id="new"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-CEILING-002/PF_URB_MerrinRoundServiceCeiling_002.tscn" id="old"]\n[node name="CairnwellActualOrthogonalAndBeamJoin" type="Node3D"]\n[node name="Cairnwell" parent="." instance=ExtResource("new")]\n[node name="EastMerrin" parent="." instance=ExtResource("old")]\nposition = Vector3(4,0,0)\n[node name="WestMerrin" parent="." instance=ExtResource("old")]\nposition = Vector3(-4,0,0)\n[node name="NorthCairnwell" parent="." instance=ExtResource("new")]\nposition = Vector3(0,0,4)\n'
for cname,pos,tgt,fov in [('RoomEye',(3.1,-1.45,.42),(1.93,-.035,2.32),64),('JointEye',(1.34,-.29,.96),(1.08,0,1.25),52),('BeamEye',(1.24,-.39,1.79),(1.83,-.105,2.12),53),('ContinuationEye',(2.62,-.51,3.58),(2.06,-.11,4.04),65),('AssemblyEye',(2.85,-4.,2.88),(2.05,0,3.3),60)]:
 dd=[t-p for t,p in zip(tgt,pos)];rot=(math.atan2(dd[1],math.hypot(dd[0],dd[2])),math.atan2(-dd[0],-dd[2]),0);f+=f'\n[node name="{cname}" type="Camera3D" parent="."]\nposition = {vec(pos)}\nrotation = {vec(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
rf='PF_CairnwellActualOrthogonalBeamReceiver_004.tscn';safe(F/rf,f.encode());dest=h/'assets/map001/architecture/A-CEILING-004/Cairnwell'
for p in N.iterdir():
 if p.suffix in ['.tscn','.obj','.import']:safe(dest/p.name,p.read_bytes())
safe(h/rf,(F/rf).read_bytes());safe(h/'cairnwell-expected.json',(N/'source-dimensions.json').read_bytes());print('STAGED',dest,rf)
