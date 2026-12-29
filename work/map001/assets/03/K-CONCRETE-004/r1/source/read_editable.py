from pathlib import Path
import bpy,sys,hashlib,json
dest=Path(sys.argv[-1])
images=[];meshes=[]
for i in bpy.data.images:
 if i.packed_file:
  z=i.packed_file.data;images.append({'file':i.name,'bytes':len(z),'sha256':hashlib.sha256(z).hexdigest(),'dimensions':list(i.size)})
for o in bpy.data.objects:
 if o.type=='MESH':meshes.append({'name':o.name,'triangles':len(o.data.polygons),'vertices':len(o.data.vertices),'authored_obj_sha256':o.get('source_obj_sha256')})
assert len(images)==6 and len(meshes)==8
dest.write_text(json.dumps({'genuine_true_meshes':meshes,'actual_packed_maps':images,'Blender':bpy.app.version_string},indent=2)+'\n')
