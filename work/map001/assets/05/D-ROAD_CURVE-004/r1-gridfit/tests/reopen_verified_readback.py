"""Cold reopen independent retained source from fresh Library retrieval using only pinned shared photograph files."""
from pathlib import Path
import bpy,json,hashlib,sys
src=Path(bpy.data.filepath);args=sys.argv[sys.argv.index('--')+1:];r=Path(args[0]);expect=json.loads((r/'source/Fenbarrow-Editable.reopen.json').read_text());report={};actual={}
for n,h in expect['verified_exact_external_shared_PNGs'].items():
 im=bpy.data.images.get(n);assert im and im.filepath_raw=='//textures/'+n and not im.packed_file
 p=src.parent/'textures'/n;assert hashlib.sha256(p.read_bytes()).hexdigest()==h
 im.reload();assert min(im.size)>0;actual[n]={'size_px':list(im.size),'sha256':h}
for ob in bpy.data.objects:
 if ob.type!='MESH':continue
 role,tier=ob.name.split(' | ');ob.data.calc_loop_triangles();q=len(ob.data.loop_triangles);assert q==expect['reopened_actual_meshes'][tier][role];assert len(ob.data.uv_layers)==2 and all(sl.material and sl.material.use_nodes for sl in ob.material_slots);report.setdefault(tier,{})[role]=q
assert len(report)==2 and all(len(v)==5 for v in report.values()) and len(actual)==13 and len(bpy.data.libraries)==0
(r/'evidence/fresh-retained-source-reopen.json').write_text(json.dumps({'actual_source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'actual_source_bytes':src.stat().st_size,'editable_meshes':report,'shared_external_images_independently_reloaded_and_verified':actual,'no_duplicate_donor_archive_payload':True,'linked_blend_libraries':len(bpy.data.libraries)},indent=2)+'\n')
print('FRESH RETAINED SOURCE REOPEN',len(actual),'real images',sum(len(x)for x in report.values()),'real mesh roles')
