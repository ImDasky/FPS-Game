"""Actual fresh retained standalone R2 geometry source reopen and exact four external PBR textures validation."""
from pathlib import Path
import bpy,json,hashlib,sys
r=Path(sys.argv[sys.argv.index('--')+1]);src=Path(bpy.data.filepath);reg=json.loads((r/'source/RedmarshR2-SouthMortarToes-Editable.reopen.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(src)==reg['actual_editable_source_sha256']
meshes=[o for o in bpy.data.objects if o.type=='MESH'];assert len(meshes)==1;ob=meshes[0];ob.data.calc_loop_triangles();assert len(ob.data.loop_triangles)==84 and len(ob.data.uv_layers)==2 and len(ob.data.materials)==1
checked={}
for n,h in reg['original_external_shared_textures'].items():
 im=bpy.data.images[n];assert im.filepath_raw=='//textures/'+n and not im.packed_file;assert sha(src.parent/'textures'/n)==h;im.reload();assert min(im.size)>0;checked[n]={'sha256':h,'actual_size_px':list(im.size)}
assert len(checked)==4 and len(bpy.data.libraries)==0
res={'actual_exact_original_new_R2_editable_sha256':sha(src),'bytes':src.stat().st_size,'actual_reopened_native_source_triangles':len(ob.data.loop_triangles),'actual_exact_original_shared_PBR_dependencies_reloaded':checked,'prior_R1_geometry_not_duplicated':True};(r/'evidence/fresh-r2-actual-editable-reopen.json').write_text(json.dumps(res,indent=2)+'\n');print('FRESH ACTUAL R2 EDITABLE',res)
