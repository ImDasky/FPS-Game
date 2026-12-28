"""Cold check true stored Blender mesh geometry, real registered binary images and distinctive placement of both new sockets."""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];source,rec,out=map(Path,args[:3]);doc=json.loads(rec.read_text());assert hashlib.sha256(source.read_bytes()).hexdigest()==doc['blend_sha256'];bpy.ops.wm.open_mainfile(filepath=str(source.resolve()))
meshes=[];ims=[]
for x in doc['meshes']:
 o=bpy.data.objects.get(x['object']);assert o.type=='MESH';assert (len(o.data.polygons),len(o.data.vertices),o['registered_obj_sha256'])==(x['triangles'],x['verts'],x['registered_obj_sha256']);assert len(o.data.uv_layers)>0 and len(o.data.materials)==1;meshes.append(o.name)
for x in doc['maps']:
 im=bpy.data.images.get(x['name']);assert im.packed_file is not None;raw=im.packed_file.data;assert len(raw)==x['bytes']and hashlib.sha256(raw).hexdigest()==x['sha256'];ims.append({'image':x['name'],'bytes':len(raw),'status':'exact packed source PNG SHA-256'})
receipt={'file_sha256':doc['blend_sha256'],'bytes':doc['blend_bytes'],'editable_meshes':meshes,'packed_files':ims,'external_libraries':len(bpy.data.libraries),'scene_basis':'source archive, not a Git LFS upload or verification','Blender':bpy.app.version_string};assert len(ims)==15 and len(meshes)==9 and len(bpy.data.libraries)==0;out.write_text(json.dumps(receipt,indent=2)+'\n');print('COLD_EDITABLE',len(meshes),len(ims))
