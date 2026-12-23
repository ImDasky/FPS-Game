"""Bake the unchanged stock 05-PJ-01 panel. CPU Blender 4.3.2, headless, no source saves."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector

EXPECTED_SHA = "4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
G14_ASSET_SHA = "c91b60c2e775d579a2224999d27a8c4a62cbb762193506c098d7b36e3f4df571"
COLLECTION = "05 Facade • Tie-hole concrete"
HOST = "05 / Tie-hole concrete.001"
MATERIAL = "Forge / Cast aggregate"
PANEL_MIN = (1.423,-.1115,.8885)
PANEL_MAX = (2.737,.0195,1.7665)
TARGET = Vector((2.08,-.1115,1.3275))
SHADE_CHANNELS = {
    "basecolor": "Base Color",
    "roughness": "Roughness",
    "normal": "Normal",
}

def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def scene_context(scene):
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()

def check_stock(scene):
    fac = bpy.data.collections[COLLECTION]
    copies = [o for o in scene.objects if o.instance_collection == fac]
    assert len(copies)==1 and not copies[0].location.length and not copies[0].rotation_euler.to_quaternion().angle
    host = fac.objects[HOST]
    assert host.type == "MESH" and len(host.data.materials)==1 and host.data.materials[0].name == MATERIAL
    assert list(m.type for m in host.modifiers)==["BEVEL"]
    mod=host.modifiers[0]
    assert mod.segments == 2 and abs(mod.width-.005)<1e-7
    f=host.data.polygons[38]
    assert list(f.vertices)==[48,49,53,52] and (f.center-TARGET).length<1e-5
    assert len(host.data.vertices)==104 and len(host.data.polygons)==78
    assert (host.matrix_world.translation.length==0)
    dep=bpy.context.evaluated_depsgraph_get()
    deps=[e.matrix_world.copy() for e in dep.object_instances if e.is_instance and e.object.original==host
          and e.parent.original==copies[0] and e.persistent_id[1]==2_147_483_647]
    assert len(deps)==1 and all(abs(deps[0][i][j]-int(i==j))<1e-7 for i in range(4) for j in range(4))
    mesh=bpy.data.meshes.new_from_object(host.evaluated_get(dep),preserve_all_data_layers=True,depsgraph=dep)
    assert mesh is not None and len(mesh.polygons)==702
    selected={p.index for p in mesh.polygons if all(
        all(PANEL_MIN[a]-1e-6 <= mesh.vertices[v].co[a] <= PANEL_MAX[a]+1e-6 for a in range(3))
        for v in p.vertices)}
    assert 12<len(selected)<len(mesh.polygons)
    owners = connected_face_component(mesh,next(i for i in selected if (mesh.polygons[i].center-TARGET).length<.003))
    assert selected==owners,"Exact physical panel and connected component must agree"
    return fac,host,mesh,sorted(selected)

def connected_face_component(mesh,start):
    by_v=[[] for _ in mesh.vertices]
    for p in mesh.polygons:
        for v in p.vertices:
            by_v[v].append(p.index)
    ids={start}
    queue=[start]
    while queue:
        i=queue.pop()
        for v in mesh.polygons[i].vertices:
            for f in by_v[v]:
                if f not in ids:
                    ids.add(f);queue.append(f)
    return ids

def camera(scene, name, xyz, target, lens=54, orth=0):
    cam=bpy.data.objects.new(name,bpy.data.cameras.new(name))
    scene.collection.objects.link(cam)
    cam.location=xyz
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.clip_start=.01;cam.data.clip_end=20
    cam.data.lens=lens;cam.data.sensor_width=36
    if orth:
        cam.data.type="ORTHO";cam.data.ortho_scale=orth
    return cam

def renderer(scene, n=12,w=704,h=480,linear=False,opaque=True):
    scene.render.engine="CYCLES"
    cy=scene.cycles; cy.device="CPU";cy.samples=n; cy.use_denoising=False
    cy.use_adaptive_sampling=False;cy.use_animated_seed=False;cy.seed=527
    cy.max_bounces=3
    rr=scene.render;rr.resolution_x=w;rr.resolution_y=h;rr.resolution_percentage=100
    rr.image_settings.file_format="PNG";rr.image_settings.color_mode="RGB";rr.image_settings.color_depth="8"
    rr.dither_intensity=0
    rr.film_transparent=not opaque
    scene.view_settings.view_transform="Standard" if linear else "AgX"
    scene.view_settings.look="None"
    scene.view_settings.gamma=1;scene.view_settings.exposure=0

def capture(scene, path):
    scene.render.filepath=str(path);bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True,scene=scene.name)
    return digest(path)

def get_shader(material):
    nt=material.node_tree
    out=next(x for x in nt.nodes if x.type=="OUTPUT_MATERIAL" and x.is_active_output)
    p=next(x for x in nt.nodes if x.type=="BSDF_PRINCIPLED")
    return nt,out,p

def link_emission(material, channel=None, color=None, normal=False, src_socket=None):
    nt,out,p=get_shader(material)
    em=nt.nodes.new("ShaderNodeEmission")
    if src_socket is not None:
        nt.links.new(src_socket,em.inputs[0])
    elif channel is not None:
        old=p.inputs[channel]
        if old.is_linked:
            sock=old.links[0].from_socket
            if normal:
                m=nt.nodes.new("ShaderNodeVectorMath");m.operation="MULTIPLY_ADD"
                m.inputs[1].default_value=(.5,.5,.5);m.inputs[2].default_value=(.5,.5,.5)
                nt.links.new(sock,m.inputs[0]);sock=m.outputs["Vector"]
            nt.links.new(sock,em.inputs[0])
        else:
            f=old.default_value
            em.inputs[0].default_value=(f,f,f,1) if isinstance(f,float) else tuple(f)
    else:
        em.inputs[0].default_value=color
    nt.links.new(em.outputs[0],out.inputs["Surface"])
    return em

def restore_surface(material):
    nt,out,p=get_shader(material)
    nt.links.new(p.outputs["BSDF"],out.inputs["Surface"])

def stock_seed(scene,host,out):
    renderer(scene,n=1,w=96,h=72,linear=True)
    cam=camera(scene,"G26 constant Object Info readback",(2.125,-1.3,1.33),(2.125,-.1115,1.33),orth=.086)
    scene.camera=cam
    deps=bpy.context.evaluated_depsgraph_get()
    hit=scene.ray_cast(deps,cam.location,Vector((0,1,0)),distance=2)
    assert hit[0] and hit[4].original == host, (hit[0],hit[4].name,tuple(hit[1]))
    material=host.data.materials[0]
    random=next(n for n in material.node_tree.nodes if n.bl_idname=="ShaderNodeObjectInfo").outputs["Random"]
    em=link_emission(material,src_socket=random)
    rr=scene.render;rr.image_settings.file_format="OPEN_EXR";rr.image_settings.color_depth="32"
    path=out/"tmp"/"original_seed.exr"
    capture(scene,path)
    image=bpy.data.images.load(str(path),check_existing=False)
    px=np.empty(len(image.pixels),dtype=np.float32);image.pixels.foreach_get(px)
    px=px.reshape(image.size[1],image.size[0],4)[12:-12,20:-20,:3]
    observed=float(np.median(px))
    spread=float(np.max(np.abs(px-observed)))
    assert 0 < observed < 1 and spread<1e-6,(observed,spread)
    restore_surface(material);material.node_tree.nodes.remove(em)
    return {"source_instance_random":observed,"px_max_variation":spread,
            "readback_px":px.shape[0]*px.shape[1],"sha256":digest(path)}

def make_donor(evaluated,indices,material,baking_scene):
    # Mesh vertex coordinates stay in original world-aligned host object coordinates.
    order=sorted({i for f in indices for i in evaluated.polygons[f].vertices})
    ids={i:j for j,i in enumerate(order)}
    donor_mesh=bpy.data.meshes.new("G26 evaluated panel with new UVs")
    donor_mesh.from_pydata([evaluated.vertices[i].co.copy() for i in order],[],
        [tuple(ids[v] for v in evaluated.polygons[i].vertices) for i in indices])
    for i,p in enumerate(donor_mesh.polygons):
        p.use_smooth=evaluated.polygons[indices[i]].use_smooth
    donor_mesh.update()
    donor_mesh.normals_split_custom_set([
        evaluated.corner_normals[l].vector.copy() for i in indices for l in evaluated.polygons[i].loop_indices
    ])
    donor_mesh.materials.append(material)
    ob=bpy.data.objects.new("G26 exact existing stock panel donor",donor_mesh)
    baking_scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(67),island_margin=.023,margin_method="FRACTION",
        area_weight=.1,correct_aspect=False,scale_to_bounds=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv=donor_mesh.uv_layers.active
    assert uv and len(uv.data)==len(donor_mesh.loops)
    return ob

def freeze_random(material,value):
    nt,out,p=get_shader(material)
    random=next(n for n in nt.nodes if n.bl_idname=="ShaderNodeObjectInfo").outputs["Random"]
    repl=nt.nodes.new("ShaderNodeValue").outputs[0];repl.default_value=value
    targets=[ln.to_socket for ln in random.links]
    assert len(targets)==1
    for dst in targets:
        nt.links.new(repl,dst)

def bake(scene,material,donor,out,res):
    scene_context(scene)
    renderer(scene,n=4,w=64,h=64,linear=True)
    nt,out_node,p=get_shader(material)
    pics={}
    img_node=nt.nodes.new("ShaderNodeTexImage")
    for name,channel in SHADE_CHANNELS.items():
        pic=bpy.data.images.new("Relay05 "+name,width=res,height=res,alpha=False,
            float_buffer=False,is_data=name!="basecolor")
        pic.colorspace_settings.name="sRGB" if name=="basecolor" else "Non-Color"
        path=out/"visual"/"maps"/(name+".png")
        img_node.image=pic;nt.nodes.active=img_node;img_node.select=True
        if name != "normal":
            em=link_emission(material,channel=channel)
            nt.nodes.active=img_node
            result=bpy.ops.object.bake(type="EMIT",use_selected_to_active=False,margin=12,margin_type="EXTEND")
            restore_surface(material);nt.nodes.remove(em)
        else:
            result=bpy.ops.object.bake(type="NORMAL",normal_space="TANGENT",normal_r="POS_X",normal_g="POS_Y",
                normal_b="POS_Z",use_selected_to_active=False,margin=12,margin_type="EXTEND")
        assert result=={"FINISHED"},(name,result)
        pic.filepath_raw=str(path);pic.file_format="PNG";pic.save()
        # Force read from emitted artifact, not mutable bake buffer.
        loaded=bpy.data.images.load(str(path),check_existing=False)
        loaded.colorspace_settings.name=pic.colorspace_settings.name
        pics[name]=loaded
        print("G26 baked",name, f"{path.stat().st_size:,} bytes",flush=True)
    return pics

def material_from_maps(name, pics,uv_name):
    out=bpy.data.materials.new(name)
    out.use_nodes=True
    nt,_,p=get_shader(out)
    uv=nt.nodes.new("ShaderNodeUVMap");uv.uv_map=uv_name
    for key,pic in pics.items():
        tex=nt.nodes.new("ShaderNodeTexImage");tex.image=pic;tex.interpolation="Linear";tex.extension="EXTEND"
        nt.links.new(uv.outputs[0],tex.inputs["Vector"])
        if key=="normal":
            normal=nt.nodes.new("ShaderNodeNormalMap");normal.uv_map=uv_name;normal.space="TANGENT"
            nt.links.new(tex.outputs["Color"],normal.inputs["Color"])
            nt.links.new(normal.outputs["Normal"],p.inputs["Normal"])
        else:
            nt.links.new(tex.outputs["Color"],p.inputs[SHADE_CHANNELS[key]])
    p.inputs["Metallic"].default_value=0.0
    return out

def paste_uv(evaluated, indices,donor):
    source=donor.data.uv_layers.active
    mapped=evaluated.uv_layers.new(name="G26_ExactPanel")
    for i,j in enumerate(indices):
        src=donor.data.polygons[i]
        dst=evaluated.polygons[j]
        assert len(src.loop_indices)==len(dst.loop_indices)
        for a,b in zip(src.loop_indices,dst.loop_indices):
            u=source.data[a].uv
            assert -.001<=u.x<=1.001 and -.001<=u.y<=1.001
            mapped.data[b].uv=u
            assert (donor.data.vertices[donor.data.loops[a].vertex_index].co-evaluated.vertices[evaluated.loops[b].vertex_index].co).length==0
    return mapped.name

def flat_material(source):
    # Exactly the defaults in G14: base diffuse at (0.283, .262, .217) and midpoint of old roughness.
    m=bpy.data.materials.new("Forge_Cast_aggregate")
    m.use_nodes=True
    _,_,p=get_shader(m)
    p.inputs["Base Color"].default_value=source.diffuse_color
    p.inputs["Roughness"].default_value=(.36+.86)*.5
    p.inputs["Metallic"].default_value=0.0
    return m

def unlit_material(name,color):
    m=bpy.data.materials.new(name);m.use_nodes=True
    link_emission(m,color=color)
    return m

def export_piece(export_scene, mesh, material, flat, indices, out):
    scene_context(export_scene)
    part_mesh=mesh.copy()
    part_mesh.materials.clear()
    part_mesh.materials.append(flat)
    part_mesh.materials.append(material)
    for i in indices:
        part_mesh.polygons[i].material_index=1
    obj=bpy.data.objects.new("CastPanelVisualG26",part_mesh)
    export_scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    dest=out/"visual"/"relay_cast_panel.glb"
    args=dict(filepath=str(dest),export_yup=True,export_format="GLB",use_selection=True,
          export_apply=False,export_texcoords=True,export_normals=True,export_tangents=True,
          export_animations=False,export_cameras=False,export_lights=False,export_extras=False,
          export_skins=False,export_morph=False)
    assert bpy.ops.export_scene.gltf(**args)=={"FINISHED"}
    return digest(dest)

def matched(scene,fac,host,mesh,panel,flat,indices,out):
    scene_context(scene)
    # Same original facade instance, plus original world and direct Sun/area lights. No game import claim.
    src_data=host.data
    src_pbr=src_data.materials[0]
    original_mod=host.modifiers[0]
    carrier=mesh.copy(); carrier.materials.clear();carrier.materials.append(src_pbr);carrier.materials.append(panel)
    for i in indices: carrier.polygons[i].material_index=1
    shots={
        "reach":camera(scene,"G26 reach",(2.981,-.650,1.343),(2.662,-.115,1.198)),
        "headon":camera(scene,"G26 head-on",(2.08,-1.2,1.32),(2.08,-.1115,1.32),lens=36),
    }
    def baked_on(state, override=None):
        original_mod.show_render=not state;original_mod.show_viewport=not state
        host.data=carrier if state else src_data
        carrier.materials[1]=panel if override is None else override
        bpy.context.view_layer.update()
    receipts={}
    def shot(view,label,n=12,linear=True):
        renderer(scene,n=n,linear=linear)
        scene.camera=shots[view]
        filename=f"{view}-{label}.png"
        receipts[filename]=capture(scene,out/"evidence"/filename)
    # Head-on and oblique color, plus roughness and fixed-light beauty.
    for channel in ("Base Color","Roughness"):
        kc="color" if channel=="Base Color" else "rough"
        added=[(m,link_emission(m,channel=channel)) for m in (src_pbr,panel,flat)]
        for mode in (("stock",None),("baked",None),("flat",flat)):
            baked_on(mode[0]!="stock",mode[1])
            shot("headon",kc+"-"+mode[0],n=8)
            if kc=="color" and mode[0]!="flat":
                shot("reach",kc+"-"+mode[0],n=8)
        for mat,node in added:
            restore_surface(mat);mat.node_tree.nodes.remove(node)
    for state,m in (("stock",None),("baked",None),("flat",flat)):
        baked_on(state!="stock",m)
        shot("reach","beauty-"+state,n=28,linear=False)
    # Mask is actual view-ray visibility: white on target, black on the original occluding hardware and wall.
    # Keep scene position and camera/antialiasing identical. Clear object emissive ambient in this pass.
    black=unlit_material("G26 mask 0",(0,0,0,1));white=unlit_material("G26 mask 1",(1,1,1,1))
    world_saved=scene.world
    w=bpy.data.worlds.new("G26 mask black");w.use_nodes=True
    w.node_tree.nodes.get("Background").inputs["Color"].default_value=(0,0,0,1);scene.world=w
    baked_on(True,white)
    seen=set();undos=[]
    for o in fac.objects:
        if o.data is None or not hasattr(o.data,"materials") or o.data in seen:
            continue
        seen.add(o.data)
        for i,m in enumerate(list(o.data.materials)):
            if o is host and i==1: continue
            undos.append((o.data,i,m));o.data.materials[i]=black
    for view in shots: shot(view,"mask",n=12)
    for d,i,m in undos: d.materials[i]=m
    scene.world=world_saved
    baked_on(False)
    return receipts

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--resolution",default=2048,type=int)
    parser.add_argument("--bake-only",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    assert bpy.app.background and bpy.app.version[:3]==(4,3,2)
    assert args.resolution in {1024,1536,2048,3072}
    out=args.out.resolve()
    for folder in ("visual/maps","evidence","tmp"): (out/folder).mkdir(parents=True,exist_ok=True)
    source=Path(bpy.data.filepath)
    assert digest(source)==EXPECTED_SHA,"Require exact regenerated stock Blender file"
    scene=bpy.context.scene;assert scene.name=="Relay • Contact"
    fac,host,whole,indices=check_stock(scene)
    # Preserve authored facade collection instance and its random. Keep only light nodes in its original world.
    col_inst=next(o for o in scene.objects if o.instance_collection==fac)
    for o in scene.objects:
        if o not in [col_inst] and o.type not in ["LIGHT","CAMERA"]:
            o.hide_render=True
    seed=stock_seed(scene,host,out)
    material=host.data.materials[0].copy();material.name="G26 Verified frozen source evaluator"
    source_material=host.data.materials[0]
    freeze_random(material,seed["source_instance_random"])
    bake_scene=bpy.data.scenes.new("G26 isolated baking scene")
    scene_context(bake_scene)
    donor=make_donor(whole,indices,material,bake_scene)
    pics=bake(bake_scene,material,donor,out,args.resolution)
    uv=paste_uv(whole,indices,donor)
    baked=material_from_maps("Relay05_Stock_Cast_ProceduralBake",pics,uv)
    flat=flat_material(source_material)
    export_scene=bpy.data.scenes.new("G26 deterministic isolated GLB")
    glb=export_piece(export_scene,whole,baked,flat,indices,out)
    # Record what actually changed before the interpretation.
    r={"source_sha256":EXPECTED_SHA,"g14_glb_sha256":G14_ASSET_SHA,"blender":bpy.app.version_string,
       "source_object":HOST,"source_material":MATERIAL,"one_panel_blender_bbox_m":[PANEL_MIN,PANEL_MAX],
       "material_faces_rebound":len(indices),"total_evaluated_faces":len(whole.polygons),
       "target_uv":uv,"resolution_px2":[args.resolution,args.resolution],
       "source_random":seed,"mesh_partner":"G14 StockArchitecture/StockFacade/Facade_004",
       "glb_sha256":glb,"maps":{k:digest(out/"visual"/"maps"/(k+".png")) for k in SHADE_CHANNELS},
       "scope":"One original concrete panel; procedural Base Color, Roughness and tangent-space Normal from the source graph. No new geometry or metallic map; source dielectric scalar."}
    (out/"evidence"/"bake.json").write_text(json.dumps(r,indent=2)+"\n")
    print("G26 bake ready",json.dumps(r,sort_keys=True),flush=True)
    if not args.bake_only:
        r["locked_native_blender_comparisons"]=matched(scene,fac,host,whole,baked,flat,indices,out)
        (out/"evidence"/"bake.json").write_text(json.dumps(r,indent=2)+"\n")
    assert digest(source)==EXPECTED_SHA

if __name__=="__main__":
    main()
