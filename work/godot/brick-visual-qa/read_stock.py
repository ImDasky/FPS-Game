"""Independent Blender mesh/polygon metrology of the stock connected Relay panel."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

STOCK, OUT = (Path(q).resolve() for q in sys.argv[sys.argv.index("--")+1:])
STOCK_PIN = "4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
assert hashlib.sha256(STOCK.read_bytes()).hexdigest()==STOCK_PIN
def report(p,obj):
    with p.open("x") as f:
        json.dump(obj,f,indent=2)
        f.write("\n")

bpy.ops.wm.open_mainfile(filepath=str(STOCK),load_ui=False)
sc=bpy.context.scene
collection=bpy.data.collections["05 Facade • Tie-hole concrete"]
original=collection.objects["05 / Tie-hole concrete.001"]
anchor=[v for v in sc.objects if v.instance_collection==collection]
assert len(anchor)==1 and len(original.data.materials)==1 and original.data.materials[0].name=="Forge / Cast aggregate"
dg=bpy.context.evaluated_depsgraph_get()
world=[]
for entry in dg.object_instances:
    if (entry.is_instance and entry.object.original==original and
        entry.parent.original==anchor[0] and entry.persistent_id[1]==2_147_483_647):
        world.append(entry.matrix_world.copy())
assert len(world)==1,world
transform=world[0]
assert all(abs(transform[r][c]-int(r==c))<1e-7 for r in range(4) for c in range(4)),transform
panel=original.evaluated_get(dg)
ev=bpy.data.meshes.new_from_object(panel,preserve_all_data_layers=True,depsgraph=dg)
assert len(ev.polygons)==702
P=[transform@v.co for v in ev.vertices]
expected=[[1.423,-.1115,.8885],[2.737,.0195,1.7665]]
groups=[[j for j,v in enumerate(P) if all(expected[0][i]-1e-6<=v[i]<=expected[1][i]+1e-6 for i in range(3))]]
ids=set(groups[0])
polys=[list(p.vertices) for p in ev.polygons if set(p.vertices)<=ids]
assert len(polys)==54, len(polys)
used={u for p in polys for u in p}
bounds=[[min(P[j][i] for j in used) for i in range(3)],[max(P[j][i] for j in used) for i in range(3)]]
assert np.max(np.abs(np.asarray(bounds)-expected))<1e-5,bounds
connections={j:set() for j in used}
for p in polys:
    for a,b in zip(p,p[1:]+p[:1]):
        connections[a].add(b);connections[b].add(a)
seen=set();todo=[next(iter(used))]
while todo:
    v=todo.pop()
    if v in seen: continue
    seen.add(v);todo.extend(connections[v]-seen)
assert seen==used
tri=BVHTree.FromPolygons(P,polys,all_triangles=False)
def window(a,b,n,c,d,m):
    samples=[]; toward=Vector((0,1,0))
    for z in np.linspace(c,d,m):
        for x in np.linspace(a,b,n):
            loc, normal, _, dist=tri.ray_cast(Vector((x,-.25,z)),toward,.285)
            assert loc is not None, (x,z)
            samples.append((float((loc.y+.1115)*1000),float(normal.y)))
    depth,forward=np.array(samples).T
    q=np.percentile(depth,[0,5,50,95,100])
    return {"window_m":[[a,c],[b,d]],"stride_samples":[n,m],"hits":len(depth),
            "depth_inward_mm":{"minimum":q[0],"p05":q[1],"median":q[2],"p95":q[3],"maximum":q[4]},
            "depth_spread_p05_to_p95_mm":float(q[3]-q[1]),
            "rays_with_more_than_point2_mm_recession":int(np.sum(depth>.2)),
            "rays_with_face_normal_dot_above_point9999":int(np.sum(-forward>.9999))}
stock_data={"source_blend_sha256":STOCK_PIN,"name":original.name,"bounds_m":bounds,
            "batch_evaluated_vertices":len(ev.vertices),"batch_evaluated_faces":len(ev.polygons),
            "connected_panel_vertices":len(used),"connected_panel_faces":len(polys),
            "material_names":[m.name for m in ev.materials],
            "interior_held_20mm_off_factory_edges":window(1.443,2.717,69,.9085,1.7465,55),
            "right_arris_including_original_bevel":window(2.700,2.7369,75,1.1135,1.241,256),
            "units":"A ray starts outside and reports the first actual polygon intersection of the named panel alone, independent of material.",
            "limits":"Source-regenerated receiver, not canonical LFS .blend; stock panel alone, not the entire scene, anchored target or installed Godot palette."}
report(OUT,stock_data)
print("G61 current stock polygon metrics",json.dumps(stock_data),flush=True)
bpy.data.meshes.remove(ev)
