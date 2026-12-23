"""One optional, mechanically-seated visual-only graded-gravel strip on original Relay exterior ground."""
import hashlib,json,math,random,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
D=Path(sys.argv[sys.argv.index("--")+1]).resolve()
P=json.loads((HERE/"profile-apron.json").read_text())
def need(v,m):
    if not v:raise ValueError(m)
def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
source=Path(bpy.data.filepath)
need(bpy.app.version[:3]==(4,3,2) and sha(source)==P["source_scene_sha256"],"Source native pin drifted.")
S=bpy.context.scene
need(S.name==P["scene"],"Wrong scene.")
I=S.objects[P["stock_instance"]]
R=I.instance_collection.objects[P["receiver_mesh"]]
T=S.objects["05 Terrain • Fell"].instance_collection.objects["05 / Fell"]
A=S.objects["05 Approach • Drain steps"].instance_collection.objects["05 / Drain steps"]
U=S.objects["Relay / Wheel track and seed heads"].instance_collection.objects["rut • study"]
need((R.data.name,len(R.data.vertices),len(R.data.polygons))==(P["receiver_data"],127368,253310) and not R.modifiers,"Receiver identity or evaluation changed.")
def mesh_sig(o):
    pos=np.empty(len(o.data.vertices)*3,dtype="<f4");o.data.vertices.foreach_get("co",pos)
    loop=np.empty(len(o.data.loops),dtype="<i4");o.data.loops.foreach_get("vertex_index",loop)
    n=np.empty(len(o.data.polygons),dtype="<i4");o.data.polygons.foreach_get("loop_total",n)
    h=hashlib.sha256();h.update(pos.tobytes());h.update(loop.tobytes());h.update(n.tobytes())
    return {"mesh":o.data.name,"vertices":len(o.data.vertices),"polys":len(o.data.polygons),"topology_positions_sha256":h.hexdigest(),
            "materials":[m.name for m in o.data.materials]}
locks={o.name:mesh_sig(o) for o in (R,T,A,U)}
tr=I.matrix_world@R.matrix_world
tt=S.objects["05 Terrain • Fell"].matrix_world@T.matrix_world
def bvh(o,transform):
    return BVHTree.FromPolygons([transform@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons],all_triangles=False)
rc=bvh(R,tr);floor=rc
def cast(tree,x,y):
    v,n,i,d=tree.ray_cast((float(x),float(y),.60),(0,0,-1),2)
    return (float(v.z),tuple(n),int(i)) if v is not None else None
def support(x,y,cautious=True):
    a=cast(rc,x,y);b=cast(floor,x,y)
    if a is None or b is None or (cautious and a[0]<b[0]-.0015):return None
    return a
limits=P["probe_bbox_xy_m"]; (x0,y0),(x1,y1)=limits
field=[]
for y in np.linspace(y0,y1,37):
  for x in np.linspace(x0,x1,12):
    v=support(x,y)
    if v:field.append((float(x),float(y),v[0],v[2]))
need(len(field)>=110,"Insufficient original topside shoulder, no synthetic surface will be introduced.")
D.mkdir(parents=True,exist_ok=False)
(D/"source-survey.json").write_text(json.dumps({"stock_source":locks,"receiver_instance_matrix":[list(v) for v in tr],"available_samples":field},indent=2,sort_keys=True)+"\n")
r=random.Random(P["seed"])
V=[];F=[];Mi=[];W=[];Q=[];Mflat=[];stones=[];hull=[]
primary,gray,dust=0,1,2
def form(x,y,c,item,full,d,z0,gx,gy):
    # Both negative and positive use identical exposed footprint. Actual bevels/tops draw their own shadows.
    xl,yl,ang,k=item
    def xy(a,rad):
        u=math.cos(a)*(xl/2)*rad;v=math.sin(a)*(yl/2)*rad
        return (x+math.cos(ang)*u-math.sin(ang)*v,y+math.sin(ang)*u+math.cos(ang)*v)
    radii=[r.uniform(.82,1.10) for j in range(k)]
    angles=[math.tau*j/k+r.uniform(-.115,.115) for j in range(k)]
    height=d;embed=P["physical_dimensions_m"]["requested_base_burial"]
    staged=[]
    for level in range(3):
        for j,a in enumerate(angles):
            sc=(.76,1,.72+r.uniform(-.05,.08))[level]*radii[j]
            px,py=xy(a,sc)
            if not (x0<=px<=x1 and y0<=py<=y1):return None
            hit=support(px,py)
            if hit is None:return None
            b=hit[0]
            plane=z0+gx*(px-x)+gy*(py-y)
            pz=b-embed if level==0 else max(b+height*.15,plane+height*((.19,.0,.77)[level] if level==2 else .20)+r.uniform(-.06,.07)*height)
            if level==2:pz=max(b+height*.6,pz)
            if level>0 and pz-b>P["max_protrusion_m"]:return None
            staged.append((px,py,pz,b,hit[2]))
    apex=(x+r.uniform(-.07,.07)*xl,y+r.uniform(-.07,.07)*yl,z0+height,z0,-1)
    hb=support(apex[0],apex[1])
    if hb is None or apex[2]-hb[0]<.003 or apex[2]-hb[0]>P["max_protrusion_m"]:return None
    apex=(*apex[:3],hb[0],hb[2])
    staged.append(apex)
    i=len(V)
    V.extend([(a,b,c) for a,b,c,_,_ in staged])
    # Base, sides and shallow bevel: continuous closed shells, no collided objects or envelopes.
    for j in range(1,k-1):
        F.append((i,i+j+1,i+j));Mi.append(dust)
    for a in (0,1):
        b=a+1
        for j in range(k):
            q=(j+1)%k
            F.extend([(i+a*k+j,i+a*k+q,i+b*k+q),(i+a*k+j,i+b*k+q,i+b*k+j)])
            se=primary if a==0 else c
            Mi.extend([se,se])
    for j in range(k):
        q=(j+1)%k;F.append((i+2*k+j,i+2*k+q,i+3*k));Mi.append(c)
    # Deliberate no-depth negative: identical XY footprint uses a tiny offset on the exact source mesh,
    # never a flat patch that would erase the original terrain shape.
    w=len(W)
    for a,b,_,s,_ in staged[k:2*k]:W.append((a,b,s+.0006))
    W.append((apex[0],apex[1],apex[3]+.0006))
    for j in range(k):Q.append((w+j,w+(j+1)%k,w+k));Mflat.append(c)
    return {"world_xy_m":[x,y],"ground_z_m":z0,"sizes_author_mm":[round(xl*1e3,2),round(yl*1e3,2),round(height*1e3,2)],
            "radius_max_m":max(math.hypot(a-x,b-y) for a,b,_,_,_ in staged),"support_polygon":staged[-1][-1],
            "buried_base_depth_mm":1000*min(b-c for _,_,c,b,_ in staged[:k]),
            "peak_above_ground_mm":1000*max(c-b for _,_,c,b,_ in staged),"triangles":6*k-2,"dominant_material":c}
for tick in range(2000):
    if len(stones)>=P["target_stones"]:break
    t=r.random()
    # Displacement mainly along rut direction, with broad two clump envelope rather than dots on a grid.
    y=y0+.026+t*(y1-y0-.052)
    x=x0+.008+(x1-x0-.018)*(r.random()**1.53)
    if r.random() > .40+.58*(.5+.5*math.sin(t*math.tau*1.31-.55)):continue
    gp=support(x,y)
    if not gp:continue
    f=(x-x0)/(x1-x0)
    long=np.clip(r.lognormvariate(math.log(.026),.38)*(.96-.22*f),.013,.056)
    width=long*r.uniform(.42,.77)
    height=np.clip(long*r.uniform(.20,.38),.0044,.0188)
    if any((x-bx)**2+(y-by)**2 < (.51*long+bw+.0025)**2 for bx,by,bw in hull):continue
    gxg1=support(x+.004,y);gxg0=support(x-.004,y)
    gyg1=support(x,y+.004);gyg0=support(x,y-.004)
    if not all(z is not None for z in (gxg1,gxg0,gyg1,gyg0)):continue
    gx=(gxg1[0]-gxg0[0])/.008;gy=(gyg1[0]-gyg0[0])/.008
    if abs(gx)>.78 or abs(gy)>.68:continue
    # Most long axes follow the road and rake slightly down the actual shoulders.
    angle=math.pi/2+r.triangular(-.72,.81,.16)
    c=(primary if r.random()<.64 else gray)
    if (st:=form(x,y,c,(long,width,angle,r.choice([5,6,7])),True,height,gp[0],gx,gy)) is not None:
        stones.append(st);hull.append((x,y,st["radius_max_m"]))
need(len(stones)>=P["minimum_stones"] and P["stone_triangles_budget"]>=len(F)>len(Q) and len(F)==len(Mi),"Feature strip incomplete or above complexity budget.")
def coat(name,c,r0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
    p=m.node_tree.nodes.get("Principled BSDF")
    for slot,v in {"Base Color":(*c,1),"Roughness":r0,"Metallic":0.0,"IOR":1.50}.items():p.inputs[slot].default_value=v
    return m
materials=[coat("G77 / Talus shale face",(.097,.091,.078),.77),
           coat("G77 / Chipped mineral face",(.147,.135,.110),.70),
           coat("G77 / Humic mineral bedding",(.079,.067,.052),.88)]
def mesh(name,v,f,mt):
    d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
    for m in materials:d.materials.append(m)
    for p,m in zip(d.polygons,mt):p.material_index=m;p.use_smooth=False
    o=bpy.data.objects.new(name,d);S.collection.objects.link(o)
    return o
kit=mesh("G77 South apron grit • visual only",V,F,Mi)
fail=mesh("G77 flat pigment control DO NOT SHIP",W,Q,Mflat)
for o in bpy.context.selected_objects:o.select_set(False)
kit.select_set(True);bpy.context.view_layer.objects.active=kit
out=D/"relay05_g77_apron_grit.glb"
bpy.ops.export_scene.gltf(filepath=str(out),export_format="GLB",use_selection=True,export_yup=True,
                          export_cameras=False,export_lights=False,export_animations=False,export_extras=False)
fail.hide_render=True
S.render.engine="CYCLES";S.render.threads_mode="FIXED";S.render.threads=2
need(locks=={o.name:mesh_sig(o) for o in (R,T,A,U)},"Protected terrain/plate/rut/source material not identical.")
arr=np.asarray(V)
source_geom_sha=hashlib.sha256(np.asarray(V,dtype="<f4").tobytes()+np.asarray(F,dtype="<i4").tobytes()).hexdigest()
report={"scope":"Actual original Relay run-out shoulder plus optional rooted geometric stone kit. No physical walking profile, collision mesh, navigation or unrelated scene changes.",
        "source_blend_sha256":sha(source),"profile_sha256":sha(HERE/"profile-apron.json"),"locked_hosts":locks,"seating_source_matrix":[list(v) for v in tr],
        "asset_sha256":sha(out),"display_collision_nodes":0,"asset_meters":[arr.min(0).tolist(),arr.max(0).tolist()],
        "world_vertices_source_sha256":source_geom_sha,"source_blender_axis":"X,Y,Z with Z up in metres. glTF/Godot X,Z,-Y; no recenter.",
        "art_margin_to_outermost_walk_slab_m":float(arr.min(0)[0]-P["protect_walk_slab_max_x_m"]),"asset_triangles":len(F),"asset_preexport_vertices":len(V),
        "flat_negative_triangles":len(Q),"flat_negative_standoff_mm":.6,"original_surface_mutation":"none",
        "materials":[{"name":m.name,"linear_rgb":list(m.diffuse_color)[:3],"roughness":m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value,"type":"nonmetal dry"} for m in materials],
        "population":stones}
(D/"kit.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
(D/"geometry.json").write_text(json.dumps({"positions_xyz":V,"triangles":F,"faces_material":Mi},separators=(",",":"))+"\n")
print("G77 KIT",json.dumps({k:v for k,v in report.items() if k!="population"}),flush=True)
# Save only this detached native Blender review copy; the original source data/visual objects are unchanged.
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/"review.blend"),compress=True)
