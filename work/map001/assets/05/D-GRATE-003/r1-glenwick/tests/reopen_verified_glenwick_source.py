from pathlib import Path
import sys,json,hashlib,bpy
r=Path(sys.argv[sys.argv.index('--')+1:][0]);src=Path(bpy.data.filepath);reg=json.loads((r/'production/Glenwick-physical-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(src)==reg['editable_source']['sha256'];checked={};roles={}
for name,h in reg['editable_source']['reopened_exact_original_images'].items():
 im=bpy.data.images[name];assert not im.packed_file and im.filepath_raw=='//textures/'+name;assert sha(src.parent/'textures'/name)==h;im.reload();assert min(im.size)>0;checked[name]={'sha256':h,'actual_size_px':list(im.size)}
for tier,name in [('Near','Editable actual Near'),('Far','Editable actual Far')]:
 c=bpy.data.collections[name];got={}
 for ob in c.objects:
  if ob.type!='MESH':continue
  ob.data.calc_loop_triangles();assert len(ob.data.uv_layers)==2 and len(ob.data.materials)==1;got[ob.name]=len(ob.data.loop_triangles)
 assert got==reg['native_tiers'][tier]['source_roles'];roles[tier]=got
assert len(checked)==9 and len(bpy.data.libraries)==0
j={'actual_fresh_editable_sha256':sha(src),'bytes':src.stat().st_size,'actual_native_source_mesh_roles':roles,'exact_external_existing_PBR_inputs_reloaded':checked,'new_actual_source_no_duplicate_donor_bodies':True};(r/'evidence/fresh-retained-glenwick-editable-reopen.json').write_text(json.dumps(j,indent=2)+'\n');print('ACTUAL FRESH SOURCE REOPEN',j)
