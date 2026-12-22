"""Read stock evaluated Relay facade/shell geometry, independently of the GLB exporter."""
import hashlib
import json
from pathlib import Path
import sys

import bpy

DIRECTIONS = ((1.0, 0.21, 0.13), (-0.43, 0.83, 0.51), (0.31, -0.67, 0.62), (0.52, 0.10, -0.87))
SOURCE = "4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
COLLECTIONS = {"05 Facade • Tie-hole concrete", "05 Shell • Bunker slab"}


def world_rows():
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for inst in dg.object_instances:
        if not inst.is_instance or inst.parent is None:
            continue
        parent = inst.parent.original
        coll = parent.instance_collection
        if coll is None or coll.name not in COLLECTIONS:
            continue
        ob = inst.object
        # Geometry sets for evaluated FONTs enumerate both their original component and
        # the realized mesh component at the same pose. Read only evaluated triangle meshes.
        if ob.type != "MESH":
            continue
        matrix = inst.matrix_world.copy()
        mesh = ob.to_mesh()
        try:
            mesh.calc_loop_triangles()
            used = {i for t in mesh.loop_triangles for i in t.vertices}
            if not used:
                raise ValueError(f"Empty evaluated mesh for {ob.name}")
            verts = []
            for i in used:
                x, y, z = matrix @ mesh.vertices[i].co
                verts.append((x, z, -y))
            bounds = list(zip(*verts))
            extrema = []
            for d in DIRECTIONS:
                p = [sum(a*b for a,b in zip(v,d)) for v in verts]
                extrema.append([min(p), max(p)])
            out.append({
                "source_object": ob.original.name,
                "source_type": ob.original.type,
                "source_collection": coll.name,
                "triangles": len(mesh.loop_triangles),
                "min_m": list(map(min, bounds)),
                "max_m": list(map(max, bounds)),
                "supports_m": extrema,
            })
        finally:
            ob.to_mesh_clear()
    return sorted(out, key=lambda r:(r["source_collection"],r["source_object"]))


def main():
    target, = sys.argv[sys.argv.index("--")+1:]
    with Path(bpy.data.filepath).open("rb") as f:
        observed = hashlib.file_digest(f,"sha256").hexdigest()
    if observed != SOURCE:
        raise SystemExit("Not the pinned source-rebuilt stock Relay receiver.")
    rows = world_rows()
    if {r["source_collection"] for r in rows} != COLLECTIONS or not any(r["source_type"] == "FONT" for r in rows):
        raise SystemExit("Missing named collection or evaluated text (no reference written).")
    r = {
        "kind":"relay-stock-render-geometry-v1",
        "source_sha256":observed,
        "blender":bpy.app.version_string,
        "scene":bpy.context.scene.name,
        "axes": "Godot metres: (x,z,-y) from evaluated Blender world space; no origin shift.",
        "directions":DIRECTIONS,
        "triangles":sum(x["triangles"] for x in rows),
        "min_m":[min(x["min_m"][i] for x in rows) for i in range(3)],
        "max_m":[max(x["max_m"][i] for x in rows) for i in range(3)],
        "meshes":rows,
    }
    with Path(target).open("x",encoding="utf-8") as f:
        json.dump(r,f,indent=2,sort_keys=True); f.write("\n")


if __name__ == "__main__":
    main()
