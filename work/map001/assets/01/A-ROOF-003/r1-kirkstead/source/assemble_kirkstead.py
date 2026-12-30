"""Prepare Kirkstead as isolated, native Godot closed architecture. Stage only matching pinned originals; no original asset/engine changes."""
from pathlib import Path
import hashlib,json,sys,math,shutil
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';stock,asphalt,host=map(Path,sys.argv[1:4]);assert not host.exists();host.mkdir(parents=True)
lock=json.loads((D/'source/stock-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_text()==s,p
 else:p.write_text(s)
def pin(src,dst,digest):
 assert sha(src)==digest,src;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(src.read_bytes())
 for e in ['.import']:
  pp=Path(str(src)+e)
  if pp.is_file():Path(str(dst)+e).write_bytes(pp.read_bytes())
for k in ['materials','receivers']:
 for p,v in lock['existing_stock_lock'][k].items():pin(stock/p,host/p,v['sha256'])
for p,v in lock['asphalt_adapted_reference'].items():
 if 'HeightSource16' not in p:pin(asphalt/p,host/p,v['sha256'])
j=json.loads((N/'geometry.json').read_text())
# Distinct authored small-grain finish, existing actual source PBR map references remain exact.
m='[gd_resource type="StandardMaterial3D" load_steps=5 format=3]\n'
for i,n in enumerate(['BaseColor','NormalGL','Roughness','AO'],1):m+=f'[ext_resource type="Texture2D" path="res://textures/TEX_URB_Asphalt_Dry_001_{n}.png" id="{i}"]\n'
m+='[resource]\nresource_name = "Fictional Kirkstead fine-mineral roof coating; reused road scan body"\nalbedo_color = Color(0.76, 0.79, 0.82, 1)\nalbedo_texture = ExtResource("1")\nroughness = 0.94\nroughness_texture = ExtResource("3")\nroughness_texture_channel = 0\nmetallic = 0.0\nnormal_enabled = true\nnormal_scale = 0.48\nnormal_texture = ExtResource("2")\nao_enabled = true\nao_texture = ExtResource("4")\nao_texture_channel = 0\ntexture_repeat = true\n'
mat='MAT_URB_KirksteadAdaptedMineral_003.tres';save(N/mat,m)
r='[gd_resource type="StandardMaterial3D" format=3]\n[resource]\nresource_name = "Kirkstead nonmetal concealed elastomer backing/seats"\nalbedo_color = Color(0.034, 0.036, 0.035, 1)\nroughness = 0.77\nmetallic = 0.0\n';rub='MAT_URB_KirksteadShadowSeat_003.tres';save(N/rub,r)
g='[gd_scene format=3]\n[ext_resource type="Material" path="res://MAT_URB_Concrete_Cast_001.tres" id="concrete"]\n[ext_resource type="Material" path="'+mat+'" id="roof"]\n[ext_resource type="Material" path="'+rub+'" id="rubber"]\n'
for k,v in j['roles'].items():g+=f'[ext_resource type="Mesh" path="{v["name"]}" id="{k}"]\n'
g+='[sub_resource type="BoxShape3D" id="MainDeck"]\nsize = Vector3(4,0.16,4)\n[sub_resource type="BoxShape3D" id="Walkway"]\nsize = Vector3(1.732,0.05,4)\n[node name="KirksteadMineralDeck003" type="Node3D"]\nmetadata/asset_id = "A-ROOF-003"\nmetadata/nominal_xz_m = Vector2(4,4)\nmetadata/room_top_datum_m = 0.0\nmetadata/no_traversal_claim = "Decorative roof. Competition layout, safe route, roof use and actual play not tested."\n'
for tier in ['Near','Far','Common']:
 g+=f'[node name="{tier}" type="Node3D" parent="."]\n'
 for role in ['Roll','Pavers'] if tier!='Common' else ['Base','MembraneBacking','Seats']:
  key=role+tier if tier!='Common' else role;matid='roof' if role=='Roll' else ('concrete' if role in ['Pavers','Base'] else 'rubber')
  g+=f'[node name="{role}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{key}")\nmaterial_override = ExtResource("{matid}")\n'
  if tier!='Common':g+=('visibility_range_end' if tier=='Near' else 'visibility_range_begin')+' = 14.0\n'
g+='[node name="StructuralStatic" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="MainDeckDatum" type="CollisionShape3D" parent="StructuralStatic"]\nshape = SubResource("MainDeck")\nposition = Vector3(2,-0.08,2)\n[node name="SmoothPaverRun" type="CollisionShape3D" parent="StructuralStatic"]\nshape = SubResource("Walkway")\nposition = Vector3(1.996,0.025,2)\n'
pref='PF_URB_KirksteadLayeredRoof_003.tscn';save(N/pref,g);base='assets/map001/architecture/A-ROOF-003/Kirkstead/'
f='[gd_scene format=3]\n[ext_resource type="PackedScene" path="res://'+base+pref+'" id="new"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-CEILING-002/PF_URB_MerrinRoundServiceCeiling_002.tscn" id="old"]\n[node name="KirksteadActualFit" type="Node3D"]\n[node name="Kirkstead" parent="." instance=ExtResource("new")]\n[node name="EastKirkstead" parent="." instance=ExtResource("new")]\nposition = Vector3(4,0,0)\n[node name="NorthKirkstead" parent="." instance=ExtResource("new")]\nposition = Vector3(0,0,4)\n[node name="WestMerrinDatumOnly" parent="." instance=ExtResource("old")]\nposition = Vector3(-4,-0.16,0)\n'
def vv(v):return 'Vector3('+','.join(str(round(a,9))for a in v)+')'
for cname,pos,tgt,fov in [('Eye',(3.48,1.55,.35),(1.96,.022,2.50),59),('Lap',(3.58,.21,1.32),(2.965,.008,1.58),48),('PaverEdge',(.95,.18,1.13),(1.25,.023,1.56),45),('JoinEye',(3.30,.63,3.73),(2.03,.028,4.11),53),('Assembly',(5.,4.1,5.2),(1.35,0,2.10),58),('TrueLip',(.68,.105,1.60),(.964,.0033,1.86),44)]:
 q=[t-p for t,p in zip(tgt,pos)];rot=(math.atan2(q[1],math.hypot(q[0],q[2])),math.atan2(-q[0],-q[2]),0);f+=f'[node name="{cname}" type="Camera3D" parent="."]\nposition = {vv(pos)}\nrotation = {vv(rot)}\nfov = {fov}\nnear = 0.025\nfar = 48.0\n'
fx='PF_KirksteadActualGridReceiver_003.tscn';save(F/fx,f)
for p in N.iterdir():
 if p.suffix in ('.tscn','.tres','.obj','.import'):
  dest=host/base/p.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
(host/fx).write_bytes((F/fx).read_bytes());(host/'kirkstead-geometry.json').write_bytes((N/'geometry.json').read_bytes());(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Kirkstead isolated roof test"\nrun/main_scene="res://'+fx+'"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[display]\nwindow/size/viewport_width=640\nwindow/size/viewport_height=404\n[threading]\nworker_pool/max_threads=3\n')
print('staged',host.resolve())
