"""Render a local visual counterexample; never change/save the input Blender scene."""
import argparse
from array import array
from hashlib import sha256
from pathlib import Path
import json
import math
import random
import shutil
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import numpy as np

SOURCE_COMMIT = "be942a2dde57232413cd92770fc3d3f1032d11c0"
ARCHIVED_LFS_SHA = "743011fcb08f5f1fdfa29b46cb4f8208c77b4e48cd01fdf02faa5f79de92e526"
SIZE = (1024, 640)
SAMPLES = 32
SEED = 44
POSE = Vector((-0.490, -8.420, 1.630))
LOOK = Vector((0.0, -0.260, 1.350))
MARKS = {"aligned": (0.0, -0.460, 2.940), "misleading": (-3.535, -0.460, 2.940)}
CENTERS = {"aligned": (513.205, 161.000), "misleading": (148.907, 157.384)}
MARK_HALF = (0.220, 0.100)
MARKER_NAME = "F01 test only • chevron"
IDENTITY_TOL = 1e-5

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def digest(p):
    h = sha256()
    with p.open("rb") as fp:
        while block := fp.read(1 << 20):
            h.update(block)
    return h.hexdigest()

def compact(v):
    return [round(float(x), 7) for x in v]

def same_vec(a, b, tol=IDENTITY_TOL):
    return (Vector(a) - Vector(b)).length <= tol

def sha_json(x):
    return sha256(json.dumps(x, sort_keys=True).encode("utf-8")).hexdigest()

def scene_state(scene, view_layer):
    # Identity of fixed geometry and placement is verified with the read-only file hash,
    # an evaluated instance census and transforms, and repeatable threshold probes.
    deps = bpy.context.evaluated_depsgraph_get()
    def near_id(o):
        return (
            o.original.name_full, getattr(o.data, "name_full", None),
            o.hide_render, o.hide_viewport,
        )
    rows = []
    for inst in deps.object_instances:
        ob = inst.object
        if ob.name == MARKER_NAME:
            continue
        rows.append((near_id(ob), tuple(compact(row) for row in inst.matrix_world),
                     bool(inst.is_instance)))
    rows.sort(key=repr)
    light_rows = sorted((o.name, o.data.type, quant_light(o.data)) for o in scene.objects if o.type == "LIGHT")
    world = scene.world
    return {
        "unmodified_instance_count": len(rows), "instance_hash": sha_json(rows),
        "object_hash": sha_json(sorted(near_id(o) for o in scene.objects if o.name != MARKER_NAME)),
        "camera": {
            "name": scene.camera.name, "matrix": [compact(row) for row in scene.camera.matrix_world],
            "lens_mm": scene.camera.data.lens, "sensor_width_mm": scene.camera.data.sensor_width,
            "sensor_fit": scene.camera.data.sensor_fit, "clips_m": [scene.camera.data.clip_start, scene.camera.data.clip_end],
            "shift": [scene.camera.data.shift_x, scene.camera.data.shift_y],
        },
        "lighting": {"root_lights": light_rows, "world": world.name if world else None},
        "render": {
            "engine": scene.render.engine, "device": scene.cycles.device, "samples": scene.cycles.samples,
            "seed": scene.cycles.seed, "denoised": scene.cycles.use_denoising,
            "adaptive": scene.cycles.use_adaptive_sampling, "bounces": scene.cycles.max_bounces,
            "res": [scene.render.resolution_x, scene.render.resolution_y],
            "display": [scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure],
            "view_layer": view_layer.name,
        },
    }

def quant_light(d):
    return {"energy": round(d.energy, 7), "rgb": compact(d.color), "size": round(getattr(d, "size", 0.0), 7)}

def ray(scene, xyz, direction, distance):
    dg = bpy.context.evaluated_depsgraph_get()
    h, p, n, idx, ob, _ = scene.ray_cast(dg, Vector(xyz), Vector(direction), distance=distance)
    return {"hit": bool(h), "position_m": compact(p) if h else None, "object": ob.name if h else None}

def threshold(scene):
    return {key: ray(scene, (x, -1.0, 1.35), (0.0, 1.0, 0.0), 1.20)
            for key, x in {"door_center": 0.0, "left_frontage_below_window": -3.535}.items()}

def project(scene, camera, p):
    uv = world_to_camera_view(scene, camera, p)
    require(uv.z > 0, "Expected marker in front of the camera")
    return SIZE[0] * uv.x, SIZE[1] * (1.0 - uv.y)

def plate(scene):
    require(MARKER_NAME not in bpy.data.objects, "Input already contains the test marker")
    stock = ((-.220, 0, -.100), (.220, 0, -.100), (.220, 0, .100), (-.220, 0, .100))
    # A filled downward chevron lies 0.35mm in front of the board.
    motif = ((-.126, -.00035, .027), (0, -.00035, -.041), (.126, -.00035, .027),
             (.126, -.00035, .061), (0, -.00035, -.004), (-.126, -.00035, .061))
    mesh = bpy.data.meshes.new("F01 test only • board and chevron")
    mesh.from_pydata(stock + motif, (), ((0, 1, 2, 3), (4, 5, 8, 9), (5, 6, 7, 8)))
    mesh.update()
    for name, rgb in (("F01 test only • plate", (.621, .478, .232, 1)),
                      ("F01 test only • ink", (.019, .021, .022, 1))):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgb
        bsdf.inputs["Roughness"].default_value = .82
        mesh.materials.append(mat)
    for face in mesh.polygons[1:]:
        face.material_index = 1
    mark = bpy.data.objects.new(MARKER_NAME, mesh)
    scene.collection.objects.link(mark)
    # Keep the diagnostic object out of reflections, bounce, and shadows.
    for attr in ("visible_shadow", "visible_diffuse", "visible_glossy",
                 "visible_transmission", "visible_volume_scatter"):
        setattr(mark, attr, False)
    require(mark.visible_camera, "Marker must be camera visible")
    return mark

def pixel_box(points):
    return [math.floor(min(pt[0] for pt in points)), math.floor(min(pt[1] for pt in points)),
            math.ceil(max(pt[0] for pt in points)), math.ceil(max(pt[1] for pt in points))]

def capture_case(scene, camera, layer, mark, arm, out, do_render):
    probe = threshold(scene)
    require(not probe["door_center"]["hit"], "Central threshold ray is unexpectedly blocked")
    require(probe["left_frontage_below_window"]["hit"], "Negative frontage is unexpectedly clear")
    metrics = {"fixed_state": scene_state(scene, layer), "threshold_rays": probe}
    if arm != "baseline":
        center = mark.matrix_world.translation
        require(same_vec(center, MARKS[arm]), f"Incorrect marker transform for {arm}")
        asset = {"mesh_digest": sha_json({"coordinates": [compact(v.co) for v in mark.data.vertices],
                                         "faces": [tuple(f.vertices) for f in mark.data.polygons],
                                         "slots": [mat.name for mat in mark.data.materials],
                                         "material_indices": [f.material_index for f in mark.data.polygons]}),
                 "reflection_bounce_shadow_disabled": not any(getattr(mark, a) for a in (
                     "visible_glossy", "visible_diffuse", "visible_transmission", "visible_shadow",
                 )), "scale": compact(mark.scale), "orientation": compact(mark.rotation_euler),
                 "center_m": compact(center)}
        XY = project(scene, camera, center)
        require(max(abs(u - v) for u, v in zip(XY, CENTERS[arm])) < 5.0, f"Unregistered framing: {XY}")
        corners = [center + Vector((sx * MARK_HALF[0], 0, sz * MARK_HALF[1])) for sx in (-1, 1) for sz in (-1, 1)]
        roi = pixel_box([project(scene, camera, p) for p in corners])
        require(0 <= roi[0] < roi[2] < SIZE[0] and 0 <= roi[1] < roi[3] < SIZE[1], "Marker out of frame")
        origin = camera.matrix_world.translation
        destinations = [center] + [center.lerp(p, .90) for p in corners]
        hits = []
        for p in destinations:
            delta = p - origin
            hits.append(ray(scene, origin, delta.normalized(), delta.length + .02))
        require(all(x["object"] == MARKER_NAME for x in hits), f"Marker partially occluded for {arm}: {hits}")
        metrics["marker"] = dict(asset, projected_center_px=compact(XY), projected_half_open_bounds_px=roi,
                                 visible_probe_positions=hits)
    else:
        metrics["marker"] = None
    if do_render:
        p = out / f"{arm}.png"
        scene.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
        require(p.is_file() and p.stat().st_size > 0, f"No render for {arm}")
        metrics["image"] = {"file": p.name, "sha256": digest(p), "bytes": p.stat().st_size}
    print("F01_CAPTURE", arm, "rendered" if do_render else "placement only", flush=True)
    return metrics

def rgb_plane(path):
    im = bpy.data.images.load(str(path), check_existing=False)
    try:
        w, h = tuple(im.size)
        require((w, h) == SIZE, f"Wrong dimensions in {path}")
        data = np.zeros(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(data)
        return np.flipud(data.reshape(h, w, 4))[:, :, :3].copy()
    finally:
        bpy.data.images.remove(im)

def pixel_compare(out, records):
    stock = rgb_plane(out / "baseline.png")
    report = {}
    for arm in MARKS:
        rgb = rgb_plane(out / f"{arm}.png")
        dx = np.max(np.abs(rgb - stock), axis=2)
        roi = records[arm]["marker"]["projected_half_open_bounds_px"]
        x0, y0, x1, y1 = (max(0, roi[0] - 5), max(0, roi[1] - 5),
                          min(SIZE[0], roi[2] + 5), min(SIZE[1], roi[3] + 5))
        changes = dx > .025
        inside = int(np.count_nonzero(changes[y0:y1, x0:x1]))
        outside = int(np.count_nonzero(changes)) - inside
        target = rgb[y0:y1, x0:x1]
        require(inside > 120, f"{arm}: visible cue not verified in actual rendered pixels")
        require(outside <= 20, f"{arm}: material pixel changes outside marker bound: {outside}")
        report[arm] = {"threshold_raw_rgb": .025, "inside_changed": inside, "outside_changed": outside,
                       "max_rgb_outside": float(np.max(dx * outside_mask(dx.shape, x0, y0, x1, y1))),
                       "max_rgb_in_cue_roi": float(np.max(target))}
    return report

def outside_mask(shape, x0, y0, x1, y1):
    a = np.ones(shape, dtype=bool)
    a[y0:y1, x0:x1] = False
    return a

def make_blind_intake(out):
    blind = out / "blind"
    blind.mkdir()
    order = list(MARKS)
    random.Random(573).shuffle(order)
    key = {}
    for letter, arm in zip(("A", "B"), order):
        filename = f"{letter}.png"
        shutil.copyfile(out / f"{arm}.png", blind / filename)
        key[filename] = arm
    (blind / "QUESTION.txt").write_text(
        "For each frame: Which opening would you take first to reach the signal station? "
        "Mark it, or say No readable route. What led you there? Record your first answer to each "
        "frame before looking at the other.\n",
        encoding="utf-8",
    )
    return key

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--expected-sha256", required=True)
    ap.add_argument("--mechanical-only", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    input_path = Path(bpy.data.filepath).resolve(strict=True)
    out = a.out.resolve()
    require(input_path != out and not out.exists(), "Use a new output folder distinct from the source")
    require(out.parent.is_dir(), "Create the isolated output parent before running")
    require(digest(input_path) == a.expected_sha256, "Wrong source scene digest")
    require(a.expected_sha256 != ARCHIVED_LFS_SHA, "This run must state source-rebuilt provenance")
    require(bpy.app.version == (4, 3, 2), "Wrong Blender version")
    scene = bpy.context.scene
    layer = bpy.context.view_layer
    require(scene.name == "Relay • Contact", f"Unexpected scene {scene.name!r}")
    require(scene.render.engine == "CYCLES", "Expected native Cycles receiver")
    require("Relay / Low screen" in scene.objects and "Door spill" in scene.objects,
            "Missing source-rebuilt contact installation")
    cam = scene.objects.get("Entry")
    require(cam and cam.type == "CAMERA" and cam.data.type == "PERSP", "Missing native Entry camera")
    cam_fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    require(same_vec(cam.matrix_world.translation, POSE) and same_vec(cam_fwd.normalized(), (LOOK - POSE).normalized()),
            "Entry pose no longer matches the archived rig")
    require(abs(cam.data.lens - 28) < IDENTITY_TOL and abs(cam.data.sensor_width - 36) < IDENTITY_TOL,
            "Entry lens/sensor mismatch")
    require(abs(cam.data.clip_start - .012) < IDENTITY_TOL and abs(cam.data.clip_end - 260) < IDENTITY_TOL,
            "Entry clips mismatch")
    require(not any((cam.data.shift_x, cam.data.shift_y, cam.data.dof.use_dof)), "Unexpected camera shift/DOF")
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = SIZE
    scene.render.resolution_percentage = 100
    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.seed = SEED
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.use_persistent_data = True
    layer.update()
    print("F01_START", input_path.name, a.expected_sha256, "mechanical" if a.mechanical_only else "render", flush=True)

    out.mkdir()
    records = {"baseline": capture_case(scene, cam, layer, None, "baseline", out, not a.mechanical_only)}
    mark = plate(scene)
    for arm, xyz in MARKS.items():
        mark.location = xyz
        layer.update()
        records[arm] = capture_case(scene, cam, layer, mark, arm, out, not a.mechanical_only)
        require(records[arm]["fixed_state"] == records["baseline"]["fixed_state"], "Non-marker state changed")
        require(records[arm]["threshold_rays"] == records["baseline"]["threshold_rays"], "Threshold probe drift")
    ma, mb = (records[name]["marker"].copy() for name in MARKS)
    for key in ("mesh_digest", "rotation", "scale", "orientation", "reflection_bounce_shadow_disabled"):
        require(ma.get(key) == mb.get(key), f"Marker {key} changed besides position")
    require(same_vec(Vector(mb["center_m"]) - Vector(ma["center_m"]), (-3.535, 0, 0)), "Marker move was not X only")
    require(digest(input_path) == a.expected_sha256, "Input scene bytes changed")
    report = {"status": "PLACEMENT CHECKS ONLY" if a.mechanical_only else "FIXTURE VERIFIED; PERCEPTION UNRUN",
              "input_provenance": "source-rebuilt Relay, not published/hydrated native LFS asset",
              "base_commit": SOURCE_COMMIT, "input_sha256": a.expected_sha256,
              "archived_lfs_sha256_distinct": ARCHIVED_LFS_SHA,
              "blender": bpy.app.version_string, "source_unchanged": True, "cases": records,
              "perceptual_observation": None, "human_acceptance": False, "planner_changed": False,
              "limits": "Placement rays verify this threshold segment only. No movement, gameplay, engine, player readability or match evidence."}
    if not a.mechanical_only:
        report["rendered_pixel_change"] = pixel_compare(out, records)
        report["blind_case_key_not_for_reviewer"] = make_blind_intake(out)
    (out / "evidence.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("F01_OK", report["status"], str(out / "evidence.json"), flush=True)

if __name__ == "__main__":
    main()
