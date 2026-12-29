from pathlib import Path
import bpy,json,sys
R=Path(sys.argv[sys.argv.index('--')+1]);obs=[o for o in bpy.data.objects if o.type=='MESH'];imgs=[i for i in bpy.data.images if i.packed_file]
out={'mesh_objects':len(obs),'triangles':sum(len(o.data.polygons)for o in obs),'packed_images':len(imgs),'images':[{'name':i.name,'dimensions':list(i.size),'packed_bytes':i.packed_file.size}for i in imgs]};assert out['mesh_objects']==17 and out['triangles']==17496 and len(imgs)>=10
assert not [o for o in bpy.data.objects if o.type=='LIGHT']
(R/'proof/reopened-packed-source.json').write_text(json.dumps(out,indent=2)+'\n');print(out['mesh_objects'],out['triangles'],out['packed_images'],flush=True)
