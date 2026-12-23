"""Native Blender first-person-distance material diagnostics. No Blender source saves."""
import argparse, hashlib, json, sys
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

STOCK_SHA="4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
G26_SHA="62a209344756bc718aa031651e555553c255c849584a8e13efb310b78e9e3651"
NAME="Relay05_Stock_Cast_ProceduralBake"

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(ok,s):
    if not ok: raise ValueError(s)

def create_m(name,color=None):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    n=m.node_tree.nodes.get("Principled BSDF")
    n.inputs["Metallic"].default_value=0.0
    n.inputs["IOR"].default_value=1.46
    n.inputs["Specular IOR Level"].default_value=.50
    if color is not None:
        n.inputs["Base Color"].default_value=(*color,1)
        n.inputs["Roughness"].default_value=.72
    return m,n

images={}
def image(path,role):
    k=(path,role)
    if k not in images:
        q=bpy.data.images.load(str(path),check_existing=False)
        q.colorspace_settings.name=role
        images[k]=q
    return images[k]

def pbr(name, color, rough, normal, uv, wrong=False):
    m,s=create_m(name)
    nt=m.node_tree
    target_uv=nt.nodes.new("ShaderNodeUVMap");target_uv.uv_map=uv
    def read(path, role):
        t=nt.nodes.new("ShaderNodeTexImage");t.image=image(path,role)
        t.extension="EXTEND";t.interpolation="Linear"
        nt.links.new(target_uv.outputs["UV"],t.inputs["Vector"])
        return t.outputs["Color"]
    nt.links.new(read(color,"sRGB"),s.inputs["Base Color"])
    separate=nt.nodes.new("ShaderNodeSeparateColor");separate.mode="RGB"
    nt.links.new(read(rough,"Non-Color"),separate.inputs["Color"])
    nt.links.new(separate.outputs["Green"],s.inputs["Roughness"])
    nm=nt.nodes.new("ShaderNodeNormalMap");nm.space="TANGENT";nm.uv_map=uv;nm.inputs["Strength"].default_value=1
    nt.links.new(read(normal,"Non-Color"),nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"],s.inputs["Normal"])
    return m

def camera(scene):
    o=bpy.data.objects.new("G62 registered eye",bpy.data.cameras.new("G62 registered eye"))
    o.location=(2.83,-.900,1.577)
    o.rotation_euler=(Vector((2.52,-.1115,1.51))-o.location).to_track_quat("-Z","Y").to_euler()
    o.data.lens=35;o.data.sensor_width=36;o.data.clip_start=.025;o.data.clip_end=20
    scene.collection.objects.link(o)
    scene.camera=o
    return o

def aim(o, target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()

def rig(scene):
    world=bpy.data.worlds.new("G62 controlled overcast fill")
    world.use_nodes=True;bg=world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value=(.50,.55,.60,1);bg.inputs["Strength"].default_value=.42
    scene.world=world
    ld=bpy.data.lights.new("G62 movable neutral key","AREA");ld.energy=31;ld.shape="RECTANGLE";ld.size=.27;ld.size_y=.51
    l=bpy.data.objects.new("G62 movable neutral key",ld);scene.collection.objects.link(l)
    return l

def configure(scene):
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=18
    scene.cycles.use_denoising=False; scene.cycles.use_adaptive_sampling=False;scene.cycles.use_animated_seed=False
    scene.cycles.seed=527
    scene.cycles.max_bounces=3
    rr=scene.render
    rr.threads_mode="FIXED";rr.threads=2
    rr.resolution_x=480;rr.resolution_y=320;rr.resolution_percentage=100
    rr.image_settings.file_format="PNG";rr.image_settings.color_mode="RGB";rr.image_settings.color_depth="8"
    rr.dither_intensity=0;rr.film_transparent=False
    scene.view_settings.view_transform="AgX";scene.view_settings.look="None"
    scene.view_settings.gamma=1;scene.view_settings.exposure=0

def mesh_hash(obj):
    data=obj.data
    state=[[[float(x) for x in (obj.matrix_world@v.co)] for v in data.vertices],
           [list(p.vertices) for p in data.polygons],
           [[float(t) for t in q.uv] for q in data.uv_layers.active.data],
           [[float(c) for c in nor.vector] for nor in data.corner_normals]]
    return hashlib.sha256(json.dumps(state,separators=(",",":")).encode()).hexdigest()

def run():
    p=argparse.ArgumentParser();p.add_argument("g26_visual",type=Path);p.add_argument("candidate_dir",type=Path)
    p.add_argument("output",type=Path);a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    a.g26_visual=a.g26_visual.resolve();a.candidate_dir=a.candidate_dir.resolve()
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    source=Path(bpy.data.filepath)
    need(bpy.app.version[:3]==(4,3,2) and sha(source)==STOCK_SHA,"Exact stock Blender source pin required.")
    need(sha(a.g26_visual/"relay_cast_panel.glb")==G26_SHA,"Exact G26 mesh required.")
    r=json.loads((a.candidate_dir/"manufacture.json").read_text())
    need(r["unchanged_all_nonmodified_view_bytes"] and r["normal_source_png_exact"],"Material-only source guard.")
    scene=bpy.context.scene
    need(scene.name=="Relay • Contact","Wrong stock receiver.")
    fac=bpy.data.collections["05 Facade • Tie-hole concrete"]
    hosts=[o for o in scene.objects if o.instance_collection==fac]
    need(len(hosts)==1,"Expected original facade instance.")
    stock=fac.objects["05 / Tie-hole concrete.001"]
    for o in scene.objects:
        o.hide_render = o not in hosts
    stock.hide_render=True
    prior={o.as_pointer() for o in bpy.data.objects}
    bpy.ops.import_scene.gltf(filepath=str(a.g26_visual/"relay_cast_panel.glb"))
    news=[o for o in bpy.data.objects if o.as_pointer() not in prior]
    imported=[o for o in news if o.name.startswith("CastPanelVisualG26") and o.type=="MESH"]
    need(len(imported)==1,"Missing single imported G26 host mesh.")
    target=imported[0]
    bpy.context.window.scene=scene
    saved_world=target.matrix_world.copy();target.parent=None;target.matrix_world=saved_world
    if not scene.collection.objects.get(target.name):scene.collection.objects.link(target)
    for c in list(target.users_collection):
        if c!=scene.collection:c.objects.unlink(target)
    for o in news:o.hide_render=o!=target
    target.hide_render=False; target.hide_set(False)
    bpy.context.view_layer.update()
    baked=[i for i,m in enumerate(target.data.materials) if m and m.name.startswith(NAME)]
    need(len(baked)==1,"Wrong target material slot.")
    index=baked[0];target.data.calc_loop_triangles()
    need(sum(1 for t in target.data.loop_triangles if target.data.polygons[t.polygon_index].material_index==index)==108,
         "Baked surface must be exact 108-triangle piece.")
    base_digest=mesh_hash(target);uv=target.data.uv_layers.active.name
    c=a.candidate_dir/"maps";s=a.g26_visual/"maps"
    dry=pbr("G62 retained dry G26",s/"basecolor.png",s/"roughness.png",s/"normal.png",uv)
    wet=pbr("G62 bounded wash response",c/"basecolor.png",c/"roughness.png",s/"normal.png",uv)
    bad=pbr("G62 REJECT color wired as roughness",c/"basecolor.png",c/"basecolor.png",s/"normal.png",uv,wrong=True)
    clay=create_m("G62 identical neutral clay",(.39,.39,.39))[0]
    configure(scene);eye=camera(scene);key=rig(scene)
    left=(2.31,-.720,1.64);right=(2.90,-.720,1.64);aimat=(2.58,-.1115,1.54)
    bpy.context.view_layer.update()
    positions={}
    for keyname,pin in {"top_source_hint":(2.585,-.1115,1.763),"lower_wash":(2.58,-.1115,1.35)}.items():
        xy=world_to_camera_view(scene,eye,Vector(pin))
        need(0<xy.x<1 and 0<xy.y<1 and xy.z>0,"Source or tail outside matched framing.")
        positions[keyname]=list(xy)
    captions={}
    for label,mat,where in [
         ("clay-dry",clay,left),("clay-candidate",clay,left),
         ("finished-dry",dry,left),("finished-candidate",wet,left),
         ("wrong-roughness-HOLD",bad,left),("finished-candidate-opposite-key",wet,right)]:
        target.data.materials[index]=mat
        key.location=where;aim(key,aimat)
        bpy.context.view_layer.update()
        need(mesh_hash(target)==base_digest,"Geometry, normal or UV changed between captures.")
        file=out/(label+".png");scene.render.filepath=str(file)
        bpy.ops.render.render(write_still=True,scene=scene.name)
        captions[label]={"native_png_sha256":sha(file),"key_xyz":list(where),"material":mat.name}
    report={"scope":"Native Blender diagnostic of one source-same visual piece at matched physical distance. Not Godot display, gameplay, visual approval or measured real sunlight.",
            "renderer":"Blender 4.3.2 Cycles CPU 2 threads, 480x320 at fixed 18 spp, same camera and seed",
            "eye_m":list(eye.location),"lens_mm":eye.data.lens,"projection_of_source_and_tail":positions,
            "same_geometry_uv_normal_sha256_all_captures":base_digest,
            "capture_part":target.name,"protected_source_blend_sha256":sha(source),"captures":captions}
    (out/"render-evidence.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("G62_RENDER_COMPLETE",json.dumps(report))

if __name__=="__main__":run()
