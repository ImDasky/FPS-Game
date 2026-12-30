from pathlib import Path
import json,sys,hashlib,bpy
R=Path(sys.argv[sys.argv.index('--')+1]);objs=[q for q in bpy.data.objects if q.type=='MESH'];stock=json.loads((R/'registered-stock.json').read_text());rows=[]
for q in bpy.data.images:
 if q.source!='FILE':continue
 p=Path(bpy.path.abspath(q.filepath));b=p.read_bytes();s=hashlib.sha256(b).hexdigest()
 if q.name in stock:assert s==stock[q.name]['sha256']and q.packed_file is None
 else:assert q.packed_file is not None
 rows.append({'image':q.name,'relative_path':q.filepath,'sha256':s,'bytes':len(b),'unique_packed':q.packed_file is not None,'size_px':list(q.size)})
out={'actual_mesh_objects':len(objs),'triangles':sum(len(q.data.polygons)for q in objs),'unique_packed_images':sum(q['unique_packed']for q in rows),'existing_external_images':sum(not q['unique_packed']for q in rows),'images':rows}
assert out['actual_mesh_objects']==20 and out['triangles']==8280 and out['unique_packed_images']==5 and out['existing_external_images']>=6
(R/'proof/reopened-editable-source.json').write_text(json.dumps(out,indent=2)+'\n');print('CANALWALK_REOPEN',out['actual_mesh_objects'],out['triangles'],out['unique_packed_images'],out['existing_external_images'],flush=True)
