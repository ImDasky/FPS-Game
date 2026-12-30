"""Original new Kingsgate static trim scene using exact previously verified original Ridgemere wall and material bodies. Scope: isolated receiving fixture; no live game edits."""
from pathlib import Path
import sys,math,json,hashlib,importlib.util,numpy as np
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';host,kernel=map(Path,sys.argv[1:3]);lk=json.loads((D/'source/existing-stock-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(kernel)==lk['profile_kernel']['sha256'];sp=importlib.util.spec_from_file_location('K',kernel);K=importlib.util.module_from_spec(sp);sp.loader.exec_module(K)
for g in ['materials','receivers']:
 for p,e in lk[g].items():assert sha(host/p)==e['sha256'],p
def save(p,s):
 p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists():assert p.read_text()==s,p
 else:p.write_text(s)
j=json.loads((N/'geometry.json').read_text());p=j['profile_yz_absolute'];q=K.Mesh('NominalTrimClosed');K.extrude(q,'continuous_smooth_nominal_profile',p,0,2,lambda x,y,z:(x,y,z))
# Static, low-poly actual concave nominal profile (no decorative joint microcontact). Backfaces explicitly closed for reliable queries.
faces=np.asarray(q.v)[np.asarray(q.f)].reshape(-1);t='[gd_resource type="ConcavePolygonShape3D" format=3]\n[resource]\nbackface_collision = true\ndata = PackedVector3Array('+','.join(str(round(float(v),8))for v in faces)+')\n';col='COL_URB_KingsgateNominalProfile_003.tres';save(N/col,t)
g='[gd_scene format=3]\n[ext_resource type="Material" path="res://MAT_URB_Stone_Plinth_001.tres" id="stone"]\n[ext_resource type="Material" path="res://MAT_URB_Concrete_Cast_001.tres" id="binder"]\n[ext_resource type="Shape3D" path="'+col+'" id="shape"]\n'
for k,v in j['roles'].items():g+=f'[ext_resource type="Mesh" path="{v["file"]}" id="{k}"]\n'
g+='[node name="KingsgateStoneStringcourse003" type="Node3D"]\nmetadata/asset_id = "A-ARCHITECTURAL_TRIM-003"\nmetadata/usage = "Metre-local 2m exterior stringcourse aligned to original nominal wall front +Z .25; actual recessed joints and underside lip. Static fictional decor, no active systems."\n'
for tier in ['Near','Far','Common']:
 g+=f'[node name="{tier}" type="Node3D" parent="."]\n'
 for name in ['Stone']if tier!='Common'else ['Backing','Joint']:
  key=name+tier if tier!='Common'else name;mt='stone'if name=='Stone'else'binder'
  g+=f'[node name="{name}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{key}")\nmaterial_override = ExtResource("{mt}")\n'
  if tier!='Common':g+=('visibility_range_end'if tier=='Near'else'visibility_range_begin')+' = 12.0\n'
g+='[node name="StaticTrimBody" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="NominalExactCrossSection" type="CollisionShape3D" parent="StaticTrimBody"]\nshape = ExtResource("shape")\n'
pref='PF_URB_KingsgateStoneStringcourse_003.tscn';save(N/pref,g)
base='assets/map001/architecture/A-ARCHITECTURAL_TRIM-003/Kingsgate/'
s='[gd_scene format=3]\n[ext_resource type="PackedScene" path="res://'+base+pref+'" id="new"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn" id="old"]\n[node name="KingsgateActualRidgemereJoinedBands" type="Node3D"]\n[node name="OriginalRidgemere" parent="." instance=ExtResource("old")]\n[node name="OriginalWestNeighbor" parent="." instance=ExtResource("old")]\nposition = Vector3(-4,0,0)\n'
for k,x in [('WestTrim',-2.),('Kingsgate',0.),('EastTrim',2.)]:s+=f'[node name="{k}" parent="." instance=ExtResource("new")]\nposition = Vector3({x},0,0)\n'
vv=lambda a:'Vector3('+','.join(str(round(x,9))for x in a)+')'
for name,at,tgt,fov in [('Eye',(1.53,1.55,2.75),(1.88,.78,.27),58),('JointEye',(.43,.73,.63),(.665,.659,.315),48),('DripEye',(.88,.575,.66),(.84,.69,.324),49),('Assembly',(1.30,1.53,4.75),(.12,.85,.22),59),('MatingEye',(1.76,.74,.63),(2.,.655,.307),46)]:
 q=[b-a for a,b in zip(at,tgt)];rot=(math.atan2(q[1],math.hypot(q[0],q[2])),math.atan2(-q[0],-q[2]),0);s+=f'[node name="{name}" type="Camera3D" parent="."]\nposition = {vv(at)}\nrotation = {vv(rot)}\nfov = {fov}\nnear = 0.025\nfar = 38.0\n'
fx='PF_KingsgateActualRidgemereJoinedBands_003.tscn';save(F/fx,s)
for p in N.iterdir():
 if p.suffix in ['.tscn','.tres','.obj','.import']:
  f=host/base/p.name;f.parent.mkdir(parents=True,exist_ok=True)
  if f.exists():assert f.read_bytes()==p.read_bytes()
  else:f.write_bytes(p.read_bytes())
save(host/fx,s);(host/'kingsgate-geometry.json').write_bytes((N/'geometry.json').read_bytes());print('actual original nominal concave trim profile',len(faces)/9,'tris')
