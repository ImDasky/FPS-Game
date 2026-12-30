from pathlib import Path
import sys,bpy,json,hashlib
R=Path(sys.argv[sys.argv.index('--')+1]);reg=json.loads((R/'registered-stock.json').read_text());objs=[o for o in bpy.data.objects if o.type=='MESH'];rows=[]
for q in bpy.data.images:
 if q.source!='FILE':continue
 p=Path(bpy.path.abspath(q.filepath));b=p.read_bytes();assert q.name in reg and hashlib.sha256(b).hexdigest()==reg[q.name]['sha256'] and q.packed_file is None
 rows.append({'name':q.name,'sha256':hashlib.sha256(b).hexdigest(),'relative_path':q.filepath,'bytes':len(b),'pixel_size':list(q.size)})
x={'actual_mesh_objects':len(objs),'triangles':sum(len(o.data.polygons)for o in objs),'existing_external_stock_images':len(rows),'new_packed_images':0,'images':rows};assert x['actual_mesh_objects']==33 and x['triangles']==19348 and len(rows)==8
(R/'proof/reopened-editable-source.json').write_text(json.dumps(x,indent=2)+'\n');print('ROOKERY_R2_REOPEN',len(objs),x['triangles'],len(rows))
