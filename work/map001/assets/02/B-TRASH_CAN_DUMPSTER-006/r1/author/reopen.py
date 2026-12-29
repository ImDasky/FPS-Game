from pathlib import Path
import json,sys,bpy,hashlib
R=Path(sys.argv[sys.argv.index('--')+1]);obs=[q for q in bpy.data.objects if q.type=='MESH'];imgs=[q for q in bpy.data.images if q.source=='FILE'];stock=json.loads((R/'registered-stock.json').read_text());rows=[]
for q in imgs:
 p=Path(bpy.path.abspath(q.filepath));b=p.read_bytes();digest=hashlib.sha256(b).hexdigest()
 if q.name in stock:assert digest==stock[q.name]['sha256'] and q.packed_file is None
 else:assert q.packed_file is not None
 rows.append({'image':q.name,'relative_path':q.filepath,'sha256':digest,'bytes':len(b),'packed_unique':q.packed_file is not None,'dimensions':list(q.size)})
out={'mesh_objects':len(obs),'triangles':sum(len(q.data.polygons)for q in obs),'images':rows,'unique_packed_images':sum(x['packed_unique']for x in rows),'external_existing_images':sum(not x['packed_unique']for x in rows)}
assert out['mesh_objects']==9 and out['triangles']==15552 and out['unique_packed_images']==5 and out['external_existing_images']>=6
(R/'proof/reopened-editable-source.json').write_text(json.dumps(out,indent=2)+'\n');print('KINSLEY_REOPEN',out['mesh_objects'],out['triangles'],out['unique_packed_images'],out['external_existing_images'],flush=True)
