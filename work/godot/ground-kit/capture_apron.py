"""Actual matched Blender frames from the detached G77 file. Keeps true stock ground geometry in every state."""
import hashlib,json,math,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=Path(bpy.data.filepath).resolve().parent
O=Path(sys.argv[sys.argv.index("--")+1]).resolve()
O.mkdir(parents=True,exist_ok=False)
M=json.loads((D/"kit.json").read_text())
def hs(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
need(bpy.app.version[:3]==(4,3,2) and hs(D/"relay05_g77_apron_grit.glb")==M["asset_sha256"],"Changed review kit/Blender.")
S=bpy.context.scene
I=S.objects["05 Terrain • Fell"]
K=S.objects["G77 South apron grit • visual only"]
F=S.objects["G77 flat pigment control DO NOT SHIP"]
C=Vector(tuple(np.mean([(x,y,q["ground_z_m"]) for q in M["population"] for x,y in [q["world_xy_m"]]],axis=0)))
E=float(S.objects["Standing"].location.z)
# Only relevant original ground, original grasses/roots, and exact context within 2 m are visible in this study.
fixed={I,S.objects["05 Approach • Drain steps"],S.objects["05 Terrain • Fell"]}
for a in S.objects:
    if a in (K,F):continue
    near=a.instance_collection is not None and math.hypot(a.location.x-C.x,a.location.y-C.y)<1.66 and a.name.startswith(("05 Shrub","05 Groundcover","05 Accent","05 Rock"))
    a.hide_render=a not in fixed and not near
    if not a.type in ("LIGHT","CAMERA"):a.hide_viewport=a.hide_render
context_geometries=[a.name for a in S.objects if not a.hide_render and a not in (K,F)]
def cam(label,xyz,lens,target):
    c=bpy.data.objects.new(label,bpy.data.cameras.new(label));S.collection.objects.link(c)
    c.location=xyz;c.rotation_euler=(Vector(target)-c.location).to_track_quat("-Z","Y").to_euler()
    c.data.lens=lens;c.data.sensor_fit="HORIZONTAL";c.data.sensor_width=36;c.data.clip_start=.025;c.data.clip_end=72
    return c
K.hide_render=True;F.hide_render=True;K.hide_viewport=True;F.hide_viewport=True
ss=S.render;ss.resolution_x=560;ss.resolution_y=360;ss.resolution_percentage=100
def registered_camera(label,mode,lens):
    c=cam(label,(C.x+.8,C.y-.2,E),lens,C)
    obs=[];v0=[]
    for stone in M["population"]:
        x,y=stone["world_xy_m"]
        z=stone["ground_z_m"]+min(stone["peak_above_ground_mm"]*.00078,.017)
        v0.append(Vector((x,y,z)))
    radii=(.33,.58,.81,1.07) if mode=="eye" else (.72,.81,.90,1.03)
    angle_elevations=(0.0,) if mode=="eye" else (14.5,16.5,18.0)
    nsteps=16 if mode=="eye" else 32
    for er in radii:
        for k,glance in [(i,g) for i in range(nsteps) for g in angle_elevations]:
            ang=math.tau*(k+.123)/nsteps
            wh=(C.x+math.cos(ang)*er,C.y+math.sin(ang)*er,E if mode=="eye" else C.z+math.tan(math.radians(glance))*er)
            c.location=wh;c.rotation_euler=(C-c.location).to_track_quat("-Z","Y").to_euler()
            bpy.context.view_layer.update()
            dep=bpy.context.evaluated_depsgraph_get()
            clear=0;framed=0;blocking={}
            for q in v0:
                uv=world_to_camera_view(S,c,q)
                if not (uv.z>0 and .02<uv.x<.98 and .02<uv.y<.98):continue
                framed+=1
                v=q-c.location
                hit,_,_,_,o,_=S.ray_cast(dep,c.location,v.normalized(),distance=max(.001,v.length-.003))
                if not hit:clear+=1
                else:blocking[o.name]=blocking.get(o.name,0)+1
            obs.append({"xyz":wh,"framed":framed,"clear":clear,"stock_obstructions":blocking})
    ranked=sorted(obs,key=lambda o:(o["clear"],o["framed"]),reverse=True)
    chosen=ranked[0]
    print("G77_CAMERA_CANDIDATES",mode,ranked[:4],flush=True)
    need(chosen["clear"]>=28 and chosen["framed"]==len(v0),"No sufficiently visible existing ground for matched "+mode+" view.")
    c.location=chosen["xyz"];c.rotation_euler=(C-c.location).to_track_quat("-Z","Y").to_euler()
    bpy.context.view_layer.update()
    return c,{"chosen":chosen,"evaluated":len(ranked),"first_failed_camera":"Preserved in captures; direct view was foliage-obscured."}
c0,oc0=registered_camera("G77 player eye 1.63 m","eye",53.0)
c1,oc1=registered_camera("G77 terrain-skimming view","graze",38.0)
ss=S.render;ss.engine="CYCLES";ss.threads_mode="FIXED";ss.threads=2;ss.use_persistent_data=True
ss.resolution_x=560;ss.resolution_y=360;ss.resolution_percentage=100
S.cycles.device="CPU";S.cycles.samples=13;S.cycles.seed=7705;S.cycles.use_animated_seed=False
S.cycles.max_bounces=3;S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=False
ss.image_settings.file_format="PNG";ss.image_settings.color_mode="RGB";ss.image_settings.color_depth="8";ss.dither_intensity=0
S.view_settings.view_transform="AgX";S.view_settings.look="None";S.view_settings.exposure=-.18
W=bpy.data.worlds.new("G77 neutral sky fill");W.use_nodes=True;wb=W.node_tree.nodes.get("Background")
wb.inputs[0].default_value=(.55,.63,.72,1);wb.inputs[1].default_value=.51;S.world=W
sun=bpy.data.lights.new("G77 shallow 15-degree sun","SUN");sun.energy=2.6;sun.angle=math.radians(4.5);sun.color=(1,.885,.742)
L=bpy.data.objects.new(sun.name,sun);S.collection.objects.link(L)
e=math.radians(15);az=.26
d=Vector((-math.cos(e)*math.cos(az),math.cos(e)*math.sin(az),-math.sin(e)));L.rotation_euler=d.to_track_quat("-Z","Y").to_euler()
K.pass_index=77;F.pass_index=77
ly=S.view_layers[0];ly.use_pass_object_index=True
S.use_nodes=True
nt=S.node_tree;nt.nodes.clear()
pr=nt.nodes.new("CompositorNodeRLayers");co=nt.nodes.new("CompositorNodeComposite");nt.links.new(pr.outputs["Image"],co.inputs[0])
fo=nt.nodes.new("CompositorNodeOutputFile");fo.format.file_format="OPEN_EXR";fo.format.color_depth="32";fo.format.color_mode="RGB"
fo.file_slots[0].path="id_";nt.links.new(pr.outputs["IndexOB"],fo.inputs[0])
cl=bpy.data.materials.new("G77 neutral clay");cl.use_nodes=True;p=cl.node_tree.nodes.get("Principled BSDF")
p.inputs["Base Color"].default_value=(.35,.35,.35,1);p.inputs["Roughness"].default_value=.79
shots={}
rig={"scope":"Actual native Blender diagnostic of the source exterior receiver, source visible overlay and ground art. Not a Godot display or release.",
     "scene_sha256":hs(Path(bpy.data.filepath)),"glb_sha256":M["asset_sha256"],
     "authored_height_anchor":"Standing", "added_art_guard":M["world_vertices_source_sha256"],"lighting_degrees":15,
     "sun_direction":list(d),"native_renderer":"Blender 4.3.2 Cycles CPU; 2 threads; 560×360, fixed seed 7705, 13 spp, extra clay 12 spp",
     "color":"AgX, exposure −.18 stops, none additional contrast; fixed same values in all arms",
     "source_context_visible":context_geometries,"camera":{},"strict_stock_visibility":{"eye":oc0,"graze":oc1},"shots":shots}
for view,cam0 in [("eye",c0),("graze",c1)]:
    S.camera=cam0
    bpy.context.view_layer.update()
    ndcs=[world_to_camera_view(S,cam0,Vector((*p["world_xy_m"],p["ground_z_m"]))) for p in M["population"]]
    framed=sum(0<q.x<1 and 0<q.y<1 and q.z>0 for q in ndcs)
    need(framed==len(ndcs),"Unexpected clip of candidate footprints: "+view+" "+str(framed))
    rig["camera"][view]={"xyz_m":list(cam0.location),"rotation":list(cam0.rotation_euler),"focal_mm":cam0.data.lens,
                         "all_stone_centers_in_frustum":framed}
    for arm in ("stock","flat-HOLD","candidate"):
        K.hide_render=arm!="candidate";F.hide_render=arm!="flat-HOLD"
        K.hide_viewport=K.hide_render;F.hide_viewport=F.hide_render
        ly.material_override=None
        folder=O/(view+"-"+arm);folder.mkdir()
        fo.base_path=str(folder);ss.filepath=str(folder/"capture.png")
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True,scene=S.name)
        shots[folder.name]={f.name:hs(f) for f in folder.iterdir() if f.is_file()}
        (O/"progress.json").write_text(json.dumps(rig,indent=2,sort_keys=True)+"\n")
        print("G77_CAPTURE",folder.name,shots[folder.name]["capture.png"],flush=True)
S.camera=c1;ly.material_override=cl;S.cycles.samples=12
for arm in ("flat-HOLD","candidate"):
    K.hide_render=arm!="candidate";F.hide_render=arm!="flat-HOLD"
    K.hide_viewport=K.hide_render;F.hide_viewport=F.hide_render
    folder=O/("clay-"+arm);folder.mkdir()
    fo.base_path=str(folder);ss.filepath=str(folder/"capture.png")
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True,scene=S.name)
    shots[folder.name]={f.name:hs(f) for f in folder.iterdir() if f.is_file()}
    print("G77_CAPTURE",folder.name,shots[folder.name]["capture.png"],flush=True)
(O/"render.json").write_text(json.dumps(rig,indent=2,sort_keys=True)+"\n")
