from pathlib import Path
import json,bpy,sys
R=Path(sys.argv[sys.argv.index('--')+1]);o=[q for q in bpy.data.objects if q.type=='MESH'];i=[q for q in bpy.data.images if q.packed_file]
result={'mesh_objects':len(o),'triangles':sum(len(q.data.polygons)for q in o),'packed_images':len(i),'images':[{'name':q.name,'dimensions':list(q.size),'packed_bytes':q.packed_file.size}for q in i]}
assert result['mesh_objects']==18 and result['triangles']==3244 and len(i)>=6
(R/'proof/reopened-packed-source.json').write_text(json.dumps(result,indent=2)+'\n');print(result['mesh_objects'],result['triangles'],result['packed_images'],flush=True)
