from pathlib import Path
import bpy,json,sys
r=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene;geo=[o for o in s.objects if o.type=='MESH' and o.name.startswith('SM_Valwen_')];polys=sum(len(o.data.polygons)for o in geo);imgs={im.name:len(im.packed_file.data)for im in bpy.data.images if im.packed_file};assert polys==33808 and len(geo)==4 and len(imgs)==9
(r/'proof/reopened-packed-source.json').write_text(json.dumps({'scope':'Actual original native OBJ/PBR in a reopened standalone editable Blender source. The packed textures remain inspectable. Staging floor/lights are not game assets.','real_mesh_objects':{o.name:len(o.data.polygons)for o in geo},'triangles_excluding_stage':polys,'genuine_packed_image_bodies':imgs},indent=2)+'\n');print('VALWEN_REOPENED',polys,len(imgs))
