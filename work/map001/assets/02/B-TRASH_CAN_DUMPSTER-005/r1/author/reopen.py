from pathlib import Path
import json,sys,bpy
R=Path(sys.argv[sys.argv.index('--')+1]);o=[q for q in bpy.data.objects if q.type=='MESH'];i=[q for q in bpy.data.images if q.packed_file]
out={'mesh_objects':len(o),'triangles':sum(len(q.data.polygons)for q in o),'packed_images':len(i),'images':[{'name':q.name,'dimensions':list(q.size),'packed_bytes':q.packed_file.size}for q in i]};assert out['mesh_objects']==22 and out['triangles']==8208 and len(i)>=10
(R/'proof/reopened-packed-source.json').write_text(json.dumps(out,indent=2)+'\n');print(out['mesh_objects'],out['triangles'],out['packed_images'],flush=True)
