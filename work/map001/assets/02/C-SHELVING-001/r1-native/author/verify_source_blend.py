from pathlib import Path
import bpy,json,hashlib
root=Path(__file__).resolve().parent.parent
p=root/'receiver/A10/editable-source/IndustrialStorageBayA10-Master.blend'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4bcbe8fb3524d874f43e4642ce0141c95e0c31c8531fca0a4f80fd526aafb1c6'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
ob=[o for o in bpy.data.objects if o.type=='MESH']
info={'asset':'C-SHELVING-001','source':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'blender':bpy.app.version_string,'linked_external_libraries':[q.name for q in bpy.data.libraries],'mesh_objects':len(ob),'polygon_faces':sum(len(o.data.polygons) for o in ob),'separately_editable_parts':[o.name for o in ob],'material_count':len(bpy.data.materials),'images':[{'name':i.name,'source':i.source,'packed':bool(i.packed_file)} for i in bpy.data.images],'scope':'Loaded actual archived original editable .blend, not a reconstructed file. GPU/game not tested.'}
(root/'evidence/source-reopen.json').write_text(json.dumps(info,indent=2)+'\n');print('SOURCE_REOPEN',len(ob),info['polygon_faces'],info['linked_external_libraries'],info['images'])
assert len(ob)==96 and not info['linked_external_libraries']
