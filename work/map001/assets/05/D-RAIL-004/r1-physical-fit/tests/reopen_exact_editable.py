"""Fresh actual editable source cold reopen, individual part manifold topology, native role source materials, separately retained photo identities."""
from pathlib import Path
import hashlib,json,sys,bpy,bmesh
r=Path(sys.argv[sys.argv.index('--')+1]);out=Path(sys.argv[sys.argv.index('--')+2]);p=Path(bpy.data.filepath);reg=json.loads((r/'evidence/Hollinwick-source-register.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==reg['editable_source']['sha256']
actual={};photo={}
for T in ['Near','Far']:
 for part in ['Panel','Terminal','StartCaps']:
  col=bpy.data.collections['Editable '+part+' '+T];expect=reg['all_actual_geometry_roles'][part+T]['editable_components'];checks={}
  for o in col.objects:
   if o.type!='MESH':continue
   m=o.data;m.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(m);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-12;(bm.free());assert len(m.uv_layers)==1 and len(m.materials)==1 and m.materials[0].name==o['map_asset_role'];q=expect[o.name];assert q['triangles']==len(m.loop_triangles) and q['vertices']==len(m.vertices)
   checks[o.name]={'triangles':len(m.loop_triangles),'vertices':len(m.vertices),'source_material_role':m.materials[0].name,'closed_manifold':True}
  assert len(checks)==len(expect);actual[part+T]=checks
for n,h in reg['exact_shared_Zinc_PBR_and_height_hashes'].items():
 im=bpy.data.images.get(n);assert im and not im.packed_file and im.filepath_raw=='//textures/'+n;q=p.parent/'textures'/n;assert hashlib.sha256(q.read_bytes()).hexdigest()==h;im.reload();assert min(im.size)>0;photo[n]={'sha256':h,'size_px':list(im.size)}
assert len(photo)==6 and len(bpy.data.libraries)==0
out.write_text(json.dumps({'actual_reopened_source_file_sha256':reg['editable_source']['sha256'],'actual_editable_individual_closed_source_meshes':actual,'actual_original_external_Zinc_image_dependencies_reloaded':photo,'no_duplicate_packed_source_photos_or_linked_blends':True},indent=2)+'\n')
print('REAL HOLLINWICK SOURCE REOPEN',sum(len(x)for x in actual.values()),len(photo),'actual individual parts/shared images')
