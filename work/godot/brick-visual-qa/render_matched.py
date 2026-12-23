"""One QA-only Blender control set. No project or source scenes are saved."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import sys
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--")+1:]
BASE, OUT, STOCK = (Path(x).resolve() for x in ARGS)
S = BASE / "src" / "brick"
MASTER = "57aa1310464ba9128ae66b1f878ca31a86ce2ff4846aa23ff7b46573548a0b9a"
STOCK_PIN = "4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def report(p,obj):
    with p.open("x") as f:
        json.dump(obj,f,indent=2)
        f.write("\n")


assert sha(S/"relief"/"mesh.f32") == MASTER
assert sha(STOCK) == STOCK_PIN
OUT.mkdir(parents=True,exist_ok=False)
sys.argv=["pinned-v7","--","relief","640","16",str(OUT)]
code=S/"views.py"
env={"__file__":str(code),"__name__":"__main__"}
# By asking the exact original script for no output modes, retain the unmodified
# asset and photographic rig, then vary only the intended comparison channels.
exec(compile(code.read_bytes(),str(code),"exec"),env)

sc=env["sc"]; mesh=env["mesh"]; ob=env["ob"]
sc.cycles.device="CPU"; sc.render.threads_mode="FIXED"; sc.render.threads=2
sc.render.use_persistent_data=False
assert sc.camera == env["main"] and sc.render.engine=="CYCLES"
assert not list(ob.modifiers) and len(mesh.vertices)==901*1201 and len(mesh.polygons)==1080000
mat=mesh.materials[0]; bs=mat.node_tree.nodes.get("Principled BSDF")
outnode=mat.node_tree.nodes.get("Material Output")
clay=env["clay"]; neutral=clay.node_tree.nodes.get("Principled BSDF")
assert not outnode.inputs["Displacement"].is_linked
assert not neutral.inputs["Normal"].is_linked and not neutral.inputs["Base Color"].is_linked and not any(n.type in ("TEX_IMAGE","BUMP","NORMAL_MAP") for n in clay.node_tree.nodes)
assert bs.inputs["Normal"].is_linked and bs.inputs["Roughness"].is_linked

coords=np.empty(len(mesh.vertices)*3,dtype=np.float32)
mesh.vertices.foreach_get("co",coords)
coords=coords.reshape((-1,3))
padded=np.fromfile(S/"relief"/"mesh.f32",dtype="<f4",offset=8)
assert len(padded)==len(coords)
assert np.max(np.abs(-coords[:,1]*1000-padded)) < .001
xz_sha=digest(coords[:,[0,2]])
uv=np.empty(len(mesh.uv_layers.active.data)*2,dtype=np.float32)
mesh.uv_layers.active.data.foreach_get("uv",uv)
uv_sha=digest(uv)
boundaries=np.empty(len(mesh.loops),dtype=np.int32)
mesh.loops.foreach_get("vertex_index",boundaries)
bound_sha=digest(boundaries)
out={}
for state in ["real","flat"]:
    if state=="flat":
        coords[:,1]=0.0
        mesh.vertices.foreach_set("co",np.ascontiguousarray(coords.ravel()))
        mesh.update()
        bpy.context.view_layer.update()
    current=np.empty(coords.size,dtype=np.float32); mesh.vertices.foreach_get("co",current)
    current=current.reshape((-1,3))
    mesh.uv_layers.active.data.foreach_get("uv",uv)
    mesh.loops.foreach_get("vertex_index",boundaries)
    assert digest(current[:,[0,2]])==xz_sha and digest(uv)==uv_sha and digest(boundaries)==bound_sha
    for swatch in ["material","clay"]:
        sc.view_layers[0].material_override=clay if swatch=="clay" else None
        target=OUT/f"{state}-{swatch}.png"
        sc.render.filepath=str(target); start=time.monotonic()
        bpy.ops.render.render(write_still=True)
        ref=[q for q in mat.node_tree.nodes if q.type=="TEX_IMAGE"]
        out[target.name]={"file":sha(target),"seconds":round(time.monotonic()-start,3),
            "amplitude_y_mm":float(np.ptp(current[:,1])*1000),"depth_grid_sha256":digest(current[:,1]),
            "vertices":len(mesh.vertices),"faces":len(mesh.polygons),"xz_geometry_sha256":xz_sha,
            "winding_sha256":bound_sha,"uv_sha256":uv_sha,
            "material_override":bool(sc.view_layers[0].material_override),
            "actual_material_and_bump_enabled":swatch=="material",
            "source_images":[n.image.name for n in ref], "camera":sc.camera.name,
            "camera_m":[float(x) for x in sc.camera.location],"camera_rotation":[float(x) for x in sc.camera.rotation_euler],
            "camera_lens_mm":sc.camera.data.lens, "key_rotation":[float(x) for x in env["sun"].rotation_euler],
            "key_energy":env["sun"].data.energy,"key_angle_rad":env["sun"].data.angle,
            "renderer":sc.render.engine,"samples":sc.cycles.samples,"seed":sc.cycles.seed,
            "denoise":sc.cycles.use_denoising,"resolution":[sc.render.resolution_x,sc.render.resolution_y],
            "look":sc.view_settings.look,"exposure":sc.view_settings.exposure}
        print("G61", target.name, out[target.name]["file"], flush=True)
report(OUT/"matched-native.json",{"Blender":bpy.app.version_string,"master_height_sha256":MASTER,"frames":out})
