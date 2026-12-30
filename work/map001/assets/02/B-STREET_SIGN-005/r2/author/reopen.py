from pathlib import Path
import hashlib,json,sys,bpy
R=Path(sys.argv[sys.argv.index('--')+1]);objs=[o for o in bpy.data.objects if o.type=='MESH'];stock=json.loads((R/'registered-stock.json').read_text());rows=[]
for q in bpy.data.images:
 if q.source!='FILE':continue
 p=Path(bpy.path.abspath(q.filepath));b=p.read_bytes();s=hashlib.sha256(b).hexdigest()
 if q.name in stock:assert stock[q.name]['sha256']==s and q.packed_file is None
 elif q.name=='Havencross_Original_Two_Sided_Glazed_Print.png':assert json.loads((R/'proof/prior-original-graphic-reference.json').read_text())['sha256']==s and q.packed_file is None
 else:assert q.packed_file is not None
 rows.append({'image':q.name,'actual_relative_path':q.filepath,'sha256':s,'bytes':len(b),'packed_unique':q.packed_file is not None,'dimensions':list(q.size)})
x={'actual_mesh_objects':len(objs),'triangles':sum(len(q.data.polygons)for q in objs),'unique_packed_images':sum(q['packed_unique']for q in rows),'existing_external_images':sum(not q['packed_unique']for q in rows),'images':rows}
assert x['actual_mesh_objects']==12 and x['triangles']==3456 and x['unique_packed_images']==5 and x['existing_external_images']>=6
(R/'proof/reopened-editable-source.json').write_text(json.dumps(x,indent=2)+'\n');print('HAVENCROSS_R2_REOPEN',x['actual_mesh_objects'],x['triangles'],x['unique_packed_images'],x['existing_external_images'],flush=True)
