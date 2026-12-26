"""Build human-readable Godot resources only. Never modify original A10 source.

Original map prop: paired industrial stockroom shelving fixture, static and inert.
Local Godot +Y up, front at +Z. Existing Source GLB remains exact. All sizes m.
"""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'clean/shelving/Map001/Props/C-SHELVING-001'
OUT.mkdir(parents=True,exist_ok=True)
def emit(filename,lines): (OUT/filename).write_text('\n'.join(lines)+'\n')
def v(xyz):return 'Vector3('+', '.join(f'{x:.7f}' for x in xyz)+')'
def node(name,t,parent=None):return f'[node name="{name}" type="{t}"'+(f' parent="{parent}"' if parent is not None else '')+']'
def boxshape(s,z):return [f'[sub_resource type="BoxShape3D" id="{s}"]','size = '+v(z),'']
def collision(name,sub,pos,parent):return [node(name,'CollisionShape3D',parent),'position = '+v(pos),f'shape = SubResource("{sub}")','']
def inst(name,sub,pos,parent='.',rotate=None):return [f'[node name="{name}" parent="{parent}" instance=ExtResource("{sub}")]', 'position = '+v(pos)]+(['rotation = '+v(rotate)] if rotate else [])+['']
A=['[gd_scene load_steps=5 format=3]','','[ext_resource type="PackedScene" path="res://art/kit/industrial_storage_bay_a10/IndustrialStorageBayA10.tscn" id="donor"]','']
# posts and decks carry static coarse movement contact. Open rail pockets remain empty.
A+=boxshape('post',(0.053,1.886,0.043))+boxshape('shelf',(1.038,.018,.415))+boxshape('shoe',(.095,.01,.088))
A += [node('C_Shelving_001','Node3D'),'']+inst('OriginalVisual','donor',(0,0,0))+[node('Body','StaticBody3D','.'),'collision_layer = 1','collision_mask = 0','']
for sx in [-1,1]:
 for sz in [-1,1]:
  name=f'{("L" if sx<0 else "R")}{("B" if sz<0 else "F")}'
  A+=collision('Post'+name,'post',(sx*.557,.952,sz*.224),'Body')
  A+=collision('Shoe'+name,'shoe',(sx*.557,.005,sz*.225),'Body')
for label,yy in [('Low',.325),('Middle',.929),('Top',1.53)]:
 A+=collision('Deck'+label,'shelf',(0,yy-.006,0),'Body')
emit('PF_Shelving_A10_Stockroom.tscn',A)
# Room receiver consists of floor, raised smooth toe strip behind rack and an
# opposing solid return with reveal stripes, an original dry-store inspection bay;
# structural fixture elements/support role only. Narrow return used only as negative control.
# Interior x is along the aisle; z across, +z toward return wall.
R=['[gd_scene load_steps=15 format=3]','','[ext_resource type="PackedScene" path="res://Map001/Props/C-SHELVING-001/PF_Shelving_A10_Stockroom.tscn" id="rack"]','']
for name,col,rough in [('floor',(0.23,.25,.24),.82),('paint',(.47,.49,.43),.7),('plinth',(.23,.24,.23),.81)]:
 R += [f'[sub_resource type="StandardMaterial3D" id="M_{name}"]',f'albedo_color = Color({col[0]}, {col[1]}, {col[2]}, 1)',f'roughness = {rough}','']
room_parts=[('Floor',(5.8,.12,3.3),(0,-.06,.05),'floor'),('RearWall',(5.8,2.35,.12),(0,1.175,-.72),'paint'),('RearUpstand',(5.8,.145,.053),(0,.0725,-.635),'plinth'),('AisleReturn',(2.95,1.95,.12),(0,.975,1.069),'paint')]
for name,sz,pos,mat in room_parts:
 R+=boxshape('SC_'+name,sz)+[f'[sub_resource type="BoxMesh" id="VM_{name}"]','size = '+v(sz),f'material = SubResource("M_{mat}")','']
R += [node('StockroomReceiver','Node3D'),'']+inst('RackLeft','rack',(-.648,0,0))+inst('RackRight','rack',(.648,0,0))
for name,sz,pos,mat in room_parts:
 R += [node(name,'StaticBody3D','.'),'position = '+v(pos),'collision_layer = 1','collision_mask = 0','']+collision('Contact','SC_'+name,(0,0,0),name)+[node('Surface','MeshInstance3D',name),f'mesh = SubResource("VM_{name}")','']
R += [node('StandingEye','Marker3D','.'),'position = '+v((-2,1.55,.7))]
R[0]='[gd_scene load_steps=13 format=3]'
emit('PF_Stockroom_Aisle_2Bay.tscn',R)
