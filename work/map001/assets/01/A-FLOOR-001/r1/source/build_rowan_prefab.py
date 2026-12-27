"""Build Godot 4.x floor assembly from its own native parameterized geometry (one draw per wood tier,
shared across instances); scanned RGBA maps remain shared rather than copied into every room. Both render
meshes contain individual positive-depth timbers, with a continuous shared contact surface and substrate."""
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);m=p/'material';n=p/'native';f=p/'fixtures';m.mkdir(exist_ok=True);S='res://assets/map001/architecture/A-FLOOR-001/';M='res://assets/map001/shared/materials/RowanParquet/';name='PF_URB_Rowan_Parquet_Floor_2m_001.tscn';cuts=n/'rowan_authored_fingers.json';j=json.loads(cuts.read_text());assert len(j['staves'])<=400 and len(j['staves'])>=300
def wr(d,fn,dat):(d/fn).write_text(dat.strip()+'\n')
wr(m,'MAT_URB_RowanOriginalVarnishedParquet.tres',f'''[gd_resource type="StandardMaterial3D" format=3]
[ext_resource type="Texture2D" path="{M}rectangular_parquet_diff_2k.jpg" id="col"]
[ext_resource type="Texture2D" path="{M}rectangular_parquet_arm_2k.jpg" id="arm"]
[ext_resource type="Texture2D" path="{M}rectangular_parquet_nor_gl_2k.png" id="nor"]
[resource]
resource_name = "Rowan | registered varnished finger parquet | CC0 PH"
albedo_texture = ExtResource("col")
metallic = 0.0
roughness = 1.0
roughness_texture = ExtResource("arm")
roughness_texture_channel = 1
normal_enabled = true
normal_scale = 0.62
normal_texture = ExtResource("nor")
ao_enabled = true
ao_texture = ExtResource("arm")
ao_texture_channel = 0
texture_filter = 5
texture_repeat = true''')
wr(m,'MAT_URB_RowanBondLine.tres','''[gd_resource type="StandardMaterial3D" format=3]
[resource]
resource_name = "Recessed dark timber-floor adhesive | tiny exposed joints only"
albedo_color = Color(0.16, 0.115, 0.076, 1)
metallic = 0.0
roughness = 0.91''')
for tier in ['Near','Far']:
 wr(n,f'SM_URB_RowanRegisteredFingers_{tier}_001.tres',f'''[gd_resource type="PrimitiveMesh" format=3]
[ext_resource type="Script" path="{S}rowan_floor_mesh.gd" id="script"]
[ext_resource type="JSON" path="{S}rowan_authored_fingers.json" id="cut"]
[resource]
resource_name = "Rowan actual 391 parquet staves / {tier}"
script = ExtResource("script")
authored_cuts = ExtResource("cut")
far_tier = {str(tier=='Far').lower()}
lightmap_size_hint = Vector2i(1024,1024)''')
wr(n,name,f'''[gd_scene format=3]
[ext_resource type="Mesh" path="{S}SM_URB_RowanRegisteredFingers_Near_001.tres" id="near"]
[ext_resource type="Mesh" path="{S}SM_URB_RowanRegisteredFingers_Far_001.tres" id="far"]
[ext_resource type="Material" path="{M}MAT_URB_RowanOriginalVarnishedParquet.tres" id="wood"]
[ext_resource type="Material" path="{M}MAT_URB_RowanBondLine.tres" id="bond"]
[ext_resource type="Material" path="res://MAT_URB_Concrete_Cast_001.tres" id="slabmat"]
[sub_resource type="BoxMesh" id="bed"]
size = Vector3(2,0.003,2)
[sub_resource type="BoxMesh" id="slab"]
size = Vector3(2,0.133,2)
[sub_resource type="BoxShape3D" id="proxy"]
size = Vector3(2,0.15,2)
[node name="RowanResidentialParquet001" type="Node3D"]
metadata/asset_id = "A-FLOOR-001"
metadata/clarification = "2m grid. Finish at Y=0; +Y up; near/far shared wood meshes. Static interior floor, not destruction or gameplay code."
[node name="NearParquet" type="MeshInstance3D" parent="."]
mesh = ExtResource("near")
material_override = ExtResource("wood")
visibility_range_end = 4.5
[node name="FarParquet" type="MeshInstance3D" parent="."]
mesh = ExtResource("far")
material_override = ExtResource("wood")
visibility_range_begin = 4.5
[node name="ReceivingBond" type="MeshInstance3D" parent="."]
position = Vector3(1,-0.0155,1)
mesh = SubResource("bed")
material_override = ExtResource("bond")
[node name="ExistingConcreteSubfloor" type="MeshInstance3D" parent="."]
position = Vector3(1,-0.0835,1)
mesh = SubResource("slab")
material_override = ExtResource("slabmat")
[node name="FloorContact" type="StaticBody3D" parent="."]
collision_layer = 1
collision_mask = 0
[node name="NominalWalkingSurface" type="CollisionShape3D" parent="FloorContact"]
position = Vector3(1,-0.075,1)
shape = SubResource("proxy")''')
body=['[gd_scene format=3]',f'[ext_resource type="PackedScene" path="{S}{name}" id="bay"]','[node name="FourGenuineRowanFloorBays" type="Node3D"]']
for row in range(2):
 for col in range(2):
  # Deliberate orientations about correct 2m mating corner; every bay bounds remain on the same 2m grid.
  k=2*row+col;shift=[(0,0,0),(0,0,2),(2,0,2),(2,0,0)][k];x=2*col+shift[0];z=2*row+shift[2];ang=k*1.5707963267948966
  body += [f'[node name="Bay{k+1}" parent="." instance=ExtResource("bay")]',f'position = Vector3({x},0,{z})',f'rotation = Vector3(0,{ang},0)']
wr(f,'PF_URB_Rowan_Four_Seated_Bays_001.tscn','\n'.join(body));print('Native original resource + four rotated bays.')
