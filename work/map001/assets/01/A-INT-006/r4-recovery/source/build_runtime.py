"""Build actual Godot 4.8 prefab, immutable-scanned donor references, bounded static proxy and explicit LOD import policy.
python build_runtime.py EXACT_R1_FOLDER R4_NATIVE_FOLDER (must already contain the four R4 differences).
All output native meshes have metre-local positions, +Y up, +Z toward the room; no runtime mesh generator."""
from pathlib import Path
import sys,hashlib,json
r,d=map(Path,sys.argv[1:3]);base='res://assets/map001/architecture/A-INT-006/';powder='res://assets/map001/architecture/A-DOOR_FRAME-002/material/'
parts=['BlindSanitaryWall']+['DovebankCourse'+str(i+1) for i in range(7)]+['RecessedCeramicBeds','RolledTileEdgeTermination','ThreeFiredReturnSills','SealedBackSilver','PolishedMirrorFrontSheet','FourMirrorSupportPads']
parts_mats=['plaster']+['ceramic']*8+['coat','ceramic','silver','glass','buffer']
materials={'plaster':'res://MAT_URB_Plaster_Painted_001.tres','ceramic':'res://MAT_URB_Ceramic_Warm_001.tres','coat':powder+'MAT_Frame_Powder.tres','buffer':powder+'MAT_Frame_Buffer.tres','silver':base+'MAT_URB_ClosedMirrorSilver_006.tres','glass':base+'MAT_URB_PolishedMirrorGlazing_006.tres'}
def write(f,s):(d/f).write_text(s.strip()+'\n')
def name(p,far=False):return 'SM_URB_'+p+('_LOD1' if far else '')+'_006.obj'
def selected(p,far):
 n=name(p,far);q=d/n;return q if q.exists() else r/'native'/n
def obj(p):
 v=[];f=[]
 for a in p.read_text().splitlines():
  if a.startswith('v '):v.append(a[2:].split())
  elif a.startswith('f '):f.append([int(x.split('/')[0])-1 for x in a[2:].split()])
 return v,f
S=['[gd_scene format=3]']
for id,url in materials.items():S.append('[ext_resource type="Material" path="'+url+'" id="'+id+'"]')
for far in (False,True):
 lod='Far' if far else 'Near'
 for part in parts:
  n=name(part,far);p=base+n
  S.append('[ext_resource type="Mesh" path="'+p+'" id="'+part+lod+'"]')
  import_id=hashlib.md5(p.encode()).hexdigest()
  t='res://.godot/imported/'+n+'-'+import_id+'.mesh'
  # UID omitted intentionally; native fixture/production references are stable, absolute project-local res paths.
  # Godot may allocate local import UID when receiving cold. It does not change mesh geometry or source.
  write(n+'.import','[remap]\nimporter="wavefront_obj"\nimporter_version=1\ntype="Mesh"\npath="'+t+'"\n[deps]\nfiles=["'+t+'"]\nsource_file="'+p+'"\ndest_files=["'+t+'"]\n[params]\ngenerate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\ngenerate_lightmap_uv2=true\ngenerate_lightmap_uv2_texel_size=0.2\nscale_mesh=Vector3(1,1,1)\noffset_mesh=Vector3(0,0,0)\nforce_disable_mesh_compression=true')
S.append('[ext_resource type="Shape3D" path="'+base+'COL_URB_DovebankActualRecess_006.tres" id="contact"]')
S+=['[node name="DovebankCeramicMirrorPartition" type="Node3D"]']
for far in (False,True):
 lab='Far' if far else 'Near';S.append('[node name="'+lab+'" type="Node3D" parent="."]')
 for part,mat in zip(parts,parts_mats):
  S+=['[node name="'+part+'" type="MeshInstance3D" parent="'+lab+'"]','mesh = ExtResource("'+part+lab+'")','material_override = ExtResource("'+mat+'")',('visibility_range_begin = 12.0' if far else 'visibility_range_end = 12.0')]
S+=['[node name="StaticWall" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0','[node name="ActualCoreMirrorAndSill" type="CollisionShape3D" parent="StaticWall"]','shape = ExtResource("contact")']
write('PF_URB_DovebankWashroomWall_006.tscn','\n'.join(S))
# Closed real Far core, slight sill projection and front glazing: directional non-trigger body. Excludes small relief/pads;
# coarse proxy deliberately sits behind tile noses by up to 16 mm. No fake rectangular face across the mirror cavity.
co=[]
for part in ['BlindSanitaryWall','ThreeFiredReturnSills','PolishedMirrorFrontSheet']:
 v,f=obj(selected(part,True))
 for a,b,c in f:
  for j in (a,c,b):co+=v[j] # OBJ front = CCW, native physics front = clockwise
write('COL_URB_DovebankActualRecess_006.tres','[gd_resource type="ConcavePolygonShape3D" format=3]\n[resource]\nbackface_collision = false\ndata = PackedVector3Array('+','.join(co)+')')
write('MAT_URB_ClosedMirrorSilver_006.tres','[gd_resource type="StandardMaterial3D" format=3]\n[resource]\nalbedo_color = Color(0.93,0.94,0.95,1)\nmetallic = 1.0\nroughness = 0.055\nmetallic_specular = 0.5')
write('MAT_URB_PolishedMirrorGlazing_006.tres','[gd_resource type="StandardMaterial3D" format=3]\n[resource]\ntransparency = 1\nalbedo_color = Color(0.86,0.94,0.93,0.043)\nmetallic = 0.0\nroughness = 0.065\nmetallic_specular = 0.50')
print('DOVEBANK NATIVE SOURCES',len(parts)*2,'real meshes,',len(co)//9,'contact triangles')
