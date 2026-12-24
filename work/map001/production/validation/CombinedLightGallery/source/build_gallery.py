"""Original neutral shared native inspection scene. All actual lights instance their
pinned PackedScenes without geometry or parameter modifications; cells separated for
cross-source negative ranges, not a fake production room or game map."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
head='''[gd_scene load_steps=15 format=3]

[ext_resource type="PackedScene" path="library/O-ILIGHT-001/O-ILIGHT-001.tscn" id="P1"]
[ext_resource type="PackedScene" path="library/O-ILIGHT-002/O-ILIGHT-002.tscn" id="P2"]
[ext_resource type="PackedScene" path="library/O-ILIGHT-003/O-ILIGHT-003.tscn" id="P3"]
[ext_resource type="PackedScene" path="library/O-ELIGHT-003/O-ELIGHT-003.tscn" id="P4"]
[sub_resource type="Environment" id="env"]
background_mode = 1
background_color = Color(0.10,0.116,0.135,1)
ambient_light_source = 2
ambient_light_color = Color(0.76,0.80,0.86,1)
ambient_light_energy = 0.26
tonemap_mode = 2
[sub_resource type="StandardMaterial3D" id="plane_mat"]
albedo_color = Color(0.52, 0.51, 0.48, 1)
roughness = 0.84
[sub_resource type="StandardMaterial3D" id="marker_mat"]
albedo_color = Color(0.28,0.33,0.34,1)
roughness = 0.91
[sub_resource type="BoxMesh" id="floor"]
size = Vector3(4.8, 0.10, 4.8)
material = SubResource("plane_mat")
[sub_resource type="BoxMesh" id="ceiling"]
size = Vector3(4.8, 0.10, 4.8)
material = SubResource("plane_mat")
[sub_resource type="BoxMesh" id="interior_wall"]
size = Vector3(4.8, 2.70, 0.10)
material = SubResource("plane_mat")
[sub_resource type="BoxMesh" id="exterior_wall"]
size = Vector3(4.8, 3.80, 0.10)
material = SubResource("plane_mat")
[sub_resource type="BoxMesh" id="worktop"]
size=Vector3(1.85,0.065,0.92)
material=SubResource("plane_mat")
[sub_resource type="BoxMesh" id="marker"]
size=Vector3(.34,.008,.34)
material=SubResource("marker_mat")
[sub_resource type="BoxMesh" id="shield"]
size=Vector3(1.0,.06,.9)
material=SubResource("marker_mat")

[node name="LightingGallery" type="Node3D"]
[node name="FixedSharedAmbient" type="WorldEnvironment" parent="."]
environment = SubResource("env")
'''
def v(x):return 'Vector3('+', '.join(str(a) for a in x)+')'
def node(name,typ,parent,properties):
    extra=f' type="{typ}"' if typ else ''
    return '\n[node name="'+name+'"'+extra+' parent="'+parent+'"]\n'+''.join(k+' = '+val+'\n' for k,val in properties.items())
def mesh(cell,name,pos,mesh_id):
    return node(name,'MeshInstance3D',cell,{'position':v(pos),'mesh':f'SubResource("{mesh_id}")'})
cells=[
 {'name':'PendantCell','aid':'O-ILIGHT-001','pos':(0,0,0),'mount':(0,2.70,0),'target':(0,.86,.39),'wall_z':-.61,'ceil':True,'camera':(1.46,1.55,2.8),'rot':(-.015,.49,0),'fov':60,'top':True},
 {'name':'StairCell','aid':'O-ILIGHT-002','pos':(12,0,0),'mount':(0,2.25,0),'target':(0,.10,1.7),'wall_z':-.05,'ceil':False,'camera':(1.18,1.55,3.75),'rot':(-.145,.355,0),'fov':66},
 {'name':'TileCell','aid':'O-ILIGHT-003','pos':(0,0,12),'mount':(0,2.70,0),'target':(0,.0,0),'wall_z':-1.45,'ceil':True,'camera':(1.2,1.55,3.65),'rot':(-.04,.36,0),'fov':66},
 {'name':'StorefrontCell','aid':'O-ELIGHT-003','pos':(12,0,12),'mount':(0,3.0,0),'target':(0,.05,.97),'wall_z':-.05,'ceil':False,'camera':(1.32,1.55,4.35),'rot':(-.01,.32,0),'fov':66,'ext':True},
]
s=head
for i,c in enumerate(cells,1):
    n=c['name'];s+=node(n,'Node3D','.',{'position':v(c['pos']),'metadata/asset_id':'"'+c['aid']+'"'})
    s+=mesh(n,'Floor',(0,.05 if n=='StairCell' else (0 if c.get('ext') else -.05),1.0),'floor')
    s+=mesh(n,'ReceivingWall',(0,1.9 if c.get('ext') else 1.35,c['wall_z']),'exterior_wall' if c.get('ext') else 'interior_wall')
    if c['ceil']:s+=mesh(n,'CeilingSeat',(0,2.75,.8),'ceiling')
    if c.get('top'):s+=mesh(n,'Counter',(0,.8275,.29),'worktop')
    s+=f'\n[node name="Fixture" parent="{n}" instance=ExtResource("P{i}")]\nposition = {v(c["mount"])}\n'
    s+=node('ReceivingPoint','Marker3D',n,{'position':v(c['target'])})
    s+=node('Eye155','Camera3D',n,{'position':v(c['camera']),'rotation':v(c['rot']),'fov':str(c['fov']),'current':'true' if i==1 else 'false'})
s+=node('MapOverview','Camera3D','.',{'position':v((6,20,24)),'rotation':v((-.78,0,0)),'fov':'66.0'})
# Leading decimal literals are not valid in Godot TSCN float syntax.
import re
s=re.sub(r'(?<![0-9A-Za-z])\.(\d+)',r'0.\1',s)
(root/'host'/'lighting_gallery.tscn').write_text(s)
(root/'evidence'/'gallery-poses.json').write_text(__import__('json').dumps(cells,indent=2)+'\n')
