import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[-1]);images=[];meshes=[]
for im in bpy.data.images:
 if im.source=='FILE':
  p=Path(bpy.path.abspath(im.filepath));assert p.is_file() and not im.packed_file,(im.name,p);im.reload();assert min(im.size)>0;images.append({'name':im.name,'actual_relative_external_path':im.filepath,'actual_source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'dimensions':list(im.size)})
for o in bpy.data.objects:
 if o.type=='MESH':
  b=[o.matrix_world@Vector(c)for c in o.bound_box];sp=[float(max(x[i]for x in b)-min(x[i]for x in b))for i in range(3)];assert sp[0]>.499 and sp[2]>.499 and sp[1]<.005;meshes.append({'mesh':o.name,'obj_sha256':o.get('source_obj_sha256'),'triangles':len(o.data.polygons),'vertices':len(o.data.vertices),'actual_world_x_depth_z_spans_m':sp})
assert len(meshes)==1 and len(images)==5,(len(meshes),len(images));out.write_text(json.dumps({'scope':'Actual optimized R2.1 localized editable reopened from canonical sibling source layout, actual R1 external maps resolved; no duplicate packed map or original meshes.','actual_localized_meshes':meshes,'actual_external_map_reads':images},indent=2)+'\n')
