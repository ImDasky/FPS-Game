"""Recover original packed PNG bytes and the archived Blender mesh itself; regenerated OBJ serialization, never asserted to be historical original OBJ bytes. Source is the verified December 28 R2 packed file, see receipt, not rebuilt R1."""
from pathlib import Path
import bpy,os,json,hashlib,sys
from mathutils import Vector
p=Path(__file__).resolve().parents[1];src=Path(os.environ['FALLOW_ORIGINAL_BLEND']).resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest()=='4039da44910908f0debe108098a9e79e65bf08c4d7e116a779256606884134e9'
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
for obj in bpy.context.scene.objects: obj.hide_viewport=False
bpy.context.view_layer.update()
proof={'source_blend_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'recovery_type':'Exact packed PNG bytes; referential identity of decorated polygons/UVs guaranteed by reading archived R2 Blender data. OBJ is NEW serialization of original native mesh; no claim of historical OBJ byte identity.','packed_maps':{},'mesh_bodies':{}}
for im in bpy.data.images:
 if im.packed_file:
  name=Path(im.filepath).name;dest=p/'production/maps'/name;dest.write_bytes(im.packed_file.data);proof['packed_maps'][name]={'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
assert len(proof['packed_maps'])==5
for k in ['Near','Far','SmoothControl']:
 ob=bpy.data.objects['Fallow_'+k];me=ob.data;verts=[ob.matrix_world@v.co for v in me.vertices];uv=me.uv_layers.active.data;cn=me.corner_normals;dest=(p/'production/meshes'if k!='SmoothControl'else p/'proof')/('SM_URB_Fallow_Curb_'+k+'.obj')
 def godot(q):return (q.x,q.z,-q.y)
 def fmt(q):return ' '.join('%.10g'%n for n in q)
 with open(dest,'w')as o:
  o.write('# Original Fallow R2 Blender body recovered from verified private archive; new OBJ serialization, meters, +Y.\n')
  for q in verts:o.write('v '+fmt(godot(q))+'\n')
  uv_ids={};n_ids={};lookup=[];nm=ob.matrix_world.to_3x3().inverted().transposed()
  for loop in me.loops:
   u=fmt(uv[loop.index].uv);n=fmt(godot((nm@cn[loop.index].vector).normalized()))
   if u not in uv_ids:uv_ids[u]=len(uv_ids)+1
   if n not in n_ids:n_ids[n]=len(n_ids)+1
   lookup.append((loop.vertex_index+1,uv_ids[u],n_ids[n]))
  for uu in uv_ids:o.write('vt '+uu+'\n')
  for nn in n_ids:o.write('vn '+nn+'\n')
  for face in me.polygons:
   assert len(face.vertices)==3
   o.write('f '+' '.join('%d/%d/%d'%lookup[j]for j in face.loop_indices)+'\n')
 proof['mesh_bodies'][k]={'original_blender_objects':ob.name,'vertices':len(verts),'triangles':len(me.polygons),'UV_name':me.uv_layers.active.name,'bytes':dest.stat().st_size,'sha256_new_obj':hashlib.sha256(dest.read_bytes()).hexdigest()}
(p/'proof/actual-blender-recovery.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof),flush=True)
