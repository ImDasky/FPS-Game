"""Verify the actual saved two-sided clay shell and its truly seated mortar heel."""
import collections,hashlib,json,math,statistics
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parent.parent
source=Path(bpy.data.filepath)
assert source.resolve()==(ROOT/"source/F-BRICK-001.blend").resolve()
metrics=json.loads((ROOT/"proof/source_metrics.json").read_text())
atlas=json.loads((ROOT/"source/scan_isolation.json").read_text())["isolated_regions"]
def registered_uv(u,v):
    return any(
        x/2048.-.000002<=u<=r/2048.+.000002 and 1.-t/1024.-.000002<=v<=1.-b/1024.+.000002
        for x,b,r,t in (p["pixels"] for p in atlas.values()))
def tree(mesh):
    return BVHTree.FromPolygons([v.co for v in mesh.vertices],[list(p.vertices) for p in mesh.polygons],all_triangles=True)

result={}
for tag,stem in (("detail","LOD0"),("reduced","LOD1")):
    body=bpy.data.objects["BrickChip_"+stem].data
    mortar=bpy.data.objects["Old_Mortar_Heel_"+stem].data
    for mesh in (body,mortar):
        edges=collections.Counter()
        for p in mesh.polygons:
            ids=list(p.vertices)
            for a,b in zip(ids,ids[1:]+ids[:1]):edges[tuple(sorted((a,b)))]+=1
        assert set(edges.values())=={2}
    uv=body.uv_layers["ExactAtlasIsolation"].data
    fired_uvs=[uv[i].uv for poly in body.polygons if poly.material_index==0 for i in poly.loop_indices]
    assert len(fired_uvs)>0 and all(registered_uv(q.x,q.y) for q in fired_uvs)
    shell=tree(body)
    adhesive=tree(mortar)
    clearance=[]
    for x in (-.0645,-.026,.0125):
        for y in (-.033,-.005,.023):
            top,n,fi,d=shell.ray_cast(Vector((x,y,.10)),Vector((0,0,-1)),.098)
            assert top is not None and top.z>.038
            clearance.append(round((top.z-.033)*1000,5))
    touch=[]
    for x,y in ((-.049,-.025),(-.037,-.025),(-.032,-.027),(-.029,-.023)):
        top_m,_,_,_=adhesive.ray_cast(Vector((x,y,.035)),Vector((0,0,-1)),.036)
        low_b,_,_,_=shell.ray_cast(Vector((x,y,-.001)),Vector((0,0,1)),.020)
        assert top_m is not None and low_b is not None and top_m.z>low_b.z
        touch.append(round((top_m.z-low_b.z)*1000,5))
    result[tag]={"body_polygon_count":len(body.polygons),"mortar_polygon_count":len(mortar.polygons),
                 "two_incidents_per_edge_each_closed_shell":True,
                 "probe_top_inner_clearance_mm":clearance,"mortar_overlap_at_four_sites_mm":touch,
                 "verified_fired_uv_loops_in_registered_clay_only_regions":len(fired_uvs)}
a=bpy.data.objects["BrickChip_LOD0"].data
b=bpy.data.objects["Wrong_Smooth_No_Local_Relief"].data
assert len(a.vertices)==len(b.vertices)
cap=list({x for f in a.polygons if f.material_index==1 for x in f.vertices})
dx=[abs(a.vertices[k].co.x-b.vertices[k].co.x) for k in cap]
assert max(dx)>.005 and statistics.median(dx)>.001
data={"pass":True,"source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
 "tool":bpy.app.version_string,"with_actual_binary_geometry":result,
 "local_cut_relief_removed_by_wrong_control_mm":{"samples":len(dx),"median":round(statistics.median(dx)*1000,5),
 "maximum":round(max(dx)*1000,5),"wrong_preserves_macro_split":True},
 "scope":"Actual saved fictional art geometry only; no real-world material behavior or gameplay."}
(ROOT/"proof"/"editable_receipt.json").write_text(json.dumps(data,indent=2)+"\n")
print("F-BRICK-001 Blender reopened solids, mortar overlap and negative geometry PASS")
