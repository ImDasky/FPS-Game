"""Native actual static fixed architectural clerestory. Three independently replaceable pane nodes."""
from pathlib import Path
import math,json,sys,shutil
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';F.mkdir(exist_ok=True);H=Path(sys.argv[1])
ex=json.loads((N/'source-dimensions.json').read_text());roles=ex['roles'];base='res://assets/map001/architecture/A-WINDOW_FRAME-004/Ashford/'
def v(a):return 'Vector3('+','.join(str(round(i,9))for i in a)+')'
mats={'powder':'res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres','seal':'res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Buffer.tres','glass':'res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres'}
s='[gd_scene format=3]\n'
for k,p in mats.items():s+=f'[ext_resource type="Material" path="{p}" id="{k}"]\n'
for k,r in roles.items():
 if k!='Receiver':s+=f'[ext_resource type="Mesh" path="{base+r["file"]}" id="{k}"]\n'
cols={'Left':((.0215,.25,-.11),(.043,.5,.134)),'Right':((1.9785,.25,-.11),(.043,.5,.134)),'Top':((1.,.4785,-.11),(1.914,.043,.134)),'Bottom':((1.,.0215,-.11),(1.914,.043,.134))}
for i,x in enumerate(ex['mullion_centers_m']):cols['Mullion'+str(i)]=((x,.25,-.11),(.060,.414,.125))
for i,(l,r)in enumerate(ex['pane_bounds_m']):cols['FixedPane'+str(i)]=(((l+r)/2,.25,-.106),(r-l,.414,.012))
for k,(p,size)in cols.items():s+=f'[sub_resource type="BoxShape3D" id="COL{k}"]\nsize = {v(size)}\n'
s+='\n[node name="AshfordHighFixedTransom" type="Node3D"]\n[node name="Visual" type="Node3D" parent="."]\n'
for k,r in roles.items():
 if k=='Receiver':continue
 mat='seal' if k in ['OuterSeal','GlassSeals'] else 'glass' if k.startswith('Glass') else 'powder'
 s+=f'\n[node name="{k}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{mat}")\n'
 if k=='LowerCovers':s+='visibility_range_end = 14.0\n'
s+='\n[node name="FixedGlazingCollision" type="StaticBody3D" parent="."]\n'
for k,(p,size)in cols.items():s+=f'\n[node name="{k}" type="CollisionShape3D" parent="FixedGlazingCollision"]\nshape = SubResource("COL{k}")\nposition = {v(p)}\n'
pf='PF_URB_AshfordFixedHighTransom_004.tscn';(N/pf).write_text(s)
g='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+pf+'" id="transom"]\n[ext_resource type="Mesh" path="'+base+roles['Receiver']['file']+'" id="receiver"]\n[ext_resource type="Material" path="res://MAT_URB_Plaster_Painted_001.tres" id="plaster"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn" id="back"]\n[node name="AshfordNativeHighReceiver" type="Node3D"]\n[node name="Transom" parent="." instance=ExtResource("transom")]\n[node name="DiagnosticUpperWall" type="MeshInstance3D" parent="."]\nmesh = ExtResource("receiver")\nmaterial_override = ExtResource("plaster")\n'
for nm,pos in [('ActualBackWallA',(-.5,-2.2,-1.4)),('ActualBackWallB',(1.5,-2.2,-1.4))]:
 g+=f'\n[node name="{nm}" parent="." instance=ExtResource("back")]\nposition = {v(pos)}\n'
# Actual first-person camera height is 1.55m ABOVE fixture ground y=-2.20m.
for name,pos,target,fov in [('HighPlayerEye',(1.05,-.65,2.40),(1.,.25,-.075),48),('NeutralEye',(1.18,.21,2.05),(1.,.25,-.075),49),('MullionEye',(.72,.24,.30),(.587,.23,-.10),43),('InnerEye',(1.05,.21,-1.05),(.99,.25,-.10),63),('WholeEye',(1.18,-.65,3.3),(1.,-.40,-.075),55)]:
 d=[q-p for p,q in zip(pos,target)];rot=(math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0)
 g+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
g+='\n[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.32,0.80,0)\nshadow_enabled = true\n';fn='PF_AshfordNativeHighReceiver_004.tscn';(F/fn).write_text(g)
out=H/'assets/map001/architecture/A-WINDOW_FRAME-004/Ashford';out.mkdir(exist_ok=True,parents=True)
for f in N.iterdir():
 if f.suffix in ['.obj','.tscn','.import']:shutil.copy2(f,out/f.name)
shutil.copy2(F/fn,H/fn);shutil.copy2(N/'source-dimensions.json',H/'ashford-expected.json')
(D/'RECEIVE.md').write_text('''# Ashford A-WINDOW_FRAME-004
Original distinct high fixed three-pane transom, actual 2m wide ×0.5m tall, +Y metre +Z outdoors.
Lower-left frame origin; the separate actual source inspection receiver places transom bottom 2.2m above its ground.
Continuous molded outer stepped fixing profile, twin true T-rebated mullions and three independent actual 6mm
static glazed panes with physically distinct glass compression rings and closed pressure-stop profiles.
No operation mechanic or gameplay route change, no duplicate of hopper or twin casement.
Original verified A-DOOR_FRAME-002 powder/seal, A-WALL-006 static glazing and original K-PLASTER-001 material unchanged.
Native fixture optional old A-INT-003 walls behind glass, not new inventory or complete room.
Rebuild source/form_ashford_high_transom.py native; stage source/assemble_ashford.py <existing disposable Godot receiver>.
Dependency original material/room archive libfile_cc0599ab48c08191a66e8b5239a43783. Shared profile kernel reused from Holbeck.
No native GPU, multiplayer or independently certified AAA result before actual required review.
''')
print(pf)
