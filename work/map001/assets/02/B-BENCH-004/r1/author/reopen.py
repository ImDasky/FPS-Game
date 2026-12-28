"""Reopen the packed Blender master without relying on any external native texture paths and check that its counted source meshes correspond to the native triangles."""
import bpy,hashlib,json,sys
from pathlib import Path
r=Path(sys.argv[sys.argv.index('--')+1]);used={};imgs={}
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.name.startswith('SM_Nerlow_'):used[ob.name]={'triangles':len(ob.data.polygons),'materials':[v.name for v in ob.data.materials],'uv_sets':len(ob.data.uv_layers)}
for im in bpy.data.images:
 if im.source=='FILE':
  assert im.packed_file is not None;im.pixels[0];data=bytes(im.packed_file.data);imgs[im.name]={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'dimensions':list(im.size)}
assert len(used)==5 and len(imgs)>=13 and sum(o['triangles']for o in used.values())==41160
(r/'proof/reopened-source.json').write_text(json.dumps({'engine':bpy.app.version_string,'scope':'Native-equivalent actual Blender source, view data and packed PBR images. CPU source proof not GPU/production approval.','objects':used,'packed_image_files':imgs},indent=2)+'\n');print('NERLOW_NATIVE_SOURCE_REOPEN',len(used),len(imgs),sum(o['triangles']for o in used.values()))
