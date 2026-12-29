import bpy,json,sys
from pathlib import Path
R=Path(sys.argv[sys.argv.index('--')+1]);obs=[o for o in bpy.data.objects if o.type=='MESH'];images=[i for i in bpy.data.images if i.packed_file]
out={'mesh_objects':len(obs),'triangles':sum(len(o.data.polygons)for o in obs),'packed_images':len(images),'images':[{'name':im.name,'size':list(im.size),'packed_bytes':im.packed_file.size}for im in images]};assert out['triangles']==6496 and out['mesh_objects']==26 and len(images)>=10
(R/'proof/reopened-packed-source.json').write_text(json.dumps(out,indent=2)+'\n');print(out['mesh_objects'],out['triangles'],out['packed_images'],flush=True)
