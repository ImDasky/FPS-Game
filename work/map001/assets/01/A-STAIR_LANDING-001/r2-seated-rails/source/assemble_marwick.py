"""Native conservative continuous collision for actual existing RelayPlayer, no controller change."""
from pathlib import Path
import json,math,sys,shutil,hashlib
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';H,O=map(Path,sys.argv[1:]);F.mkdir(exist_ok=True)
ex=json.loads((N/'source-dimensions.json').read_text());roles=ex['roles'];base='res://assets/map001/architecture/A-STAIR_LANDING-001/MarwickR2/'
def v(t):return 'Vector3('+','.join(str(round(x,9))for x in t)+')'
s='[gd_scene format=3]\n[ext_resource type="Material" path="res://MAT_URB_Concrete_Cast_001.tres" id="concrete"]\n[ext_resource type="Material" path="res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres" id="powder"]\n[ext_resource type="Material" path="res://Map001/Props/C-TABLE-004/MAT_Tressa_R2_zinc.tres" id="zinc"]\n'
for k,r in roles.items():s+=f'[ext_resource type="Mesh" path="{base+r["file"]}" id="{k}"]\n'
def wedge(x0,x1,z0,z1,y0,y1,bottom,top=0):
 return [(x,y+d,z)for (y,z)in [(y0,z0),(y1,z1)]for x in [x0,x1]for d in [bottom,top]]
cols={}
for side in [0,1]:
 y0=1.5*side;z0=0 if side==0 else -2.52;sgn=-1 if side==0 else 1;x0,x1=(.075,1.20)if side==0 else(1.30,2.425)
 # Actual source corner and tread nose support; three slope segments per flight. First .22m ease begins within existing landing.
 control=[(z0-sgn*.080,y0),(z0+sgn*.14,y0+1/6),(z0+sgn*2.38,y0+1.5),(z0+sgn*2.52,y0+1.5)]
 for i,((zA,yA),(zB,yB))in enumerate(zip(control[:-1],control[1:])):
  cols[f'Run{side}_{i}']=wedge(x0,x1,zA,zB,yA,yB,-.18)
 # Separate continuous conservative guard band approximates actual rail/post opening dimensions for capsule-width character.
 for j,x in enumerate([.107,1.168] if side==0 else [1.332,2.393]):
  cols[f'Guard{side}_{j}']=wedge(x-.025,x+.025,z0,z0+sgn*2.52,y0,y0+1.5,.03,1.08)
for name,x0,x1,z0,z1,y in [('Lower',0,1.25,0,.5,0),('Middle',0,2.5,-3.5,-2.52,1.5),('Upper',1.25,2.5,0,.5,3)]:
 cols[name+'Landing']=wedge(x0,x1,z0,z1,y,y,-.18)
cols['RearGuard']=wedge(.022,2.478,-3.495,-3.445,1.5,1.5,.03,1.08)
for x in [.107,2.393]:cols[f'MiddleSide{x}']=wedge(x-.025,x+.025,-2.52,-3.47,1.5,1.5,.03,1.08)
cols['UpperInnerGuard']=wedge(1.307,1.357,0,.5,3,3,.03,1.08)
for k,pts in cols.items():
 s+=f'[sub_resource type="ConvexPolygonShape3D" id="COL{k}"]\npoints = PackedVector3Array('+','.join(str(round(x,9))for p in pts for x in p)+')\n'
s+='\n[node name="MarwickReturnStair" type="Node3D"]\n[node name="Visual" type="Node3D" parent="."]\n'
for k,r in roles.items():
 m='zinc' if k=='CosmeticHeads' else 'powder' if k in ['Rail','FootPlates'] else 'concrete';s+=f'\n[node name="{k}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{m}")\n'
 if k=='TreadsNear':s+='visibility_range_end = 7.0\n'
 if k=='TreadsFar':s+='visibility_range_begin = 7.0\n'
 if k=='CosmeticHeads':s+='visibility_range_end = 12.0\n'
s+='\n[node name="Collision" type="StaticBody3D" parent="."]\n'
for k in cols:s+=f'\n[node name="{k}" type="CollisionShape3D" parent="Collision"]\nshape = SubResource("COL{k}")\n'.replace('MiddleSide.','MiddleSide')
# All IDs/names legal strings if decimal dot omitted in middle side names.
s=s.replace('MiddleSide0.107','MiddleSideLeft').replace('MiddleSide2.393','MiddleSideRight').replace('MiddleSide0107','MiddleSideLeft').replace('MiddleSide2393','MiddleSideRight')
pf='PF_URB_MarwickTwoFlightReturnStair_001.tscn';(N/pf).write_text(s)
fix='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+pf+'" id="stair"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn" id="floor"]\n[node name="MarwickOriginalFloorFixture" type="Node3D"]\n[node name="Stair" parent="." instance=ExtResource("stair")]\n'
# Existing real Rowan floor modules both bottom and top, no foreign step controller or artificial huge flat floor.
for name,pos in [('ExistingLowerFloor',(0,0,.5)),('ExistingUpperFloor',(1.25,3,.5))]:fix+=f'\n[node name="{name}" parent="." instance=ExtResource("floor")]\nposition = {v(pos)}\n'
for name,pos,target,fov in [('LowerEye',(.66,1.55,1.12),(.65,1.48,-1.44),62),('LandingEye',(1.21,3.05,-3.07),(1.82,2.57,-1.10),60),('UpperEye',(1.85,4.55,.81),(1.85,2.18,-2.10),62),('TreadEye',(.84,1.57,-.37),(.65,.54,-.64),56),('WholeEye',(4.6,4.25,3.65),(1.25,1.52,-1.5),58)]:
 d=[q-p for p,q in zip(pos,target)];rot=(math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0)
 fix+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
fix+='\n[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.32,0.80,0)\nshadow_enabled = true\n'
fn='PF_MarwickR2OriginalFloorFixture_001.tscn';(F/fn).write_text(fix)
out=H/'assets/map001/architecture/A-STAIR_LANDING-001/MarwickR2';out.mkdir(exist_ok=True,parents=True)
for f in N.iterdir():
 if f.suffix in ['.obj','.tscn','.import']:shutil.copy2(f,out/f.name)
shutil.copy2(F/fn,H/fn);shutil.copy2(N/'source-dimensions.json',H/'marwick-r2-expected.json')
# Exact original player production script/scene, not copied to game asset directory or modified.
p=H/'player';p.mkdir(exist_ok=True)
pin={'relay_player.gd':'1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a','relay_player.tscn':'6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6'}
for f,sha in pin.items():
 b=(O/f).read_bytes();assert hashlib.sha256(b).hexdigest()==sha
 if (p/f).exists():assert (p/f).read_bytes()==b
 else:(p/f).write_bytes(b)
ex['collision_proxy_points']=cols;ex['original_controller_sha256']=pin;ex['controller_commit_pin']='ba1ef919cdb9453d2c6c7ff942a76122bfa84a2d'
(N/'native-real-interface.json').write_text(json.dumps(ex,indent=2)+'\n')
print(pf,len(cols))
