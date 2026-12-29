"""Build Godot native collision LOD-facing prefabs from the editable Cresset source.
The supplied room fixture places this module on real D-SIDEWALK-001 and next to the archived Wicklow entrance.
This only works in an explicitly staged receiver with the two existing shared materials.
"""
from pathlib import Path
import json,hashlib
base=Path(__file__).resolve().parents[1]; native=base/'native'; fixture=base/'fixtures';fixture.mkdir(exist_ok=True);data=json.loads((native/'source-dimensions.json').read_text())['roles']
def read_obj(p):
 v=[];f=[]
 for line in p.read_text().splitlines():
  s=line.split()
  if s and s[0]=='v':v.append([float(t) for t in s[1:4]])
  if s and s[0]=='f':f.append([int(t.split('/')[0])-1 for t in s[1:]])
 return v,f
def floats(xs):return ', '.join('%.7g'%q for q in xs)
def native_obj_settings(fn):
 src='res://assets/map001/architecture/A-WALL-009/'+fn;dst='res://.godot/imported/'+fn+'-'+hashlib.md5(src.encode()).hexdigest()+'.mesh'
 return f'''[remap]
importer="wavefront_obj"
importer_version=1
type="Mesh"
path="{dst}"
[deps]
source_file="{src}"
dest_files=["{dst}"]
[params]
generate_tangents=true
generate_lods=false
generate_shadow_mesh=true
generate_lightmap_uv2=false
scale_mesh=Vector3(1,1,1)
offset_mesh=Vector3(0,0,0)
force_disable_mesh_compression=true
'''
scene=['[gd_scene load_steps=18 format=3]','[ext_resource type="Material" path="res://MAT_URB_Concrete_Cast_001.tres" id="concrete"]','[ext_resource type="Material" path="res://MAT_URB_Brick_Aged_001.tres" id="brick"]']
for role,d in data.items():
 fn=d['file'];scene.append(f'[ext_resource type="ArrayMesh" path="res://assets/map001/architecture/A-WALL-009/{fn}" id="{role}"]');(native/(fn+'.import')).write_text(native_obj_settings(fn))
for role,d in data.items():
 if role.startswith('Infill'):continue
 v,f=read_obj(native/d['file']);p=[c for tri in f for i in tri[::-1] for c in v[i]]  # Godot uses clockwise faces; source OBJ uses CCW.
 scene.append(f'[sub_resource type="ConcavePolygonShape3D" id="COL_{role}"]\nbackface_collision = true\ndata = PackedVector3Array('+floats(p)+')')
scene.append('[sub_resource type="BoxShape3D" id="COL_Infill"]\nsize = Vector3(2.812, 2.832, 0.187)')
scene.append('[node name="CressetYardInfilledLoadingAlcove" type="Node3D"]\nmetadata/asset_id = "A-WALL-009"\nmetadata/units = "metres"\nmetadata/limits = "Static blind service alcove. Not a door, destruction system, or game mode."')
scene.append('[node name="Visual" type="Node3D" parent="."]')
for role,d in data.items():
 mat='brick' if role.startswith('Infill') else 'concrete'; s=f'[node name="{role}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{role}")\nmaterial_override = ExtResource("{mat}")'
 if role=='InfillNear':s+='\nvisibility_range_end = 10.0'
 if role=='InfillFar':s+='\nvisibility_range_begin = 10.0'
 scene.append(s)
scene.append('[node name="StaticStructure" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0')
for role in list(data)[:6]+['Infill']:
 s=f'[node name="{role}" type="CollisionShape3D" parent="StaticStructure"]\nshape = SubResource("COL_{role}")'
 if role=='Infill':s+='\nposition = Vector3(2.027, 1.668, -0.9235)'
 scene.append(s)
(native/'PF_URB_CressetYardLoadingAlcove_009.tscn').write_text('\n\n'.join(scene)+'\n')
pref='res://assets/map001/architecture/'
def unit(name,ref,x,y,z,rz=0):return f'[node name="{name}" parent="." instance=ExtResource("{ref}")]\nposition = Vector3({x},{y},{z})\nrotation = Vector3(0,{rz},0)'
room=['[gd_scene load_steps=4 format=3]',f'[ext_resource type="PackedScene" path="{pref}A-WALL-009/PF_URB_CressetYardLoadingAlcove_009.tscn" id="new"]',f'[ext_resource type="PackedScene" path="{pref}A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn" id="old"]','[ext_resource type="PackedScene" path="res://D-SIDEWALK-001.tscn" id="walk"]','[node name="TrueCressetSnaps" type="Node3D"]',unit('Cresset','new',0,0,0),unit('OriginalWicklow','old',-4,0,0),unit('RightRepeat','new',4,0,0),unit('WalkCenter','walk',0,-.1,-.182,-1.57079632679),unit('WalkLeft','walk',-4,-.1,-.182,-1.57079632679),unit('WalkRight','walk',4,-.1,-.182,-1.57079632679),'[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.41,0.88,0)\nshadow_enabled = true','[node name="Eye" type="Camera3D" parent="."]\nposition = Vector3(0.2,1.55,4.4)\nrotation = Vector3(0.04,-0.42,0)\nfov = 48']
(fixture/'PF_CressetSnapAssembly_009.tscn').write_text('\n\n'.join(room)+'\n')
print('native collision, eight original mesh references and three-module test street written')
