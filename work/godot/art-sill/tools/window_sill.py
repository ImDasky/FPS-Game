"""One authored Relay 05 zinc lower window sill, no source file saves."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
STOCK="4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
LFS="743011fcb08f5f1fdfa29b46cb4f8208c77b4e48cd01fdf02faa5f79de92e526"
BASE="be942a2dde57232413cd92770fc3d3f1032d11c0"
FAC="05 Facade • Tie-hole concrete"
TARGET="05 / Tie-hole concrete.006"
FRAME="05 / Tie-hole concrete.004"
STYLE="Forge / Pickled zinc"
ORIGINAL_LO=(2635,-297.5,1430.5);ORIGINAL_HI=(4435,-250.5,1469.5)
# Exterior is negative Y; physical units mm. Authored folded shape, not a manufacturer dimension.
PROFILE=((-253.5,1469.5),(-257.5,1469.5),(-294.8,1463.0),(-297.5,1460.7),
         (-297.5,1433.0),(-294.9,1430.5),(-291.9,1430.5),(-291.9,1448.5),
         (-287.4,1455.1),(-266.0,1459.5),(-260.5,1459.5),(-260.5,1437.5),(-253.5,1437.5))
# Only hidden rear flange points retreat to clear the 3.5-mm-prouder existing post faces.
FITS=((2635,0),(2689,0),(2690,-3.6),(2790,-3.6),(2791,0),
      (4279,0),(4280,-3.6),(4380,-3.6),(4381,0),(4435,0))
HIDDEN=(0,1,12)
FLAT=((-295.75,1469.5),(-297.5,1469.5),(-297.5,1430.5),(-295.75,1430.5))

def digest(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def bounds(verts):
    pp=[tuple(float(c) for c in v) for v in verts]
    return [[min(v[i] for v in pp) for i in range(3)],[max(v[i] for v in pp) for i in range(3)]]
def fmt_m(v):return [round(x,8) for x in v]
def box_mm(verts):return [[round(1000*x,4) for x in v] for v in bounds(verts)]
def matching_box(test,want):
    return all(abs(test[i][a]-want[i][a])<.003 for i in range(2) for a in range(3))

def connected(mesh):
    byv=[[] for _ in mesh.vertices]
    for e in mesh.edges:
        a,b=e.vertices;byv[a].append(b);byv[b].append(a)
    todo=set(range(len(mesh.vertices)))
    while todo:
        a=min(todo); todo.remove(a);seen={a};q=[a]
        while q:
            for u in byv[q.pop()]:
                if u in todo:
                    todo.remove(u);q.append(u);seen.add(u)
        yield seen

def trim_one(source,chosen):
    reduced=source.copy();bm=bmesh.new()
    bm.from_mesh(reduced);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in sorted(chosen)],context="VERTS")
    bm.to_mesh(reduced);bm.free();reduced.update()
    return reduced

def profile_mesh(name,outline,mats,fit):
    n=len(outline)
    vs=[(x*.001,(y+(offs if j in HIDDEN else 0))*.001,z*.001)
        for x,offs in fit for j,(y,z) in enumerate(outline)]
    faces=[tuple(reversed(range(n))),tuple(range(n*(len(fit)-1),n*len(fit)))]
    for row in range(len(fit)-1):
        for j in range(n):
            edges=(row*n+j,row*n+(j+1)%n)
            faces.append((edges[0],edges[1],edges[1]+n,edges[0]+n))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    assert all(e.is_manifold for e in bm.edges)
    vol=bm.calc_volume(signed=True)
    assert vol>0
    bm.to_mesh(mesh);bm.free();mesh.update()
    for mat in mats:mesh.materials.append(mat)
    return mesh,vol

def canonical(poly):
    v=[tuple(round(x*1e6) for x in p) for p in poly]
    return min(tuple(v[i:]+v[:i]) for i in range(len(v)))
def sig(vals):
    count=sum(vals.values())
    sha=hashlib.sha256(repr(sorted(vals.items())).encode()).hexdigest()
    return [count,sha]

def evaluated_members(target, origin, dep, chosen):
    names={}
    for part in target.objects:
        if part.name not in chosen: continue
        obj=part.evaluated_get(dep)
        assert part.type in {"FONT","MESH"}
        m=obj.to_mesh(preserve_all_data_layers=False,depsgraph=dep)
        assert m is not None
        tr=origin.matrix_world@obj.matrix_world
        faces=[canonical([tr@m.vertices[i].co for i in f.vertices]) for f in m.polygons]
        names[part.name]=Counter(faces)
        obj.to_mesh_clear()
    return names
def within(p,lo,hi):return all(int(round(lo[i]*1000))-2<=p[i]<=int(round(hi[i]*1000))+2 for i in range(3))

def triangle_tree(mesh):
    mesh.calc_loop_triangles()
    return BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],
                                 [t.vertices[:] for t in mesh.loop_triangles],all_triangles=True)
def section_hits(bvh,x,z,far=-.23):
    p=Vector((x,-.33,z));d=Vector((0,1,0));a=[]
    for _ in range(16):
        q,_,_,_=bvh.ray_cast(p,d,far-p.y)
        if q is None:break
        a.append(round(q.y*1000,4))
        p=q+d*.000002
        if p.y>=far:break
    return a

def camera(scene,name,xyz,target,lens):
    ca=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,ca)
    scene.collection.objects.link(ob);ob.location=xyz
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    ca.lens=lens;ca.sensor_width=36;ca.clip_start=.018;ca.clip_end=42
    return ob
def setup_render(scene,w=640,h=416,n=12):
    scene.render.engine="CYCLES"
    c=scene.cycles;c.device="CPU";c.samples=n;c.use_denoising=False;c.use_adaptive_sampling=False;c.seed=44
    c.max_bounces=2;c.use_animated_seed=False
    r=scene.render
    r.threads_mode="FIXED";r.threads=2;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
    r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8"
    r.dither_intensity=0
    scene.view_settings.view_transform="AgX";scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=0;scene.view_settings.gamma=1

def main():
    p=ArgumentParser();p.add_argument("--output",required=True,type=Path);p.add_argument("--finish-only",action="store_true")
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    out=args.output.resolve();assert out.parent==ROOT
    out.mkdir(exist_ok=True)
    pinned=Path(bpy.data.filepath);assert digest(pinned)==STOCK
    assert bpy.app.background and bpy.app.version[:3]==(4,3,2)
    scene=bpy.context.scene
    assert scene.name=="Relay • Contact"
    coll=bpy.data.collections[FAC]
    one=[k for k in scene.objects if k.instance_collection==coll];assert len(one)==1
    origin=one[0];assert not origin.location.length and not coll.instance_offset.length
    host=coll.objects[TARGET];parent=coll.objects[FRAME]
    original_coll={q.name for q in coll.objects}
    raw=host.data;assert len(raw.materials)==1 and raw.materials[0].name==STYLE
    assert len(host.modifiers)==1 and host.modifiers[0].type=="BEVEL" and abs(host.modifiers[0].width-.003)<1e-6
    old_face=[seen for seen in connected(raw) if matching_box(box_mm([raw.vertices[i].co for i in seen]),[ORIGINAL_LO,ORIGINAL_HI])]
    assert len(old_face)==1 and len(old_face[0])==8
    trim=trim_one(raw,old_face[0])
    mat=raw.materials[0]
    good,vol=profile_mesh("G59 · folded sill section / visual only",PROFILE,[mat],FITS)
    bad,bvol=profile_mesh("G59 · flat facing / deliberate failure",FLAT,[mat],[(2635,0),(4435,0)])
    # Appendable detached parts. Reopen the stock reconstruction and run this script to do the actual swap.
    good_object=bpy.data.objects.new("G59 frame return, optional visual only",good)
    bad_object=bpy.data.objects.new("G59 flat witness, do not install",bad)
    good_object["status"]="HOLD; authored zinc section; source restored Relay, not a real-world survey."
    good_object["source_original_object"]=TARGET
    if not args.finish_only:
        bpy.data.libraries.write(str(out/"G59-sill-parts.blend"),{good_object,bad_object},fake_user=True,compress=True)
    coll.objects.link(good_object);coll.objects.link(bad_object)
    unsafed={q:q.hide_render for q in scene.objects}
    def mode(arm):
        host.data=raw if arm=="stock" else trim
        good_object.hide_render=arm!="folded";good_object.hide_viewport=arm!="folded"
        bad_object.hide_render=arm!="flat";bad_object.hide_viewport=arm!="flat"
        bpy.context.view_layer.update()

    mode("stock")
    dep=bpy.context.evaluated_depsgraph_get()
    all_stock=evaluated_members(coll,origin,dep,original_coll)
    donor=bpy.data.meshes.new_from_object(host.evaluated_get(dep),preserve_all_data_layers=False,depsgraph=dep)
    # Verify exactly the original lower right zinc connected island disappeared from the combined batch.
    doomed=Counter({q:c for q,c in all_stock[TARGET].items() if all(within(pt,ORIGINAL_LO,ORIGINAL_HI) for pt in q)})
    assert 6<sum(doomed.values())<sum(all_stock[TARGET].values())
    def guard_rays():
        e=bpy.context.evaluated_depsgraph_get();out=[]
        d=Vector((0,1,0))
        for x in [-.6,-.4,-.2,0,.2,.4,.6]:
            for z in [.15,.48,.85,1.02,1.63,1.95]:
                for flip in [False,True]:
                    a,b=(-9.,3.1) if not flip else (3.1,-9.)
                    h=scene.ray_cast(e,Vector((x,a,z)),(-d if flip else d),distance=abs(b-a))
                    out.append((h[4].original.name,fmt_m(h[1])) if h[0] else None)
        for x in [2.8,3.0,3.21,3.45,3.68,3.9,4.15,4.27]:
            for z in [1.508,1.56,1.67,1.89,2.07,2.22,2.28]:
                h=scene.ray_cast(e,Vector((x,-.99,z)),d,distance=1.25)
                out.append((h[4].original.name,fmt_m(h[1])) if h[0] else None)
        return out
    rays=guard_rays()
    assert rays[:84]==[None]*84
    assert sum(x is not None for x in rays[84:])==56
    mode("folded")
    dep=bpy.context.evaluated_depsgraph_get()
    all_folded=evaluated_members(coll,origin,dep,original_coll)
    assert all(all_stock[id]==all_folded[id] for id in original_coll if id!=TARGET)
    assert all_folded[TARGET]==all_stock[TARGET]-doomed
    assert rays==guard_rays(),"detected real aperture/route change"
    mode("flat")
    assert rays==guard_rays(),"flat control must change the section, not the aperture"
    mode("folded")
    dep=bpy.context.evaluated_depsgraph_get()
    fr=parent.evaluated_get(dep)
    ff=fr.to_mesh(preserve_all_data_layers=False,depsgraph=dep)
    source_frame=triangle_tree(ff)
    orig_tree=triangle_tree(donor);good_tree=triangle_tree(good);flat_tree=triangle_tree(bad)
    rows=[]
    for xx in [2.89,3.535,4.22]:
        samples={}
        for z in [1.432,1.442,1.452,1.465]:
            samples[str(z)]={k:section_hits(t,xx,z) for k,t in {"stock":orig_tree,"folded":good_tree,"flat":flat_tree}.items()}
        checks=samples["1.442"]
        assert len(checks["stock"])==2 and len(checks["folded"])==4 and len(checks["flat"])==2,checks
        pocket=round(checks["folded"][2]-checks["folded"][1],4)
        assert pocket>=30.0
        support=section_hits(source_frame,xx,1.447)
        assert support and abs(support[0]+253.5)<.003
        assert abs(checks["folded"][-1]-support[0])<.003
        assert support[0]-checks["flat"][-1] > 40
        rows.append({"x_m":xx,"z_to_native_ray_y_faces_mm":samples,
                     "folded_void_mm_at_1_442m":pocket,"existing_support_face_y_mm":support[0],
                     "flat_control_gap_to_support_mm":support[0]-checks["flat"][-1]})
    fr.to_mesh_clear()

    baseline_file=ROOT.parent/"scenes"/"relay_slice.tscn"
    assert digest(baseline_file)=="5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27"
    r={"input_rebuilt_stock_sha256":STOCK,"archived_lfs_sha256_not_read":LFS,"source_commit":BASE,
       "stock_body_material":mat.name,"module_source_object":TARGET,"rear_support":FRAME,
       "changed_source_faces_before":sum(doomed.values()),"original_facade_parts_unchanged":len(original_coll)-1,
       "retained_source_signature":sig(all_folded[TARGET]),
       "authored_profile_y_z_mm":PROFILE,"rear_fits_station_x_and_offset_mm":FITS,
       "folded_bbox_mm":box_mm([v.co for v in good.vertices]),
       "folded_closed_volume_m3":vol,"flat_control_closed_volume_m3":bvol,
       "native_sections":rows,"replayed_route_thin_rays_identical_depart_arrive":84,
       "replayed_window_face_rays_identical":56,"opening_preserved":"part stays below z=1.4695; 56 native rays in clear subaperture unchanged against retained glass/jamb",
       "g03_fixture_collision_file_sha256_unchanged":digest(baseline_file),
       "anchor_provenance":"Dimensions of host read back from exact stock reconstruction; section and clearances authored for fictional game; no external survey supplied. Visual overlay only."}
    (out/"geometry.json").write_text(json.dumps(r,indent=2)+"\n")
    print("G59 geometry passed",json.dumps(r,sort_keys=True),flush=True)

    eyes={
      "reach":((3.615,-.950,1.61),(3.539,-.273,1.452),58.0),
      "grazing":((4.21,-.492,1.418),(3.63,-.278,1.445),55.0),
      "eye":((3.08,-1.435,1.64),(3.57,-.126,1.572),31.0),
    }
    cameras={k:camera(scene,"G59 "+k,*v) for k,v in eyes.items()}
    # Actual stock facade and relevant world lights; full-scene geometry proof preceded this render-only cull.
    for o in list(unsafed):
        if o != origin and o.type not in {"LIGHT","CAMERA"}:o.hide_render=True
    original_world=scene.world
    saved_light=[(o,o.hide_render) for o in unsafed if o.type=="LIGHT"]
    neutral=bpy.data.worlds.new("G59 neutral sky");neutral.use_nodes=True
    neutral.node_tree.nodes.get("Background").inputs["Color"].default_value=(.42,.42,.42,1)
    neutral.node_tree.nodes.get("Background").inputs["Strength"].default_value=.40
    sun_d=bpy.data.lights.new("G59 reversed clay key",type="SUN");sun_d.energy=3.2;sun_d.angle=math.radians(3.5)
    sun=bpy.data.objects.new("G59 reversed clay key",sun_d);scene.collection.objects.link(sun)
    clay=bpy.data.materials.new("G59 neutral gray; texture and normal off");clay.use_nodes=True
    pp=clay.node_tree.nodes.get("Principled BSDF")
    pp.inputs["Base Color"].default_value=(.32,.32,.32,1);pp.inputs["Roughness"].default_value=.90
    clips={}
    original_bevel=host.modifiers[0]
    mode("folded")
    dep=bpy.context.evaluated_depsgraph_get()
    fixed=bpy.data.meshes.new_from_object(host.evaluated_get(dep),preserve_all_data_layers=True,depsgraph=dep)
    # Keep the actual original instanced render object/material for its procedural Object Info Random.
    # Use the measured evaluated retained island geometry; do not bevel the authored folded profile again.
    coords_a=[tuple(v.co) for v in fixed.vertices];new_index=len(coords_a)
    coords_b=[tuple(v.co) for v in good.vertices]
    faces_a=[tuple(t.vertices) for t in fixed.polygons]
    faces_b=[tuple(new_index+v for v in t.vertices) for t in good.polygons]
    combined=bpy.data.meshes.new("G59 in-place source graph geometry")
    combined.from_pydata(coords_a+coords_b,[],faces_a+faces_b);combined.update()
    combined.materials.append(mat)
    for src,t in zip(list(fixed.polygons)+list(good.polygons),combined.polygons):
        t.use_smooth=src.use_smooth
    combined.normals_split_custom_set([n.vector for n in fixed.corner_normals]+[n.vector for n in good.corner_normals])
    want=all_folded[TARGET]+Counter(canonical([good.vertices[v].co for v in x.vertices]) for x in good.polygons)
    got=Counter(canonical([combined.vertices[v].co for v in x.vertices]) for x in combined.polygons)
    assert want==got
    r["in_place_finish_same_object_same_graph"]=True
    r["in_place_finish_geometry_signature"]=sig(got)
    for arm in ([] if args.finish_only else ["stock","flat","folded"]):
        mode(arm)
        for angle,position,view in [
          ("left",(1.45,-1.12,2.77),"reach"),
          ("right",(5.63,-1.12,2.77),"reach"),
          ("raking",(5.99,-.648,1.914),"grazing"),
        ]:
            for o,_ in saved_light:o.hide_render=True
            sun.hide_render=False;sun.location=position
            sun.rotation_euler=(Vector((3.539,-.273,1.452))-sun.location).to_track_quat("-Z","Y").to_euler()
            scene.world=neutral
            scene.view_layers[0].material_override=clay
            scene.camera=cameras[view];setup_render(scene)
            fname=f"{angle}-clay-{arm}.png";scene.render.filepath=str(out/fname)
            bpy.ops.render.render(write_still=True,scene=scene.name)
            clips[fname]=digest(out/fname);print("G59 frame",fname,clips[fname],flush=True)
    for arm in ["stock","folded"]:
        mode(arm)
        if arm=="folded":
            host.data=combined;original_bevel.show_render=False;original_bevel.show_viewport=False
            good_object.hide_render=True;good_object.hide_viewport=True
        for o,original in saved_light:o.hide_render=original
        sun.hide_render=True;scene.world=original_world
        scene.view_layers[0].material_override=None
        for view in ("eye","reach"):
            scene.camera=cameras[view];setup_render(scene,w=704,h=460,n=16)
            fname=f"{view}-finish-{arm}.png";scene.render.filepath=str(out/fname)
            bpy.ops.render.render(write_still=True,scene=scene.name)
            clips[fname]=digest(out/fname);print("G59 frame",fname,clips[fname],flush=True)
    original_bevel.show_render=True;original_bevel.show_viewport=True
    mode("stock")
    assert digest(pinned)==STOCK and digest(baseline_file)==r["g03_fixture_collision_file_sha256_unchanged"]
    r["camera_m_target_lens"]=eyes;r["frame_sha256"]=clips;r["preview_render_engine"]="Blender 4.3.2 Cycles CPU 2 threads; clay override replaces textures and normal maps."
    if not args.finish_only:r["detached_part_asset_sha256"]=digest(out/"G59-sill-parts.blend")
    (out/"geometry.json").write_text(json.dumps(r,indent=2)+"\n")
if __name__=="__main__":main()
