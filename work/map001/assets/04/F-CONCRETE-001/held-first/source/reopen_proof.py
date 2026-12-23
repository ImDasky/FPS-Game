"""Read-back of artifact geometry, local decorative envelope, and true clast seating."""
from collections import Counter
import hashlib,json,math,statistics
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parent.parent
sb=Path(bpy.data.filepath)
m=json.loads((ROOT/"proof/source_metrics.json").read_text())
assert sb.resolve()==(ROOT/"source/F-CONCRETE-001.blend").resolve()
results={}
for level,key,binder,clasts in (
 ("detail","cut_aggregate","CementChunk_LOD0","ExposedAggregate_LOD0"),
 ("reduced","reduced_aggregate","CementChunk_LOD1","ExposedAggregate_LOD1"),
):
    data=bpy.data.objects[binder].data
    al=bpy.data.objects[clasts].data
    edge=Counter()
    for p in data.polygons:
        keys=list(p.vertices)
        for q,r in zip(keys,keys[1:]+keys[:1]):
            edge[tuple(sorted((q,r)))]+=1
    assert set(edge.values())=={2} and len(data.polygons)==m[level]["triangles"]
    assert len(al.vertices)==12*m[key]["embedded_clasts"]
    high=[];low=[]
    for i,r in enumerate(m[key]["units"]):
        f=data.polygons[r["source_face"]]
        base=data.vertices[f.vertices[0]].co
        n=f.normal
        ds=[(al.vertices[12*i+j].co-base).dot(n)*1000 for j in range(12)]
        assert f.material_index==1 and min(ds)<0.<max(ds)
        assert abs(min(ds)-r["lowest_signed_mm"])<.015
        assert abs(max(ds)-r["highest_signed_mm"])<.015
        high.append(max(ds));low.append(min(ds))
    mesh=BVHTree.FromPolygons([v.co for v in data.vertices],[list(p.vertices) for p in data.polygons],all_triangles=True)
    columns=[]
    for x in (-.132,-.022,.088):
        for y in (-.069,-.010,.049):  # Blender +Y is Godot -Z
            start=Vector((x,y,.26))
            top,n,face,d=mesh.ray_cast(start,Vector((0,0,-1)),.25)
            assert top is not None and top.z>=.072
            columns.append(round(top.z-.067,6))
    results[level]={"native_mesh_count":2,"clasts_crossing_actual_saved_binder":len(high),
       "min_exposed_mm":round(min(high),4),"median_exposed_mm":round(statistics.median(high),4),
       "max_exposed_mm":round(max(high),4),"worst_inside_binder_mm":round(max(low),4),
       "proxy_inner_top_clearance_checks_m":columns,"closed_binder_edge_incidents":2,"binder_triangles":len(data.polygons)}
solid=bpy.data.objects["CementChunk_LOD0"].data
wrong=bpy.data.objects["Wrong_Flat_Binder_No_Clasts"].data
assert len(solid.vertices)==len(wrong.vertices)
asset_diff=[(a.co-b.co).length for a,b in zip(solid.vertices,wrong.vertices)]
assert max(asset_diff)>.010
result={"pass":True,"source_sha256":hashlib.sha256(sb.read_bytes()).hexdigest(),
    "engine":bpy.app.version_string,"geometry_levels":results,
    "wrong_control":{"matches_binder_section_count":len(wrong.polygons)==len(solid.polygons),
        "max_actual_skin_vertex_delta_mm":round(max(asset_diff)*1000,4),
        "description":"smooth-shell deliberate control removes local stagger and live aggregate geometry, not the broad original silhouette"},
    "scope":"saved editable art mesh readback only, not a real fracture event, forces, occupation or performance"}
(ROOT/"proof"/"editable_receipt.json").write_text(json.dumps(result,indent=2)+"\n")
print("F-CONCRETE-001 reopened native Blender volumes PASS", [d["clasts_crossing_actual_saved_binder"] for d in results.values()])
