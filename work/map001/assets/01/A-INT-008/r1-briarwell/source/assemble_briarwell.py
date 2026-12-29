"""Godot native asset + separate optional terminal and real original receiver. No map edits.
Usage: python assemble_briarwell.py <disposable Godot host>.
"""
from pathlib import Path
import json,sys,math,shutil
D=Path(__file__).resolve().parents[1];N=D/'native';F=D/'fixtures';H=Path(sys.argv[1]);base='res://assets/map001/architecture/A-INT-008/Briarwell/'
r=json.loads((N/'source-dimensions.json').read_text())['roles'];v=lambda a:'Vector3('+','.join(str(round(i,9)) for i in a)+')'
wood='''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-003/textures/Wood092_Color.png" id="col"]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-003/textures/Wood092_NormalGL.png" id="nrm"]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-003/textures/Wood092_Roughness.png" id="rgh"]
[resource]
albedo_color = Color(0.88,0.81,0.72,1)
albedo_texture = ExtResource("col")
metallic = 0.0
roughness = 1.0
roughness_texture = ExtResource("rgh")
roughness_texture_channel = 0
normal_enabled = true
normal_texture = ExtResource("nrm")
normal_scale = 0.72
texture_repeat = true
'''
mat='MAT_URB_BriarwellWood092Varnish_008.tres';(N/mat).write_text(wood)
def ext(k,t,p):return f'[ext_resource type="{t}" path="{p}" id="{k}"]\n'
def mesh(k,par,material,range0=0,range1=0):
 s=f'\n[node name="{k}" type="MeshInstance3D" parent="{par}"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{material}")\n'
 if range0:s+=f'visibility_range_begin = {range0}.0\n'
 if range1:s+=f'visibility_range_end = {range1}.0\n'
 return s
def materials():return ext('wood','Material',base+mat)+ext('plaster','Material','res://MAT_URB_Plaster_Painted_001.tres')
s='[gd_scene format=3]\n'+materials()
for k in ['Core','PlasterNear','PlasterFar','WoodNear','WoodFar']:s+=ext(k,'Mesh',base+r[k]['file'])
# Core stays at same nominal axis as old A-INT-003, actual collision blocks complete solid 2m bay.
# Projecting molded cap a separate collider; lower 16mm base is within conservative wall sweep.
cols={'Core':((1,1.5,.075),(2,3,.150)),'LowerSkirting':((1,.045,.157),(2,.09,.018)),'DadoCap':((1,.999,.162),(2,.051,.028))}
for k,(p,d) in cols.items():s+=f'[sub_resource type="BoxShape3D" id="COL{k}"]\nsize = {v(d)}\n'
s+='\n[node name="BriarwellWainscotPartition008" type="Node3D"]\nmetadata/asset_id = "A-INT-008"\nmetadata/nominal_socket = "2m wide, +Y up, 150mm partition, +Z inside. Separate optional end wrap only for exposed terminal."\n[node name="Visual" type="Node3D" parent="."]\n'
s+=mesh('Core','Visual','plaster')
for l in ('Near','Far'):
 for k in ('Plaster','Wood'):s+=mesh(k+l,'Visual','plaster' if k=='Plaster' else 'wood',5 if l=='Far' else 0,5 if l=='Near' else 0)
s+='\n[node name="Collision" type="StaticBody3D" parent="."]\n'
for k,(p,d) in cols.items():s+=f'\n[node name="{k}" type="CollisionShape3D" parent="Collision"]\nposition = {v(p)}\nshape = SubResource("COL{k}")\n'
pf='PF_URB_BriarwellWainscotPartition_008.tscn';(N/pf).write_text(s)
s='[gd_scene format=3]\n'+materials()
for k in ('ReturnWood','ReturnPlaster'):s+=ext(k,'Mesh',base+r[k]['file'])
s+='\n[node name="BriarwellOptionalTerminalEnd" type="Node3D"]\nmetadata/purpose = "Optional exposed end only. Extends 12mm beyond x2 snap line; remove on continuous bay."\n'
s+=mesh('ReturnWood','.','wood')+mesh('ReturnPlaster','.','plaster')
end='PF_URB_BriarwellOptionalTerminal_008.tscn';(N/end).write_text(s)
g='[gd_scene format=3]\n'+ext('part','PackedScene',base+pf)+ext('end','PackedScene',base+end)
deps={'wall':'res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn','floor':'res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn','desk':'res://Map001/Props/C-TABLE-005/PF_ElsenWritingTable.tscn','chair':'res://Map001/Props/C-CHAIR-003/PF_IdraOccasionalChair.tscn'}
for k,p in deps.items():g+=ext(k,'PackedScene',p)
g+='\n[node name="BriarwellActualApartmentReceiver" type="Node3D"]\n'
scene_instances=[('MainPartition','part',(0,0,0),0),('AdjacentPartition','part',(2,0,0),0),('Terminal','end',(2,0,0),0),('ExistingServiceReturn','wall',(-.15,0,2.15),math.pi/2),('OriginalRowanA','floor',(0,0,.15),0),('OriginalRowanB','floor',(2,0,.15),0),('OriginalElsenDesk','desk',(2.65,0,.81),0),('OriginalIdraChair','chair',(2.62,0,1.25),math.pi)]
for name,k,pos,rot in scene_instances:g+=f'\n[node name="{name}" parent="." instance=ExtResource("{k}")]\nposition = {v(pos)}\nrotation = {v((0,rot,0))}\n'
# Diagnostic receiver not a finished roof or complete playable apartment: actual existing structural return and floor.
for name,pos,target,fov in [
 ('RoomEye',(1.18,1.55,2.04),(1.49,1.05,.15),61),
 ('DadoEye',(.57,1.37,.86),(.64,.79,.15),54),
 ('DadoGrazingEye',(.16,.89,.42),(.67,.94,.15),53),
 ('SeamEye',(2.14,1.12,.68),(2.,.73,.15),62),
 ('TerminalEye',(4.48,1.55,.64),(3.94,1.01,.14),52),
 ('NeutralEye',(1.04,1.55,2.13),(1.04,1.40,.15),63)]:
 d=[q-p for p,q in zip(pos,target)];rot=(math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0)
 g+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {v(pos)}\nrotation = {v(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
g+='\n[node name="ObliqueLight" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.30,0.85,0)\nshadow_enabled = true\n'
fn='PF_BriarwellActualApartmentReceiver_008.tscn';(F/fn).write_text(g)
out=H/'assets/map001/architecture/A-INT-008/Briarwell';out.mkdir(exist_ok=True,parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.tres','.import']:shutil.copy2(p,out/p.name)
shutil.copy2(F/fn,H/fn);shutil.copy2(N/'source-dimensions.json',H/'briarwell-expected.json')
print(pf,fn)
