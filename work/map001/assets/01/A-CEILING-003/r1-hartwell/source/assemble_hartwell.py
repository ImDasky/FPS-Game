"""Stage actual Hartwell asset and exact original Merrin 4m paired receiver in disposable verified Godot host; original stock never modified or copied into deliverable."""
from pathlib import Path
import sys,json,math,hashlib
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';h=Path(sys.argv[1]);src=json.loads((N/'source-dimensions.json').read_text());deps=json.loads((D/'source/existing-dependency-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for k,e in list(deps['materials'].items())+list(deps['receivers'].items()):assert (h/k).stat().st_size==e['bytes'] and sha(h/k)==e['sha256'],k
base='res://assets/map001/architecture/A-CEILING-003/Hartwell/';roles=src['roles'];mats={'plaster':'res://MAT_URB_Plaster_Painted_001.tres','concrete':'res://MAT_URB_Concrete_Cast_001.tres','coat':'res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres'}
def v(a):return 'Vector3('+','.join(str(round(x,9))for x in a)+')'
def safe(p,b):
 p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists():assert p.read_bytes()==b,p
 else:p.write_bytes(b)
s='[gd_scene format=3]\n';
for k,p in mats.items():s+=f'[ext_resource type="Material" path="{p}" id="{k}"]\n'
for k,x in roles.items():s+=f'[ext_resource type="Mesh" path="{x["file"]}" id="{k}"]\n'
s+='[sub_resource type="BoxShape3D" id="ClosedCeilingNominal"]\nsize = Vector3(4,0.16,4)\n\n[node name="HartwellSuspendedServiceCeiling003" type="Node3D"]\nmetadata/asset_id = "A-CEILING-003"\nmetadata/envelope_m = Vector3(4,0.16,4)\nmetadata/usage = "Original static modular suspended service ceiling. True recessed 6x6 T grid and six 100-hole backed perforated metal cassettes; 30 solid gypsum tiles. Room -Y. Structural backing and conservative non-enterable installed collision remain closed; no operational ventilation/gameplay bundled."\n'
for tier in ('Common','Near','Far'):
 s+=f'\n[node name="{tier}" type="Node3D" parent="."]\n'
 ee=[]
 if tier=='Common':ee=[('StructuralEdge','StructuralEdge','concrete',(0,0,0)),('BackingSlab','BackingSlab','concrete',(0,0,0)),('TGrid','TGrid','coat',(0,0,0))]
 else:
  ee=[('Perimeter','Perimeter'+tier,'plaster',(0,0,0))]+[(k['name'],k['kind']+tier,'coat' if k['kind']=='Perforated' else 'plaster',k['origin_m']) for k in src['tile_placements']]
 for name,role,material,pos in ee:
  s+=f'\n[node name="{name}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{role}")\nmaterial_override = ExtResource("{material}")\nposition = {v(pos)}\n'
  if tier=='Near':s+='visibility_range_end = 14.0\n'
  if tier=='Far':s+='visibility_range_begin = 14.0\n'
s+='\n[node name="StaticCeiling" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n[node name="ClosedPlayerEnvelope" type="CollisionShape3D" parent="StaticCeiling"]\nshape = SubResource("ClosedCeilingNominal")\nposition = Vector3(2,0.08,2)\n';name='PF_URB_HartwellSuspendedServiceCeiling_003.tscn';safe(N/name,s.encode())
g='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+base+name+'" id="new"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-CEILING-002/PF_URB_MerrinRoundServiceCeiling_002.tscn" id="prior"]\n[node name="HartwellPairedMerrinActualReceiver" type="Node3D"]\n[node name="Hartwell" parent="." instance=ExtResource("new")]\n[node name="EastMerrin" parent="." instance=ExtResource("prior")]\nposition = Vector3(4,0,0)\n[node name="NorthMerrin" parent="." instance=ExtResource("prior")]\nposition = Vector3(0,0,4)\n'
for namec,pos,tgt,fov in [('RoomEye',(1.75,-1.45,.24),(1.95,0,2.65),64),('PerfEye',(1.0,-.34,1.28),(1.15,.01,1.08),54),('JoinEye',(3.61,-.49,1.70),(4.014,.008,2.12),62),('AssemblyEye',(2.,-4.1,2.2),(2.25,0,2.5),58)]:
 dd=[t-p for t,p in zip(tgt,pos)];rot=(math.atan2(dd[1],math.hypot(dd[0],dd[2])),math.atan2(-dd[0],-dd[2]),0);g+=f'\n[node name="{namec}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
fn='PF_HartwellPairedMerrinActualReceiver_003.tscn';safe(F/fn,g.encode());dest=h/'assets/map001/architecture/A-CEILING-003/Hartwell';dest.mkdir(parents=True,exist_ok=True)
for f in N.iterdir():
 if f.suffix in ('.obj','.tscn','.import'):safe(dest/f.name,f.read_bytes())
safe(h/fn,(F/fn).read_bytes());safe(h/'hartwell-expected.json',(N/'source-dimensions.json').read_bytes());print('STAGED',dest,fn)
