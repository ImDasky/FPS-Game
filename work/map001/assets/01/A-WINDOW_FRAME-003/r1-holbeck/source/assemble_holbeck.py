"""Native Godot static casement. Actual independent replaceable glass scene nodes and real receiver fixture."""
from pathlib import Path
import json,sys,shutil,math
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';H=Path(sys.argv[1]);F.mkdir(exist_ok=True)
ex=json.loads((N/'source-dimensions.json').read_text());roles=ex['roles'];base='res://assets/map001/architecture/A-WINDOW_FRAME-003/Holbeck/'
mats={'powder':'res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres','seal':'res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Buffer.tres','glass':'res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres'}
def v(a):return 'Vector3('+','.join(str(round(x,9))for x in a)+')'
s='[gd_scene format=3]\n'
for k,m in mats.items():s+=f'[ext_resource type="Material" path="{m}" id="{k}"]\n'
for k,r in roles.items():
 if k!='Receiver':s+=f'[ext_resource type="Mesh" path="{base+r["file"]}" id="{k}"]\n'
# Static collision is nominal sealed frame and individually sealed glass panes, no opening mechanic. Real micro profiles visual only.
cols={'LeftRail':((.0225,.675,-.097),(.045,1.350,.112)),'RightRail':((1.1775,.675,-.097),(.045,1.350,.112)),
 'LowerRail':((.600,.0225,-.097),(1.110,.045,.112)),'UpperRail':((.600,1.3275,-.097),(1.110,.045,.112)),
 'Mullion':((.600,.675,-.097),(.082,1.260,.114)),
 'LeftClosedLeaf':((.302,.675,-.097),(.514,1.236,.012)), 'RightClosedLeaf':((.898,.675,-.097),(.514,1.236,.012))}
for k,(pos,size) in cols.items():s+=f'[sub_resource type="BoxShape3D" id="COL{k}"]\nsize = {v(size)}\n'
s+='\n[node name="HolbeckPairedCasementDisplay" type="Node3D"]\n[node name="Visual" type="Node3D" parent="."]\n'
for k,r in roles.items():
 if k=='Receiver':continue
 mat='seal' if k in ['OuterSeal','GlassSeal'] else 'glass' if k in ['Glass1','Glass2'] else 'powder'
 s+=f'\n[node name="{k}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{mat}")\n'
 # Low triangle base retained unchanged; small decorative closures omitted only at distant use.
 if k in ['DrainLips','InnerPull']:s+='visibility_range_end = 14.0\n'
s+='\n[node name="SealedDisplayCollision" type="StaticBody3D" parent="."]\n'
for k,(pos,size) in cols.items():s+=f'\n[node name="{k}" type="CollisionShape3D" parent="SealedDisplayCollision"]\nshape = SubResource("COL{k}")\nposition = {v(pos)}\n'
pf='PF_URB_HolbeckTwinCasementFrame_003.tscn';(N/pf).write_text(s)
fix='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+pf+'" id="frame"]\n[ext_resource type="Mesh" path="'+base+roles['Receiver']['file']+'" id="masonry"]\n[ext_resource type="Material" path="res://MAT_URB_Plaster_Painted_001.tres" id="plaster"]\n[node name="HolbeckActualOpeningFixture" type="Node3D"]\n[node name="Frame" parent="." instance=ExtResource("frame")]\n[node name="DiagnosticMasonry" type="MeshInstance3D" parent="."]\nmesh = ExtResource("masonry")\nmaterial_override = ExtResource("plaster")\n'
# Use frame-local ground at y=-.86; player eyes 1.55–1.65 above this plane; exact production frame socket origin preserved.
for name,pos,target,fov in [('WindowEye',(.99,.73,1.65),(.60,.69,-.06),44),('RebateEye',(.14,.72,.24),(.057,.79,-.086),48),('InnerEye',(.95,.70,-1.04),(.56,.77,-.1),56),('MullionEye',(.78,.71,.31),(.60,.72,-.065),44),('WholeEye',(.72,.72,2.4),(.60,.61,-.063),44)]:
 dx,dy,dz=[q-p for p,q in zip(pos,target)];rot=(math.atan2(dy,math.hypot(dx,dz)),math.atan2(-dx,-dz),0)
 fix+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
fix+='\n[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.32,0.80,0)\nshadow_enabled = true\n'
fn='PF_HolbeckNativeOpeningFixture_003.tscn';(F/fn).write_text(fix)
out=H/'assets/map001/architecture/A-WINDOW_FRAME-003/Holbeck';out.mkdir(exist_ok=True,parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,out/p.name)
shutil.copy2(F/fn,H/fn);shutil.copy2(N/'source-dimensions.json',H/'holbeck-expected.json')
(D/'RECEIVE.md').write_text('''# A-WINDOW_FRAME-003 Holbeck 1.2m paired static casement
Original 1.20 × 1.35m contemporary paired inset display, 0.25m wall socket. +Y up, +Z outside,
lower-left mounting origin. Real closed radial-depth step/swept casing, folded twin leaf sections,
a wholly separate rabbeted middle mullion, compression seal, two individually replaceable actual
6mm glazed MeshInstance nodes. No accessible opening, dynamic leaf hardware or gameplay modification.
Native original K-PLASTER-001, existing frame powder/graphite A-DOOR_FRAME-002 and original A-WALL-006 glass
material are reused and not recolored. Low base geometry retained for LOD; decorative pull and lip only
culled beyond 14m. Playable project rendering/pixel performance is not claimed. Test block is only a fixture,
not a new wall inventory asset. Rebuild source/form_paired_casements.py native; install using
source/assemble_holbeck.py <disposable existing Godot 4.8 receiver>.
The existing verified Wicklow actual dependency archive libfile_cc0599ab48c08191a66e8b5239a43783
contains the shared material families. Pure static environmental game art.
''')
print(pf)
