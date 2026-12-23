"""Matched native Blender CPU frames, one held panel. No .blend saves."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("g26_stock",ROOT/"tools"/"bake_panel.py")
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
KEYS=("basecolor","roughness","normal")
CAMERAS={
  "reach":((2.981,-.650,1.343),(2.662,-.115,1.198),54.0),
  "grazing":((3.35,-.391,1.315),(2.59,-.1115,1.265),58.0),
}
ARMS={"mixed":"mixed","2k":"reference"}

def read_maps():
    meta=json.loads((ROOT/"evidence"/"mixed-receipt.json").read_text())
    maps={}; records={}
    for lab,leaf in ARMS.items():
        path=ROOT/leaf
        want=meta[("mixed" if lab=="mixed" else "reference")+"_glb_sha256"]
        assert base.digest(path/"visual"/"relay_cast_panel.glb")==want
        rows={}
        for name in KEYS:
            png=path/"visual"/"maps"/(name+".png")
            assert base.digest(png)==meta["map_png_sha256"][leaf][name]
            loaded=bpy.data.images.load(str(png),check_existing=False)
            loaded.colorspace_settings.name="sRGB" if name=="basecolor" else "Non-Color"
            res=1024 if name=="roughness" and lab=="mixed" else 2048
            assert tuple(loaded.size)==(res,res)
            rows[name]=loaded
        maps[lab]=rows;records[lab]=want
    return maps,records

def run():
    parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    d=args.out.resolve()
    assert d.parent==ROOT
    d.mkdir(exist_ok=True)
    assert bpy.app.background and bpy.app.version[:3]==(4,3,2)
    native=Path(bpy.data.filepath)
    assert base.digest(native)==base.EXPECTED_SHA
    scene=bpy.context.scene
    fac,host,mesh,indices=base.check_stock(scene)
    asset=next(o for o in scene.objects if o.instance_collection==fac)
    for ob in scene.objects:
        if ob!=asset and ob.type not in {"LIGHT","CAMERA"}:
            ob.hide_render=True
    source_geom=host.data
    source_material=source_geom.materials[0]
    bevel=host.modifiers[0]
    donor_scene=bpy.data.scenes.new("G49 UV readback only")
    base.scene_context(donor_scene)
    donor=base.make_donor(mesh,indices,source_material,donor_scene)
    uv=base.paste_uv(mesh,indices,donor)
    # Scene, geometry, UV and viewport never change between the two resolutions.
    raw,digests=read_maps()
    materials={label:base.material_from_maps("G49 "+label,m,uv) for label,m in raw.items()}
    mesh.materials.append(materials["2k"])
    for i in indices:mesh.polygons[i].material_index=1
    base.scene_context(scene)
    captures={}
    camera_info={}
    cameras={}
    for view,(a,b,f) in CAMERAS.items():
        cam=base.camera(scene,"G49 "+view,a,b,lens=f)
        cameras[view]=cam
        ray=(Vector(b)-Vector(a)).normalized()
        hit=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(a),ray,distance=2.0)
        assert hit[0] and hit[4].original == host,(view,str(hit[4].name) if hit[0] else "nothing")
        assert all(base.PANEL_MIN[i]-.000001 <= hit[1][i] <= base.PANEL_MAX[i]+.000001 for i in range(3)), tuple(hit[1])
        camera_info[view]={"camera_m":a,"target_m":b,"lens_mm":f,
          "center_hit_m":list(hit[1]),"center_incidence_deg_off_normal":math.degrees(math.acos(ray.y)),
          "frame_distance_m":(Vector(a)-hit[1]).length}

    def set_arm(arm,override=None):
        base_scene=arm=="original"
        host.data=source_geom if base_scene else mesh
        bevel.show_render=base_scene;bevel.show_viewport=base_scene
        mesh.materials[1]=materials.get(arm,materials["2k"]) if override is None else override
        bpy.context.view_layer.update()

    def save(view,kind,arm):
        base.renderer(scene,w=704,h=480,n={"beauty":28,"roughness":8,"mask":12}[kind],linear=(kind!="beauty"))
        scene.camera=cameras[view]
        f=f"{view}-{kind}-{arm}.png"
        captures[f]=base.capture(scene,d/f)
        print("G49 frame",f,captures[f],flush=True)
    for arm in ("2k","mixed"):
        set_arm(arm)
        for view in CAMERAS:save(view,"beauty",arm)
    adorn=[(m,base.link_emission(m,channel="Roughness")) for m in [source_material,*materials.values()]]
    for arm in ("2k","mixed"):
        set_arm(arm)
        for view in CAMERAS:save(view,"roughness",arm)
    for m,node in adorn:
        base.restore_surface(m);m.node_tree.nodes.remove(node)
    # Geometric-mask controls: only the connected panel is white; no outline from decorations or new meshes.
    black=base.unlit_material("G49 mask black",(0,0,0,1))
    white=base.unlit_material("G49 mask white",(1,1,1,1))
    w=bpy.data.worlds.new("G49 mask ambient black");w.use_nodes=True
    w.node_tree.nodes.get("Background").inputs["Color"].default_value=(0,0,0,1)
    scene.world=w
    set_arm("2k",white)
    seen=set();undos=[]
    for obj in fac.objects:
        if obj.data is None or not hasattr(obj.data,"materials") or obj.data in seen:continue
        seen.add(obj.data)
        for j,mat in enumerate(list(obj.data.materials)):
            if obj==host and j==1:continue
            undos.append((obj.data,j,mat));obj.data.materials[j]=black
    for view in CAMERAS:save(view,"mask","surface")
    for data,j,mat in undos:data.materials[j]=mat
    assert base.digest(native)==base.EXPECTED_SHA
    prov={"source_blender_sha256":base.EXPECTED_SHA,"arms_glb_sha256":digests,"frames_sha256":captures,
          "scope":"Native Blender Cycles CPU rendered the original stock facade with fixed lights and 2K/mixed roughness arms. No Godot pixels.",
          "camera":camera_info,"resolution":[704,480],"beauty_samples":28,"roughness_samples":8,
          "identical_sampling_seed":527,"architectural panel_bounds_blender_m":[base.PANEL_MIN,base.PANEL_MAX]}
    (d/"renders.json").write_text(json.dumps(prov,indent=2)+"\n")
if __name__=="__main__":run()
