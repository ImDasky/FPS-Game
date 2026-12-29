from pathlib import Path
import hashlib,json,bpy,sys
r=Path(sys.argv[sys.argv.index('--')+1]).resolve();p=r/'Briar_Court_Editable_Static_Signal_R1.blend';bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False);m=[o for o in bpy.data.objects if o.type=='MESH'];ims=[i for i in bpy.data.images if i.source=='FILE'];n=sum(len(o.data.polygons)for o in m)
assert len(m)==33 and n==22436 and len(ims)==16 and all(i.packed_file is not None for i in ims)
out={'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'objects':len(m),'triangles':n,'images':[(i.name,i.packed_file.size)for i in ims],'scope':'Original editable high game mesh with actual registered texture bodies. Far interchange meshes and Godot static collisions are separate native outputs; no proxy for actual frame rate, visual acceptance or electrical functionality.'}
(r/'proof/reopened-packed-source.json').write_text(json.dumps(out,indent=2)+'\n');print('BRIAR_REOPENED',len(m),n,len(ims))
