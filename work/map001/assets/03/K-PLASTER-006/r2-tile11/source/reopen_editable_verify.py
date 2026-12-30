import bpy,bmesh,json,sys,hashlib
from pathlib import Path
r=Path(sys.argv[-1]).resolve();sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();p=r/'editable/Rosewick_R2_Tile11_Editable.blend';a=bpy.data.objects['R2_native_exterior_skin_actual'];c=bpy.data.objects['R2_actual_closed_backed_coupon_diagnostic'];assert len(a.data.vertices)==11369 and len(a.data.polygons)==22480;assert len(c.data.vertices)==11369+257;assert len(c.data.polygons)==22992;bpy.context.view_layer.update();diff=max((a.matrix_world@v.co-c.matrix_world@c.data.vertices[v.index].co).length for v in a.data.vertices);assert diff==0.0,diff
bm=bmesh.new();bm.from_mesh(c.data);assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);assert vol>.0006;bm.free();imgs={}
for i in bpy.data.images:
 if i.source=='FILE':
  f=Path(bpy.path.abspath(i.filepath));assert f.is_file()and not i.packed_file,(i.name,i.filepath);imgs[i.name]={'path':str(f.relative_to(r.parent)),'sha256':sha(f),'bytes':f.stat().st_size}
assert len(imgs)==6
out={'actual_reopened_editable_sha256':sha(p),'actual_native_and_closed_coupon_world_top_exact_vertices':len(a.data.vertices),'actual_world_top_max_mismatch_m':diff,'actual_closed_coupon_all_edges_manifold':True,'volume_m3':vol,'actual_existing_referenced_image_bodies':imgs};(r/'evidence/actual-reopened-editable-fresh.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
