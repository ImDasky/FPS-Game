"""Cold-open verifier. Uses packed bytes, not on-disk Blender image fallbacks."""
import bpy,sys
from pathlib import Path
import hashlib,json
args=sys.argv[sys.argv.index('--')+1:];expected=json.loads(Path(args[0]).read_text());dest=Path(args[1]);assert not dest.exists()
meshes={o.name:{'triangles':len(o.data.polygons),'vertices':len(o.data.vertices),'all_triangles':all(len(p.vertices)==3 for p in o.data.polygons),'uv_layers':len(o.data.uv_layers),'material':o.data.materials[0].name}for o in bpy.data.objects if o.type=='MESH'}
assert len(meshes)==7 and all(v['all_triangles'] and v['uv_layers']>0 for v in meshes.values());assert sum(v['triangles'] for v in meshes.values())==4236+2156+206+2112+1024
images={}
for im in bpy.data.images:
 if not im.packed_file:continue
 b=im.packed_file.data;n=Path(im.filepath).name;images[n]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
assert images==expected,(images.keys(),expected.keys())
assert not list(bpy.data.libraries)
rec={'application':'Blender '+bpy.app.version_string,'source_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'independent_open':True,'objects':meshes,'packed_images':images,'external_blend_libraries':0,'inventory_slot':'K-METAL-006 only','scope':'Independent open of native file, byte-check all packed source images and actual geometry, no draw-call or artistic acceptance claim'}
dest.write_text(json.dumps(rec,indent=2)+'\n');print('REOPENED',len(meshes),'editable authored meshes,',len(images),'packed images verified')
