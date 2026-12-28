"""Build a receiver-native threshold from the actual editable three-stone mesh. Three bounded player
collision wedges deliberately ignore millimeter tool marks. Artwork and full game remain separate gates."""
from pathlib import Path
import sys,json,hashlib,math
r=Path(sys.argv[1]);p='res://assets/map001/architecture/A-WALL-008/';chunks=['[gd_scene format=3]','[ext_resource type="Material" path="res://MAT_URB_Stone_Plinth_001.tres" id="stock"]']
for nm in ['Near','Far']:
 f='SM_URB_WicklowThreeWeatherstones'+('_LOD1' if nm=='Far' else '')+'_008.obj';url=p+f;assert (r/'native'/f).is_file();chunks.append(f'[ext_resource type="Mesh" path="{url}" id="{nm}"]')
 dst='res://.godot/imported/'+f+'-'+hashlib.md5(url.encode(),usedforsecurity=False).hexdigest()+'.mesh'
 (r/'native'/(f+'.import')).write_text(f'[remap]\nimporter="wavefront_obj"\nimporter_version=1\ntype="Mesh"\npath="{dst}"\n[deps]\nsource_file="{url}"\ndest_files=["{dst}"]\n[params]\ngenerate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\ngenerate_lightmap_uv2=false\nscale_mesh=Vector3(1,1,1)\noffset_mesh=Vector3(0,0,0)\nforce_disable_mesh_compression=true\n')
stone=[('Left',.873,1.351,-.020,.267,.061,.031),('Walk',1.356,2.688,-.023,.314,.017,.018),('Right',2.693,3.114,-.020,.273,.068,.031)]
for name,l,u,re,fr,d,slope in stone:
 verts=[]
 for x in [l,u]:
  for z in [re,fr]:
   for y in [0.,d-slope*(z-re)]:verts.extend([x,y,z])
 chunks+=['[sub_resource type="ConvexPolygonShape3D" id="COL_'+name+'"]','points = PackedVector3Array('+','.join(f'{v:.7f}' for v in verts)+')','margin = 0.0001']
chunks+=['[node name="WicklowThreeWeatherstones" type="Node3D"]','metadata/asset_id = "A-WALL-008"','metadata/scope = "Wicklow Court entrance threshold subassembly; independent three-piece original jointed stone. The entrance wall and door frame are separate components, not implied by this prefab."']
for nm in ['Near','Far']:chunks+=['[node name="'+nm+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("'+nm+'")','material_override = ExtResource("stock")',('visibility_range_end = 5.0' if nm=='Near' else 'visibility_range_begin = 5.0')]
chunks+=['[node name="StoneSeats" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
for nm,*_ in stone:chunks+=['[node name="'+nm+'" type="CollisionShape3D" parent="StoneSeats"]','shape = SubResource("COL_'+nm+'")']
(r/'native/PF_WicklowEntranceThreshold_008.tscn').write_text('\n'.join(chunks)+'\n')
