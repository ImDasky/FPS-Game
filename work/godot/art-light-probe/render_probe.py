"""G60 one-light matched prototype on the byte-verified Relay stock receiver."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

STOCK_SHA = "4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
STOCK_REV = "be942a2dde57232413cd92770fc3d3f1032d11c0"
RES = (544, 340)
SAMPLES = 32
WITNESSES = {
    "enclosure_side": (2.552, -.205, 1.270),
    "rear_mounting_flange": (2.563, -.120, 1.310),
    "receiving_wall": (2.680, -.1115, 1.300),
    "zinc_face_bottom": (2.490, -.2905, 1.135),
    "edge_of_main_box": (2.570, -.288, 1.435),
    "under_window_return": (2.640, -.1115, 1.360),
}
TARGET_NAMES = ("05 / Tie-hole concrete.001", "05 / Tie-hole concrete.004",
                "05 / Tie-hole concrete.006", "05 / Tie-hole concrete.022",
                "05 / Tie-hole concrete.023", "05 / Tie-hole concrete.024")
MATRIX = [
    ("reach", "stock", "finished"),
    ("reach", "adjusted", "finished"),
    ("reach", "wrong_front", "finished"),
    ("reach", "stock", "clay"),
    ("reach", "adjusted", "clay"),
    ("reach", "wrong_front", "clay"),
    ("grazing", "adjusted", "finished"),
    ("grazing", "reverse", "finished"),
    ("grazing", "adjusted", "clay"),
    ("grazing", "reverse", "clay"),
]


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def vec(x):
    return [round(float(v), 8) for v in x]


def encoded(x):
    return hashlib.sha256(json.dumps(x, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def geometry():
    graph = bpy.context.evaluated_depsgraph_get()
    rows = []
    for instance in graph.object_instances:
        obj = instance.object
        if obj.type != "MESH":
            continue
        rows.append([obj.original.name, tuple(instance.persistent_id),
                     [vec(row) for row in instance.matrix_world], len(obj.data.vertices),
                     len(obj.data.polygons), bool(obj.hide_render)])
    detail = {}
    for name in TARGET_NAMES:
        obj = bpy.data.objects[name]
        mesh = obj.data
        detail[name] = encoded([[vec(v.co) for v in mesh.vertices],
                                [list(p.vertices) for p in mesh.polygons],
                                [m.name for m in mesh.materials],
                                [[m.type, m.name] for m in obj.modifiers]])
    return {"mesh_instances": len(rows), "placement_topology_sha256": encoded(sorted(rows)),
            "authored_junction_mesh_slot_sha256": detail}


def camera(scene, view):
    cam = bpy.data.objects.new("G60 " + view, bpy.data.cameras.new("G60 " + view))
    scene.collection.objects.link(cam)
    cam.data.sensor_width = 36
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.lens = 28
    cam.data.clip_start = .02
    cam.data.clip_end = 250
    if view == "reach":
        # Exact prior registered right-context pose, not a new gameplay camera.
        cam.location = (3.2, -1.3, 1.55)
        cam.rotation_euler = (1.28928983, -1e-8, .37615228)
    else:
        cam.location = (3.76, -.79, 1.47)
        cam.rotation_euler = (Vector((2.58, -.135, 1.39)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    return cam


def probe(scene, cam, sun):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    toward_sun = (sun.matrix_world.to_quaternion() @ Vector((0, 0, 1))).normalized()
    result = {}
    for name, point in WITNESSES.items():
        eye = cam.location.copy()
        hit, p, n, face, obj, matrix = scene.ray_cast(dg, eye, (Vector(point)-eye).normalized(), distance=40)
        if not hit:
            result[name] = {"visible_hit": None}
            continue
        direct, q, qnorm, qface, blocker, qmatrix = scene.ray_cast(dg, p+n*.00015, toward_sun, distance=250)
        ndc = world_to_camera_view(scene, cam, p)
        result[name] = {"first_hit_object": obj.original.name, "first_face_id": face, "point_m": vec(p),
                        "normal": vec(n), "projected_pixel": [round(ndc.x*RES[0], 3), round((1-ndc.y)*RES[1], 3)],
                        "cosine_to_direct_key": round(n.dot(toward_sun), 7),
                        "sun_center_ray_occluder": blocker.original.name if direct else None,
                        "sun_center_ray_distance_m": round((q-p).length, 5) if direct else None}
    return result


def lights(scene, sun):
    out = {}
    for o in sorted(scene.objects, key=lambda v: v.name):
        if o.type == "LIGHT":
            out[o.name] = {"type": o.data.type, "energy": float(o.data.energy), "color": vec(o.data.color),
                           "position": vec(o.location), "rotation_x_y": vec(o.rotation_euler[:2]),
                           "rotation_z": None if o == sun else vec([o.rotation_euler.z])[0]}
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args(sys.argv[sys.argv.index("--")+1:])
    out = args.out
    out.mkdir()
    source = Path(bpy.data.filepath)
    assert digest(source) == STOCK_SHA, "not byte-pinned source-rebuilt stock"
    scene = bpy.context.scene
    original_geo = geometry()
    sun = scene.objects["Sun"]
    before_lights = lights(scene, sun)
    original = sun.rotation_euler.z
    angles = {"stock": original, "adjusted": math.radians(32), "wrong_front": 0.0, "reverse": math.radians(-32)}
    actual_views = {view: camera(scene, view) for view in ("reach", "grazing")}
    rr = scene.render
    rr.engine = "CYCLES"
    rr.threads_mode = "FIXED"
    rr.threads = 2
    rr.resolution_x, rr.resolution_y = RES
    rr.resolution_percentage = 100
    rr.use_persistent_data = True
    rr.image_settings.file_format = "PNG"
    rr.image_settings.color_mode = "RGB"
    rr.image_settings.color_depth = "8"
    rr.dither_intensity = 0
    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.seed = 44
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_animated_seed = False
    scene.cycles.use_denoising = False
    mat = bpy.data.materials.new("G60 diagnostic neutral diffuse only")
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    diffuse = mat.node_tree.nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.inputs["Color"].default_value = (.45, .45, .45, 1)
    diffuse.inputs["Roughness"].default_value = 0
    outnode = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(diffuse.outputs[0], outnode.inputs["Surface"])
    view_layer = bpy.context.view_layer
    assert view_layer.material_override is None, "stock finish was not active"
    visibility = {}
    probes = {}
    for view, cam in actual_views.items():
        probes[view] = {}
        for key, azimuth in angles.items():
            sun.rotation_euler.z = azimuth
            findings = probe(scene, cam, sun)
            probes[view][key] = findings
            base = {n:{k:v for k,v in h.items() if "sun_center" not in k and k != "cosine_to_direct_key"}
                    for n,h in findings.items()}
            if view in visibility:
                assert base == visibility[view], "a solar azimuth changed registered camera first hits"
            visibility[view] = base
    metadata = {"scope": "actual Blender CPU Cycles relighting, not Godot or gameplay; no saved .blend edits",
                "source_sha256": STOCK_SHA, "source_revision": STOCK_REV, "blender": bpy.app.version_string,
                "visible_assembly": "LIFT/STOP control rear mounting flange and received side immediately below sill",
                "world": scene.world.name, "exposure": scene.view_settings.exposure, "look": scene.view_settings.look,
                "view_transform": scene.view_settings.view_transform, "resolution": RES, "samples": SAMPLES,
                "threads": rr.threads, "preserved_light_data_except_sun_azimuth": before_lights,
                "key_azimuth_degrees": {k:math.degrees(v) for k,v in angles.items()},
                "camera_records": {v:{"position":vec(cam.location), "rotation":vec(cam.rotation_euler),
                                      "lens":cam.data.lens, "sensor_width":cam.data.sensor_width} for v,cam in actual_views.items()},
                "geometry": original_geo,
                "sun_center_ray_probes": probes, "images": {}}
    (out/"probe.json").write_text(json.dumps(metadata, indent=2)+"\n")
    for view, key, surface in MATRIX:
        start = time.monotonic()
        name = f"{view}-{key}-{surface}.png"
        scene.camera = actual_views[view]
        sun.rotation_euler.z = angles[key]
        view_layer.material_override = mat if surface == "clay" else None
        rr.filepath = str(out/name)
        bpy.ops.render.render(write_still=True)
        metadata["images"][name] = {"sha256": digest(out/name), "seconds": round(time.monotonic()-start, 2),
                                    "camera": view, "azimuth": key, "surface": surface}
        (out/"partial.json").write_text(json.dumps(metadata, indent=2)+"\n")
        print("G60_CAPTURE", name, metadata["images"][name]["seconds"], flush=True)
    sun.rotation_euler.z = original
    view_layer.material_override = None
    bpy.context.view_layer.update()
    assert geometry() == original_geo, "geometry, topology, materials or module transforms changed"
    assert lights(scene, sun) == before_lights and digest(source) == STOCK_SHA
    metadata["stock_source_unchanged"] = True
    metadata["runtime_collision_not_touched"] = True
    (out/"result.json").write_text(json.dumps(metadata, indent=2)+"\n")
    print("G60_DONE", len(metadata["images"]), metadata["geometry"]["mesh_instances"], flush=True)


if __name__ == "__main__":
    main()

