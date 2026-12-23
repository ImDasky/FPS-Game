"""Render bounded, actual preview evidence directly from the editable source."""
import argparse, hashlib, json, math, sys, time
from pathlib import Path
import bpy
from mathutils import Vector

root=Path(__file__).resolve().parent.parent
p=argparse.ArgumentParser()
p.add_argument("--fast",action="store_true")
p.add_argument("plates",nargs="*")
a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
plates = {
    "01_intact_standing": ("Intact","Matched_Standing_Exterior",False),
    "02_damaged_standing": ("Damaged","Matched_Standing_Exterior",False),
    "03_damaged_reverse": ("Damaged","Reverse_Raking_Interior",False),
    "04_cut_clay": ("Damaged","Break_Edge_Volume_Close",True),
    "05_wrong_flat_cut_clay": ("Wrong_FlatCut","Break_Edge_Volume_Close",True),
    "06_destroyed_standing": ("Destroyed","Matched_Standing_Exterior",False),
    "07_cut_material": ("Damaged","Break_Edge_Volume_Close",False),
}
scene=bpy.context.scene
scene.cycles.use_denoising=False  # installed offline CPU build has no OpenImageDenoise
proof=root/"proof"
output=root/"renders"
ledger=proof/"render_receipts.json"
results=json.loads(ledger.read_text()) if ledger.exists() and not a.fast else dict()
key=bpy.data.objects["Grazing Sun Key"]
old_rot=key.rotation_euler.copy()
for plate in a.plates or plates:
    state,cam,is_clay=plates[plate]
    for coll in bpy.data.collections:
        if coll.name.startswith("Art_"):
            coll.hide_render = coll.name != "Art_"+state
            coll.hide_viewport = coll.name != "Art_"+state
    scene.camera=bpy.data.objects[cam]
    scene.view_settings.exposure=.24 if is_clay else .57
    scene.view_layers[0].material_override=bpy.data.materials["Proof_Clay_Grey_No_Maps"] if is_clay else None
    if is_clay:
        # Dielectric rough clay: no color/normal/roughness maps; hard shallow key.
        look=Vector((1.39,.12,1.35)); dx,dy=(3.9,-.84)
        dolly=Vector((dx,dy,math.hypot(dx,dy)*math.tan(math.radians(13.5))))
        key.rotation_euler=(-dolly).to_track_quat("-Z","Y").to_euler()
    else:
        key.rotation_euler=old_rot
    scene.render.resolution_percentage=55 if a.fast else 100
    scene.cycles.samples=12 if a.fast else 64
    scene.cycles.adaptive_threshold=.03 if a.fast else .008
    if not a.fast:
        scene.cycles.adaptive_min_samples=32
    scene.render.filepath=str(output/(("QUICK_" if a.fast else "")+plate+".png"))
    before=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    path=Path(scene.render.filepath)
    samples=int(scene.cycles.samples)
    results[plate]={
        "state":state,"camera":cam,"camera_position_blender":[round(x,8) for x in scene.camera.location],
        "camera_matrix_blender":[[round(x,9) for x in r] for r in scene.camera.matrix_world],
        "lens_mm":scene.camera.data.lens,"agx_exposure":scene.view_settings.exposure, "clay_all_material_override":is_clay,
        "source_view":"actual Blender Cycles CPU rendered output, not Godot or hardware",
        "resolution":[scene.render.resolution_x*scene.render.resolution_percentage//100,
                      scene.render.resolution_y*scene.render.resolution_percentage//100],
        "max_spp":samples,"min_adaptive_spp":scene.cycles.adaptive_min_samples,
        "elapsed_s":round(time.perf_counter()-before,3),
        "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
        "input_scene_sha256":hashlib.sha256((root/"source"/"E-PWALL-001.blend").read_bytes()).hexdigest(),
        "path":str(path.relative_to(root)),
    }
    dest=proof/("render_quick_receipts.json" if a.fast else "render_receipts.json")
    dest.write_text(json.dumps(results,indent=2)+"\n")
