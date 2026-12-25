import bpy,json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]).resolve();f=Path(bpy.data.filepath);j=[];bad=[];names=[]
for im in bpy.data.images:
 if not im.filepath:continue
 q=Path(bpy.path.abspath(im.filepath));ok=q.is_file()
 if not ok:bad.append(im.filepath)
 j.append({'path':im.filepath,'exists':ok,'sha256':hashlib.sha256(q.read_bytes()).hexdigest() if ok else None})
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 names.append({'part':o.name,'verts_before_modifiers':len(o.data.vertices),'material':o.data.materials[0].name if o.data.materials else None,'uvs':len(o.data.uv_layers),'editable_modifiers':[m.type for m in o.modifiers]})
 if len(o.data.uv_layers)==0 or len(o.data.materials)!=1:bad.append(o.name)
d={'scope':'Clean Blender reopen of staged authoring source with all linked shared production images. No new copies packed or counted; companion OBJ is engine-ready mesh.','source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'objects':names,'external_images':j,'errors':bad,'pass':len(names)==23 and len(j)==11 and not bad}
(p/'receipt/r6/editable-cold-open.json').write_text(json.dumps(d,indent=2)+'\n');assert d['pass'],[len(names),len(j),bad]
print('EDIT_SOURCE_REOPEN',len(names),len(j))
