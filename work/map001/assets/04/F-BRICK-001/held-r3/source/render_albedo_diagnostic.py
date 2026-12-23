"""Explain crown brightness with a same-view base-color-only render. Never changes source."""
import hashlib,json,struct,sys
from pathlib import Path
import bpy

s=Path(__file__).resolve().parent.parent
f=Path(bpy.data.filepath).resolve()
previous=s.parent/"F-BRICK-001-R2"/"source/F-BRICK-001.blend"
current=s/"source/F-BRICK-001.blend"
assert f in (previous,current)
name="R2" if f==previous else "R3"
world=bpy.context.scene
world.camera=bpy.data.objects["Material_ThreeQuarter"]
for label in ("Bricks085_Fired_Exterior","Original_Press_Bed_R3"):
    if label not in bpy.data.materials:continue
    nodes=bpy.data.materials[label].node_tree.nodes
    links=bpy.data.materials[label].node_tree.links
    p=nodes["Principled BSDF"];out=nodes["Material Output"]
    emit=nodes.new("ShaderNodeEmission")
    links.new(p.inputs["Base Color"].links[0].from_socket,emit.inputs["Color"])
    links.new(emit.outputs["Emission"],out.inputs["Surface"])
world.view_settings.exposure=.14
world.cycles.samples=24
world.cycles.adaptive_min_samples=12
world.cycles.use_denoising=False
world.render.resolution_percentage=65
proof=s/"proof"
raw=proof/f"raw_{name}_base_color_diagnostic.png"
world.render.filepath=str(raw)
bpy.ops.render.render(write_still=True)
src=raw.read_bytes()
to=[src[:8]];offset=8
while offset<len(src):
    n,kind=struct.unpack_from(">I4s",src,offset)
    end=offset+n+12
    if kind!=b"tEXt" or not any(x in src[offset+8:end-4] for x in (b"/workspace/",b"/home/",b"/tmp/")):
        to.append(src[offset:end])
    offset=end
file=s/"renders"/f"{name}_base_color_diagnostic.png"
file.write_bytes(b"".join(to))
entry={"asset_revision":name,"source_sha256":hashlib.sha256(f.read_bytes()).hexdigest(),
 "image_sha256":hashlib.sha256(file.read_bytes()).hexdigest(),"image":file.name,
 "same_camera_matrix":[list(r) for r in world.camera.matrix_world],
 "scope":"Actual Blender base-color-only material diagnostic, not a beauty or a Godot image. Only linked exterior base color is displayed self-lit."}
(proof/f"{name}_base_color_diagnostic.json").write_text(json.dumps(entry,indent=2)+"\n")
