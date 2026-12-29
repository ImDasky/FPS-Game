from pathlib import Path
import json,sys,bpy,hashlib
R=Path(sys.argv[sys.argv.index('--')+1]);obs=[q for q in bpy.data.objects if q.type=='MESH'];imgs=[q for q in bpy.data.images if q.source=='FILE']
stock=json.loads((R/'registered-stock.json').read_text());rows=[]
for q in imgs:
 path=Path(bpy.path.abspath(q.filepath));assert path.is_file(),(q.name,path)
 b=path.read_bytes();digest=hashlib.sha256(b).hexdigest()
 if q.name in stock:assert digest==stock[q.name]['sha256'] and q.packed_file is None
 else:assert q.packed_file is not None
 rows.append({'image':q.name,'relative_filepath':q.filepath,'sha256':digest,'bytes':len(b),'packed_unique':q.packed_file is not None,'dimensions':list(q.size)})
out={'mesh_objects':len(obs),'triangles':sum(len(o.data.polygons)for o in obs),'images':rows,'unique_packed_images':sum(x['packed_unique']for x in rows),'existing_external_stock_bodies':sum(not x['packed_unique']for x in rows)}
assert out['mesh_objects']==16 and out['triangles']==7584 and out['unique_packed_images']==4 and out['existing_external_stock_bodies']>=7
(R/'proof/reopened-editable-source.json').write_text(json.dumps(out,indent=2)+'\n')
print('BROOKMERE_REOPENED',out['mesh_objects'],out['triangles'],out['unique_packed_images'],out['existing_external_stock_bodies'],flush=True)
