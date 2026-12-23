"""Controlled Cycles reach test using actual Relay rebuilt asset, not a gameplay/rendering claim."""
import argparse
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sys.dont_write_bytecode=True

AP=argparse.ArgumentParser(description=__doc__)
for n in ("stock","candidate","off","out"):AP.add_argument(n,type=Path)
AP.add_argument("--probe",action="store_true")
A=AP.parse_args(sys.argv[sys.argv.index("--")+1:])
A.stock,A.candidate,A.off,A.out=(p.resolve() for p in (A.stock,A.candidate,A.off,A.out))
A.out.mkdir(parents=True,exist_ok=True)
G62=Path(__file__).resolve().parents[1]/"g62"
s=importlib.util.spec_from_file_location("g62_render",G62/"render_matched.py")
G=importlib.util.module_from_spec(s);s.loader.exec_module(G)
P=Path(bpy.data.filepath)
G.need(G.sha(P)==G.STOCK_SHA and bpy.app.version[:3]==(4,3,2),"Exact source/Blender mismatch.")
G.need(G.sha(A.stock/"relay_cast_panel.glb")==G.G26_SHA,"G26 changed.")
G.need(G.sha(A.candidate/"relay_cast_panel_g62.glb")=="39c8d1fcf75f32eb0e30fdf68ed93219c150eac554de68ab9e14384ca1a61177","G62 changed.")
SC=bpy.context.scene
G.need(SC.name=="Relay • Contact","Room and camera must come from correct scene.")
F=bpy.data.collections["05 Facade • Tie-hole concrete"]
S=bpy.data.collections["05 Shell • Bunker slab"]
original=F.objects["05 / Tie-hole concrete.001"]
G.need(not original.hide_render,"Unexpected source wall already hidden.")
keep=[o for o in SC.objects if o.instance_collection in {F,S}]
G.need(len(keep)==2,"Exact facade and shell each need one authored instance.")
lights=[o for o in SC.objects if o.type=="LIGHT" and "Work light" in o.name]
for o in SC.objects:
    if o.type not in {"LIGHT","CAMERA"} and o not in keep:
        o.hide_viewport=True;o.hide_render=True
    elif o.type=="LIGHT" and o not in lights:
        o.hide_render=True
original.hide_render=True
original.hide_viewport=True
before={o.as_pointer() for o in bpy.data.objects}
bpy.ops.import_scene.gltf(filepath=str(A.stock/"relay_cast_panel.glb"))
news=[o for o in bpy.data.objects if o.as_pointer() not in before]
target,=[o for o in news if o.name.startswith("CastPanelVisualG26") and o.type=="MESH"]
bpy.context.window.scene=SC
world=target.matrix_world.copy();target.parent=None;target.matrix_world=world
if not SC.collection.objects.get(target.name): SC.collection.objects.link(target)
for c in list(target.users_collection):
    if c!=SC.collection:c.objects.unlink(target)
for o in news:
    if o!=target:o.hide_render=True;o.hide_viewport=True
target.hide_set(False);target.hide_viewport=False;target.hide_render=False
bpy.context.view_layer.update()
idx,=[i for i,m in enumerate(target.data.materials) if m and m.name.startswith(G.NAME)]
locked=G.mesh_hash(target)
standing=SC.objects["Standing"]; inside=SC.objects["05 Inside"]
height=float(standing.location.z)
G.need(abs(height-1.63)<.0001 and inside.type=="CAMERA","Wrong authored camera gate.")
E=G.camera(SC);E.name="G66 locked player-height reach";E.data.lens=43
ax=(2.598,-.1115,1.555)
def eye(x,y):
    E.location=(x,y,height); G.aim(E,ax);bpy.context.view_layer.update()

def rr(cam,p):
    d=p-cam.location
    deps=bpy.context.evaluated_depsgraph_get()
    yes,loc,no,poly,obj,w=SC.ray_cast(deps,cam.location,d.normalized(),distance=d.length+.015)
    if not yes:return "none",None
    return ("target" if obj.original==target else obj.name),loc

probe_points=[Vector((x,-.1115,z)) for x in np.arange(2.544,2.63,.008) for z in np.arange(1.325,1.768,.012)]
probe={}
for x in (2.68,2.74,2.8,2.86,2.92,2.98,3.04):
    for y in (-.62,-.73,-.81):
        eye(x,y);d=(Vector(ax)-E.location).length
        if not .53 <= d <= .84:continue
        clear=[]
        for p in probe_points:
            uv=world_to_camera_view(SC,E,p)
            hit,loc=rr(E,p)
            if hit=="target" and min(uv.x,uv.y)>.04 and max(uv.x,uv.y)<.96 and abs(loc.y-p.y)<.004:
                clear.append(tuple(float(v) for v in loc))
        zone=lambda lo,hi:sum(lo<z<=hi for _,_,z in clear)
        probe[(x,y)]=dict(aim_distance_m=d,clear_points=len(clear),upper_source_clear=zone(1.69,1.769),
                           film_clear=zone(1.57,1.69),tail_clear=zone(1.32,1.57),
                           visible_vertical_span_m=max((p[2] for p in clear),default=0)-min((p[2] for p in clear),default=0))
def score(q):
    _,m=q
    return (min(m["upper_source_clear"],m["film_clear"])*2+m["tail_clear"],m["clear_points"],-abs(m["aim_distance_m"]-.66))
xy,stat=max(probe.items(),key=score);eye(*xy)
G.need(stat["film_clear"]>20 and stat["tail_clear"]>20 and stat["visible_vertical_span_m"]>.22,"Hardware occludes this weather hypothesis from all bounded options.")
proof={"source_scene_sha256":G.sha(P),"g26_sha256":G.G26_SHA,"source_shaded_objects":[o.name for o in keep],"authored_z_from_camera":standing.name,
       "authored_indoor_camera":inside.name,"material_mesh_hash":locked,"camera":{"xyz":list(E.location),"target":ax,"lens_mm":float(E.data.lens),"probe":stat},
       "all_camera_choices":[dict(x=x,y=y,**v) for (x,y),v in sorted(probe.items())],"chosen_without_finished_images":True}
(A.out/"geometry-camera.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
print("G66 CAMERA",json.dumps(proof["camera"]),flush=True)
if A.probe:sys.exit(0)

G.configure(SC);SC.render.resolution_x=512;SC.render.resolution_y=320
SC.render.use_persistent_data=True
SC.cycles.samples=34;SC.cycles.max_bounces=4
SC.cycles.seed=341
SC.view_settings.look="AgX - Medium High Contrast"
SC.view_settings.exposure=-.38
w=bpy.data.worlds.new("G66 calibrated-as-diagnostic neutral fill"); w.use_nodes=True
w.node_tree.nodes.get("Background").inputs[0].default_value=(.50,.55,.60,1)
w.node_tree.nodes.get("Background").inputs[1].default_value=.42
SC.world=w
# Exactly one exterior diagnostic directional source, 15 degrees to the wall plane; no additional indoor lights.
direction=Vector((math.cos(math.radians(15)),math.sin(math.radians(15)),-.19)).normalized()
lampdata=bpy.data.lights.new("G66 glazing-shy grazing key","SUN")
lampdata.energy=3.1;lampdata.angle=.08;lampdata.color=(1,.912,.794)
lamp=bpy.data.objects.new(lampdata.name,lampdata);SC.collection.objects.link(lamp)
lamp.rotation_euler=direction.to_track_quat("-Z","Y").to_euler()
# Keep original stock work-light transforms/intensity if present; do not add a fictitious indoor reflector.
layer=SC.view_layers[0]
layer.use_pass_glossy_direct=True;layer.use_pass_glossy_indirect=True;layer.use_pass_glossy_color=True
layer.use_pass_diffuse_indirect=True;layer.use_pass_diffuse_color=True
SC.use_nodes=True;ts=SC.node_tree;ts.nodes.clear()
rl=ts.nodes.new("CompositorNodeRLayers")
co=ts.nodes.new("CompositorNodeComposite");ts.links.new(rl.outputs["Image"],co.inputs["Image"])
fo=ts.nodes.new("CompositorNodeOutputFile");fo.format.file_format="OPEN_EXR";fo.format.color_depth="32";fo.format.color_mode="RGB"
fo.file_slots.clear()
passes=[("gloss_direct","GlossDir"),("gloss_indirect","GlossInd"),("gloss_color","GlossCol"),("diffuse_indirect","DiffInd"),("diffuse_color","DiffCol")]
for label,port in passes:
    fo.file_slots.new(label);ts.links.new(rl.outputs[port],fo.inputs[label])
uv=target.data.uv_layers.active.name
arms={k:G.pbr(k,p/"basecolor.png",p/"roughness.png",p/"normal.png",uv) for k,p in [("dry",A.stock/"maps"),("candidate",A.candidate/"maps"),("source-off",A.off)]}
off=json.loads((A.off/"off.json").read_text())
G.need(off["exact_after_laws"] and all(G.sha(A.off/(x+".png"))==G.sha(A.stock/"maps"/(x+".png")) for x in ("basecolor","roughness","normal")),"Source-off did not independently reduce to stock.")
def masks(cam,mode):
    deps=bpy.context.evaluated_depsgraph_get()
    rr=SC.render
    h,w=rr.resolution_y,rr.resolution_x
    frame=np.asarray([tuple(q) for q in cam.data.view_frame(scene=SC)])
    w0,w1=float(frame[:,0].min()),float(frame[:,0].max())
    h0,h1=float(frame[:,1].min()),float(frame[:,1].max())
    zz=float(frame[0,2]);r=cam.matrix_world.to_quaternion();t=cam.matrix_world.translation
    panel=np.zeros((h,w),bool);core=panel.copy();trail=panel.copy();dry=panel.copy();solid=panel.copy();back=panel.copy()
    for yy in range(h):
        py=h1-(yy+.5)*(h1-h0)/h
        for xx in range(w):
            px=w0+(xx+.5)*(w1-w0)/w
            hit,p,n,f,o,_=SC.ray_cast(deps,t,r@Vector((px,py,zz)).normalized(),distance=60.0)
            if not hit: continue
            solid[yy,xx]=True
            if o.original!=target:continue
            panel[yy,xx]=True
            x,y,z=p
            if y>-.104 or n.y>-.62:
                back[yy,xx]=True;continue
            core[yy,xx]=2.574<=x<=2.612 and 1.57<=z<=1.738
            trail[yy,xx]=2.552<=x<=2.628 and 1.335<=z<=1.762
            dry[yy,xx]=(x<2.505 or x>2.662 or z<1.295)
    np.savez_compressed(A.out/(mode+"-masks.npz"),panel=panel,core=core,trail=trail,dry=dry,solid=solid,back=back)
    return {k:int(v.sum()) for k,v in (("panel",panel),("core",core),("trail",trail),("dry",dry),("solid",solid),("back",back))}
outputs={}
for mode,cam,states in [("reach",E,("dry","candidate","source-off")),("inside",inside,("dry","candidate"))]:
    SC.camera=cam
    bpy.context.view_layer.update()
    proof[mode+"_camera"]={"name":cam.name,"generation":mode,"xyz":list(cam.matrix_world.translation),"rotation":list(cam.matrix_world.to_quaternion()),
                           "focal_mm":float(cam.data.lens),"mask_pixel_counts":masks(cam,mode)}
    for k in states:
        target.data.materials[idx]=arms[k]
        bpy.context.view_layer.update()
        G.need(G.mesh_hash(target)==locked,"Geometry/UV/native normal moved.")
        prefix=mode+"-"+k;d=A.out/prefix;d.mkdir(exist_ok=False)
        SC.render.filepath=str(d/"capture.png");fo.base_path=str(d)
        for slot,(label,_) in zip(fo.file_slots,passes):slot.path=label+"_"
        bpy.ops.render.render(write_still=True,scene=SC.name)
        choices=sorted(p for p in d.iterdir() if p.is_file())
        outputs[prefix]={p.name:G.sha(p) for p in choices}
        print("G66_ARM",prefix,outputs[prefix],flush=True)
proof.update(source_off_exact=off,captures=outputs,sun_direction=list(direction),
             sun_angle_to_wall_plane_degrees=math.degrees(math.asin(float(direction.y))),sun_energy=lampdata.energy,
             retained_indoor_lights=[o.name for o in lights],renderer="Blender Cycles 4.3.2 CPU, 2 threads, 34 samples, 512x320, fixed seed 341, no denoise",
             exposure_stops=SC.view_settings.exposure,same_geometry_uv_normal_sha256_all_captures=locked,
             scope="Only stock Relay facade/shell assets shown and original documented standing camera height. Other map systems omitted and no stock colors altered except the fixed G62 selected panel. This is a matched Blender diagnostic, not a Godot frame.")
(A.out/"render-evidence.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
