"""G75 one existing Relay south-window stile; static visual candidate, no source edit."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh_ops import bbox_test, prepare_mesh, correct_normals, box, subset, union_visual, polys
from stock_helpers import digest, box_mm, matching_box, connected, evaluated_members, triangle_tree, section_hits, camera, setup_render, fmt_m

ROOT=Path(__file__).resolve().parents[1]
SPEC=ROOT/"tools/section-spec.json";FROZEN="49014ad504c3d95bfb0732111327a4bc0e858e99647542de3852179bd0c2fa70"
PIN="4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
COMMIT="be942a2dde57232413cd92770fc3d3f1032d11c0"
G03="5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27"
FAC="05 Facade • Tie-hole concrete";HOST="05 / Tie-hole concrete.004"
MAT="Forge / Graphite"
VIEW={
 "eye":((4.064,-1.355,1.550),(4.306,-.209,1.670),31.0),
 "reach":((4.197,-.740,1.550),(4.299,-.227,1.684),48.0),
 "graze":((4.057,-.701,1.603),(4.304,-.214,1.676),54.0),
}

def extrusion(name,profile,z0,z1):
    n=len(profile)
    v=[(x*.001,y*.001,z*.001) for z in (z0,z1) for x,y in profile]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    f += [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    mesh=prepare_mesh(name,v,f)
    return mesh,correct_normals(mesh)

def read_rays(s):
    dep=bpy.context.evaluated_depsgraph_get()
    grid=[1.512,1.56,1.64,1.701,1.80,1.873,2.01,2.16,2.22,2.28]
    clear=[2.80,2.98,3.17,3.41,3.63,3.87,4.07,4.26,4.277]
    edge_samples=[4.242,4.253,4.260,4.265,4.273,4.278,4.281,4.284,4.288,4.296,4.305]
    definitions={
      "route":[((x,a,z),(x,b,z)) for x in [-.6,-.4,-.2,0,.2,.4,.6] for z in [.15,.48,.85,1.02,1.63,1.95]
               for a,b in [(-9,3.1),(3.1,-9)]],
      "aperture_straight":[((x,-1.35,z),(x,.25,z)) for x in clear for z in grid],
      # Cast toward the protected rear glazing plane from left and right, not only head-on.
      "aperture_diagonal":[((x+s*.29,-1.04,z+j*.10),(x,-.035,z)) for x in [2.9,3.30,3.71,4.101,4.160,4.192]
                           for z in grid for s in [-1,1] for j in [-1,0,1]],
      "edge_type":[((x+s*.28,-1.04,z),(x,-.033,z)) for x in edge_samples for z in grid for s in [-1,0,1]],
      "kept_fastener":[((x,-.85,z),(x,.13,z)) for x in [4.322,4.330,4.340] for z in [1.577,1.791,2.005,2.219]],
    }
    out={}
    for k,rays in definitions.items():
        out[k]=[]
        for a,b in rays:
            v=Vector(b)-Vector(a);h=s.ray_cast(dep,Vector(a),v.normalized(),distance=v.length)
            record=(h[4].original.name,fmt_m(h[1])) if h[0] else None
            out[k].append(record)
    return out

def split_intervals(mm):
    assert len(mm)%2==0,mm
    return list(zip(mm[::2],mm[1::2]))

def overlap(a,b):
    return sum(max(0,min(q,s)-max(p,r)) for p,q in a for r,s in b)

def yy(b,x,z,far=.16):return section_hits(b,x,z,far=far)

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=Path);p.add_argument("--proof-only",action="store_true")
    opts=p.parse_args(sys.argv[sys.argv.index("--")+1:]);out=opts.out.resolve();assert out.parent==ROOT
    assert digest(SPEC)==FROZEN
    spec=json.loads(SPEC.read_text());lo,hi=spec["stock_bounds_mm"]
    cutlo,cuthi=spec["cut_bounds_mm"];z0,z1=spec["cap_z_mm"]
    src=Path(bpy.data.filepath);c_file=ROOT.parent/"scenes"/"relay_slice.tscn"
    assert digest(src)==PIN and digest(c_file)==G03 and bpy.app.version[:3]==(4,3,2)
    s=bpy.context.scene;assert s.name=="Relay • Contact"
    coll=bpy.data.collections[FAC];source_inst,=[o for o in s.objects if o.instance_collection==coll]
    assert not source_inst.location.length and not coll.instance_offset.length
    ob=coll.objects[HOST];base=ob.data;mat=base.materials[0];assert len(base.materials)==1 and mat.name==MAT
    bev=ob.modifiers[0];assert bev.type=="BEVEL" and bev.segments==2 and abs(bev.width-.006)<1e-6
    assert len([j for j in connected(base) if matching_box(box_mm([base.vertices[i].co for i in j]),[lo,hi])])==1
    initial_rays=read_rays(s)
    assert initial_rays["route"]==[None]*84 and all(initial_rays["aperture_straight"]) and all(initial_rays["kept_fastener"])
    original_names={o.name for o in coll.objects}
    dep=bpy.context.evaluated_depsgraph_get()
    original_sig=evaluated_members(coll,source_inst,dep,original_names)
    m=bpy.data.meshes.new_from_object(ob.evaluated_get(dep),preserve_all_data_layers=True,depsgraph=dep)
    tagged={f.index for f in m.polygons if bbox_test([m.vertices[j].co for j in f.vertices],lo,hi)}
    old=subset("G75 isolated original stock carrier",m, sorted(tagged))
    keep=subset("G75 untouched exact host siblings",m,[f.index for f in m.polygons if f.index not in tagged])
    assert polys(old)+polys(keep)==polys(m)
    step=bpy.data.scenes.new("G75 local only construction")
    bpy.context.window.scene=step
    ro=bpy.data.objects.new("G75 stock receiver",old)
    co=bpy.data.objects.new("G75 one section tool",box("G75 minimal inboard cut",cutlo,cuthi))
    for p in [ro,co]:step.collection.objects.link(p)
    mod=ro.modifiers.new("G75 bounded sectional subtraction",type="BOOLEAN")
    mod.operation="DIFFERENCE";mod.solver="EXACT";mod.object=co
    bpy.context.view_layer.update();dp=bpy.context.evaluated_depsgraph_get()
    carrier=bpy.data.meshes.new_from_object(ro.evaluated_get(dp),preserve_all_data_layers=True,depsgraph=dp)
    vol={"carrier":correct_normals(carrier)}
    assert matching_box(box_mm([v.co for v in carrier.vertices]),(lo,hi))
    parts=[]
    for name,profile in spec["profiles_xy_mm"].items():
        p,v=extrusion(name,profile,z0,z1)
        assert bbox_test([q.co for q in p.vertices],lo,hi)
        parts.append(p);vol[name]=v
    assert len(parts)==2
    combined=union_visual("G75 preserve source identity for actual finished appearance",(keep,carrier,*parts),mat)
    assert polys(combined)==polys(keep)+polys(carrier)+sum((polys(p) for p in parts),Counter())
    bpy.context.window.scene=s
    def mode(arm):
        ob.data=base if arm=="stock" else combined
        bev.show_render=arm=="stock";bev.show_viewport=arm=="stock"
        bpy.context.view_layer.update()
    mode("nested")
    new_sig=evaluated_members(coll,source_inst,bpy.context.evaluated_depsgraph_get(),original_names)
    assert all(new_sig[q]==original_sig[q] for q in new_sig if q!=HOST)
    assert new_sig[HOST]==polys(combined)
    final_rays=read_rays(s)
    exact_features={}
    for k in ["route","aperture_straight","aperture_diagonal","kept_fastener"]:
        assert final_rays[k]==initial_rays[k],(k,sum(a!=b for a,b in zip(initial_rays[k],final_rays[k])))
        exact_features[k]=len(initial_rays[k])
    typ=lambda h:("miss" if h is None else "pane" if h[0].endswith(".009") else "occluder")
    edge_a=list(map(typ,initial_rays["edge_type"]));edge_b=list(map(typ,final_rays["edge_type"]))
    assert edge_a==edge_b,["near stop classification differences",sum(a!=b for a,b in zip(edge_a,edge_b))]
    # Closed volumes and positive native cross-sectional overlap at measured interfaces.
    t={n:triangle_tree(p) for n,p in (("old",old),("base",carrier),("jacket",parts[0]),("liner",parts[1]),("rails",keep))}
    sections=[]
    for z in (1.520,1.577,1.675,1.830,1.998,2.175,2.275):
        ext={n:yy(v,4.322,z) for n,v in t.items() if n in ("old","base")}
        assert ext["old"]==ext["base"] and abs(ext["old"][0]+257)<.003
        top={}
        for n,x in (("preserved",4.322),("step",4.299),("joint",4.2895),("daylight",4.284)):
            top[n]={k:yy(v,x,z) for k,v in t.items() if k!="rails"}
        support={}
        for label,a,b,x,expected in (
                ("outer folded flange behind stock face","jacket","base",4.309,3.5),
                ("inner toe behind recessed carrier","liner","base",4.286,3.0),
                ("backed liner interlock inside the return","liner","jacket",4.2895,4.9)):
            j=split_intervals(yy(t[a],x,z));k=split_intervals(yy(t[b],x,z))
            n=overlap(j,k)
            assert n>=expected-.01,(label,z,j,k,n)
            support[label]={"sample_x_mm":x*1000,"parts":[j,k],"overlap_mm":round(n,4)}
        assert abs(top["step"]["jacket"][0]+251)<.003
        assert abs(top["daylight"]["liner"][0]+231)<.003
        # Moving the same inner section outside creates no contact with the carrier.
        floating_station_x=4.286
        before=split_intervals(yy(t["liner"],floating_station_x,z));rear=split_intervals(yy(t["base"],floating_station_x,z))
        apart=overlap([(p-8,q-8) for p,q in before],rear)
        assert apart==0.0 and overlap(before,rear)>2.9
        sections.append({"z_m":z,"sections_y_mm":top,"positive_interfaces":support,"floating_8mm_earlier_contact_mm":apart})
    term={}
    for label,z in (("in_sill",1.501),("in_head",2.295)):
        term[label]={}
        for name,x in (("jacket",4.299),("liner",4.288)):
            a=split_intervals(yy(t[name],x,z));b=split_intervals(yy(t["rails"],x,z))
            found=overlap(a,b)
            assert found>=2,(label,name,z,a,b)
            term[label][name]={"z_m":z,"x_m":x,"overlap_y_mm":round(found,4),"part_and_original_rail_sections_y_mm":[a,b]}
    saved_objects=set()
    for name,p in (("G75 Game-only existing carrier section replacement",carrier),
                    ("G75 Game-only folded graphite casing",parts[0]),
                    ("G75 Game-only nested aperture liner",parts[1])):
        q=p.copy();q.materials.append(mat);r=bpy.data.objects.new(name,q);saved_objects.add(r)
        r["use"]="One original opening's visual-only replacement. No body, seals, glazing specification or default installation."
    lib=out/"G75-window-only.blend"
    bpy.data.libraries.write(str(lib),saved_objects,fake_user=True,compress=True)
    proof={
      "state":"geometric candidate, HOLD pending visual; no native Godot frame or integration",
      "provenance":{"rebuilt_relay_blend_sha256":PIN,"source_commit":COMMIT,"authored_frozen_section_sha256":FROZEN,
                    "reference_ledger":"../reference-ledger.md","original_godot_collision_sha256":G03},
      "held_out_stock":{ "all_other_facade_parts_untouched":len(original_names)-1, "untouched_host_faces":len(keep.polygons),
                         "unchanged_world_ray_counts":exact_features,
                         "edge_aperture_type_rays_no_hit_class_change":len(edge_a),
                         "edge_aperture_type_tallies":dict(Counter(edge_a)),
                         "edge_first_hit_geometry_changes":sum(a!=b for a,b in zip(initial_rays["edge_type"],final_rays["edge_type"])),
                         "preserve_original_named_material_on_original_render_host":MAT},
      "replacement":{"stock_faces":len(old.polygons),"carrier_faces":len(carrier.polygons),
                     "additions":{"jacket_faces":len(parts[0].polygons),"liner_faces":len(parts[1].polygons)},
                     "volumes_m3":vol,"sampled_sections":sections,"head_and_sill_termination":term, "blend_sha256":digest(lib)},
      "cameras_world_m_lens_mm":VIEW,
      "film_note":"Cycles CPU; no denoise; clay override prevents all texture, roughness and normal maps; camera generation and 18 spp match registered G70 control."
    }
    report=out/"native-section-proof.json"
    report.write_text(json.dumps(proof,indent=2)+"\n")
    print("G75_NATIVE_GEOMETRY",json.dumps({"exact_rays":exact_features,"edge_class":dict(Counter(edge_a)),"termination":term},sort_keys=True),flush=True)
    if opts.proof_only:return
    hide_original={q:q.hide_render for q in s.objects}
    for q in hide_original:
        if q!=source_inst and q.type not in {"LIGHT","CAMERA"}:q.hide_render=True
    lights={q:h for q,h in hide_original.items() if q.type=="LIGHT"}
    sky_orig=s.world
    cams={k:camera(s,"G75 "+k,*settings) for k,settings in VIEW.items()}
    sky=bpy.data.worlds.new("G75 matched flat neutral sky");sky.use_nodes=True
    sky.node_tree.nodes.get("Background").inputs["Color"].default_value=(.36,.36,.36,1)
    sky.node_tree.nodes.get("Background").inputs["Strength"].default_value=.38
    key=bpy.data.lights.new("G75 matched clay key",type="SUN");key.energy=3.8;key.angle=math.radians(4)
    light=bpy.data.objects.new("G75 matched clay key",key);s.collection.objects.link(light)
    clay=bpy.data.materials.new("G75 neutral clay without maps");clay.use_nodes=True
    prim=clay.node_tree.nodes.get("Principled BSDF")
    prim.inputs["Base Color"].default_value=(.32,.32,.32,1);prim.inputs["Roughness"].default_value=.90
    frames={}
    def render(name,view,w,h,samples):
        s.camera=cams[view];setup_render(s,w,h,samples)
        s.render.filepath=str(out/name);bpy.ops.render.render(write_still=True,scene=s.name)
        frames[name]=digest(out/name);print("G75_FRAME",name,frames[name],flush=True)
    for view,label,pos in [("reach","left",(2.35,-1.080,2.66)),("reach","right",(6.248,-1.080,2.66)),
                           ("graze","raking",(6.208,-.540,2.11))]:
        for q in lights:q.hide_render=True
        light.hide_render=False;light.location=pos
        light.rotation_euler=(Vector((4.299,-.241,1.678))-light.location).to_track_quat("-Z","Y").to_euler()
        s.world=sky;s.view_layers[0].material_override=clay
        render(f"{label}-clay-nested.png",view,640,416,10)
    for arm,views in (("nested",("eye","reach","graze")),("stock",("eye","reach","graze"))):
        mode(arm)
        for q,h in lights.items():q.hide_render=h
        light.hide_render=True;s.world=sky_orig;s.view_layers[0].material_override=None
        for view in views:render(f"{view}-finish-{arm}.png",view,704,460,18)
    assert digest(src)==PIN and digest(c_file)==G03
    proof["frame_sha256"]=frames
    g70=ROOT.parent/"g70"/"evidence"
    names=("eye-finish-stock.png","eye-finish-recessed.png","left-clay-stock.png","right-clay-stock.png",
           "raking-clay-stock.png","left-clay-recessed.png","right-clay-recessed.png","raking-clay-recessed.png")
    proof["registered_g70_actual_comparator_sha256"]={n:digest(g70/n) for n in names}
    report.write_text(json.dumps(proof,indent=2)+"\n")

if __name__=="__main__":main()
