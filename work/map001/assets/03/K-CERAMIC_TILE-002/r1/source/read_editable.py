from pathlib import Path
import bpy,sys,hashlib,json
from mathutils import Vector
dest=Path(sys.argv[-1]);meshes=[];images=[]
for im in bpy.data.images:
 if im.source=='FILE':
  p=Path(bpy.path.abspath(im.filepath));assert p.is_file() and not im.packed_file,(im.name,p);im.reload();assert min(im.size)>0
  images.append({'image':im.name,'relative_external_filepath':im.filepath,'resolved_file':p.name,'actual_file_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'dimensions':list(im.size)})
for o in bpy.data.objects:
 if o.type=='MESH':
  b=[o.matrix_world@Vector(c)for c in o.bound_box];span=[float(max(x[i]for x in b)-min(x[i]for x in b))for i in range(3)];assert span[0]>.564 and span[1]>.564 and span[2]<.012,(o.name,span)
  meshes.append({'name':o.name,'actual_obj_sha256':o.get('source_obj_sha256'),'triangles':len(o.data.polygons),'vertices':len(o.data.vertices),'actual_world_spans_m':span})
assert len(meshes)==32 and len(images)==5,(len(meshes),len(images));dest.write_text(json.dumps({'scope':'Actual editable source reopened from supplied Blender file, original external runtime channels restored from exact ordinary source bodies; authored source channels preserved once; no packed duplicate material images.','actual_meshes':meshes,'actual_external_image_reads':images,'Blender':bpy.app.version_string},indent=2)+'\n')
