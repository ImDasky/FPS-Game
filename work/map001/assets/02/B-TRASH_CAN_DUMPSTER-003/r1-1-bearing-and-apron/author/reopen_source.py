"""Independently reopen packed Quenby source without the original OBJ workspace."""
import bpy,json,sys,hashlib
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]).resolve();p=root/'Quenby_Yard_Bearing_Cradle_and_Undercut_Apron_R1-1.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
objects=[o for o in bpy.data.objects if o.type=='MESH'];images=[i for i in bpy.data.images if i.source=='FILE']
assert len(objects)==41 and sum(len(o.data.polygons) for o in objects)==33004
assert len(images)==11 and all(i.packed_file for i in images)
report={'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'scope':'Independent Blender 4.3.2 reopen of actual near editable source, no studio scene; Far and Godot collision remain independent scene resources.','reopened_objects':len(objects),'reopened_triangles':sum(len(o.data.polygons)for o in objects),'packed_images':[{'name':i.name,'bytes':i.packed_file.size}for i in images],'materials':sorted({o.data.materials[0].name for o in objects}),'all_meshes_editable':all(o.data and len(o.data.vertices)>0 for o in objects)}
(root/'proof/reopened-packed-source.json').write_text(json.dumps(report,indent=2)+'\n');print('QUENBY_REOPENED',len(objects),sum(len(o.data.polygons) for o in objects),len(images))
