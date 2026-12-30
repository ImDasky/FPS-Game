"""Set up one isolated Godot host from verified existing stock and source. Uses actual untouched Kirkstead receiver native kit files; no asset stock shipped in new candidate."""
from pathlib import Path
import json,sys,hashlib,math
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';stock,asphalt,kirk,host=map(Path,sys.argv[1:]);assert not host.exists();host.mkdir(parents=True);lk=json.loads((D/'source/stock-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(dst,b):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert dst.read_bytes()==b,dst
 else:dst.write_bytes(b)
def pin(src,dst,h):
 assert sha(src)==h,src;put(dst,src.read_bytes())
 if src.suffix!='.import' and Path(str(src)+'.import').exists():put(Path(str(dst)+'.import'),Path(str(src)+'.import').read_bytes())
for group in ['materials','receivers']:
 for p,e in lk['existing_stock_lock'][group].items():pin(stock/p,host/p,e['sha256'])
for p,e in lk['asphalt_adapted_reference'].items():
 if 'HeightSource16'not in p:pin(asphalt/p,host/p,e['sha256'])
kbase='assets/map001/architecture/A-ROOF-003/Kirkstead/'
for p,e in lk['kirkstead_original_receiver'].items():pin(kirk/p,host/kbase/p,e['sha256'])
g='[gd_scene format=3]\n';mats={'concrete':'MAT_URB_Concrete_Cast_001.tres','roof':kbase+'MAT_URB_KirksteadAdaptedMineral_003.tres','powder':'assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres','glass':'assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres','gasket':'assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Buffer.tres'}
for k,v in mats.items():g+=f'[ext_resource type="Material" path="res://{v}" id="{k}"]\n'
j=json.loads((N/'geometry.json').read_text())
for k,v in j['roles'].items():g+=f'[ext_resource type="Mesh" path="{v["file"]}" id="{k}"]\n'
for sec in j['collision_sections']:
 points=','.join(str(round(float(c),9))for p in sec['points']for c in p);g+=f'[sub_resource type="ConvexPolygonShape3D" id="{sec["id"]}"]\nmargin = 0.0\npoints = PackedVector3Array({points})\n'
g+='[node name="BexleyFixedRooflight004" type="Node3D"]\nmetadata/asset_id = "A-ROOF-004"\nmetadata/nominal_grid_m = Vector2(4,4)\nmetadata/static_only = "Fixed sculpted glazed architectural scenery, no functional mechanism or gameplay changes"\n'
for tier in ['Near','Far','Common']:
 g+=f'[node name="{tier}" type="Node3D" parent="."]\n'
 for name in ['Curb','Cap','Frame']if tier!='Common'else ['Deck','Top','Glass','Gaskets']:
  role=name+tier if tier!='Common'else name
  mat='concrete'if name in ['Curb','Deck']else 'roof'if name=='Top'else 'glass'if name=='Glass'else 'gasket'if name=='Gaskets'else 'powder'
  g+=f'[node name="{name}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{role}")\nmaterial_override = ExtResource("{mat}")\n'
  if tier!='Common':g+=('visibility_range_end'if tier=='Near'else 'visibility_range_begin')+' = 14.0\n'
g+='[node name="StaticBexley" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
for sec in j['collision_sections']:g+=f'[node name="{sec["id"]}" type="CollisionShape3D" parent="StaticBexley"]\nshape = SubResource("{sec["id"]}")\n'
pref='PF_URB_BexleyFixedRooflight_004.tscn';put(N/pref,g.encode())
base='assets/map001/architecture/A-ROOF-004/Bexley/'
f='[gd_scene format=3]\n[ext_resource type="PackedScene" path="res://'+base+pref+'" id="new"]\n[ext_resource type="PackedScene" path="res://'+kbase+'PF_URB_KirksteadLayeredRoof_003.tscn" id="kirk"]\n[node name="BexleyActualRooflightJoin" type="Node3D"]\n[node name="Bexley" parent="." instance=ExtResource("new")]\n[node name="EastKirkstead" parent="." instance=ExtResource("kirk")]\nposition = Vector3(4,0,0)\n[node name="NorthKirkstead" parent="." instance=ExtResource("kirk")]\nposition = Vector3(0,0,4)\n'
vv=lambda a:'Vector3('+','.join(str(round(v,9))for v in a)+')'
cams=[('Eye',(3.45,1.55,.3),(1.98,.24,2.15),58),('SeatEye',(2.98,.53,1.04),(2.65,.31,1.48),51),('UnderEye',(2.2,-1.25,.8),(2.,.22,1.98),61),('JoinEye',(3.6,.89,3.6),(4.05,.02,3.3),60),('Assembly',(5.8,3.6,4.95),(2.05,.08,2.15),55),('CurbEye',(1.00,.24,1.20),(1.19,.24,1.65),48)]
for name,at,tgt,fov in cams:
 q=[b-a for a,b in zip(at,tgt)];rot=(math.atan2(q[1],math.hypot(q[0],q[2])),math.atan2(-q[0],-q[2]),0);f+=f'[node name="{name}" type="Camera3D" parent="."]\nposition = {vv(at)}\nrotation = {vv(rot)}\nfov = {fov}\nnear = 0.025\nfar = 40.0\n'
fx='PF_BexleyActualKirksteadReceiver_004.tscn';put(F/fx,f.encode())
for p in N.iterdir():
 if p.suffix in ['.tscn','.obj','.import']:put(host/base/p.name,p.read_bytes())
put(host/fx,(F/fx).read_bytes());put(host/'bexley-geometry.json',(N/'geometry.json').read_bytes());put(host/'project.godot',('config_version=5\n[application]\nconfig/name="Bexley isolated rooflight receiver"\nrun/main_scene="res://'+fx+'"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[display]\nwindow/size/viewport_width=640\nwindow/size/viewport_height=404\n[threading]\nworker_pool/max_threads=3\n').encode())
print('exact donor host',host.resolve())
