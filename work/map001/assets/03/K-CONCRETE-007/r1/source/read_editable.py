from pathlib import Path
import bpy,sys,hashlib,json
from mathutils import Vector
dest=Path(sys.argv[-1])
images=[];meshes=[]
for i in bpy.data.images:
 if i.packed_file:
  z=i.packed_file.data;images.append({'file':i.name,'bytes':len(z),'sha256':hashlib.sha256(z).hexdigest(),'dimensions':list(i.size)})
for o in bpy.data.objects:
 if o.type=='MESH':
  b=[o.matrix_world@Vector(c)for c in o.bound_box];span=[float(max(x[i]for x in b)-min(x[i]for x in b))for i in range(3)];assert span[0]>1.0 and span[2]>1.0 and span[1]<.06,span
  meshes.append({'name':o.name,'triangles':len(o.data.polygons),'vertices':len(o.data.vertices),'authored_obj_sha256':o.get('source_obj_sha256'),'actual_world_x_depth_height_spans_m':span,'actual_world_bounds_m':[[float(min(x[i]for x in b)),float(max(x[i]for x in b))]for i in range(3)]})
assert len(images)==6 and len(meshes)==8
dest.write_text(json.dumps({'genuine_true_meshes':meshes,'actual_packed_maps':images,'Blender':bpy.app.version_string},indent=2)+'\n')
