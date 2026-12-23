"""MAP001 A-WALL-002; original closed painted service concrete bay."""
import argparse,collections,hashlib,itertools,json,math,sys
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
import dcc as D
P=Path(__file__).resolve().parent
W,H,T=4.,4.,.25
PIN="7f17b303c12e2b319c91a6e74ad64fbc86f64877"
K=D.J(P/"CONCRETE040-INTAKE-USED.json")
S=K["material_dependencies"]
AUX=S["LowFrequencyPhysicalOnly"];D.must(D.H(P/"Maps"/AUX["file"])==AUX["sha256"],"wrong source height")
HEIGHT=np.load(P/"Maps"/AUX["file"])
assert HEIGHT.shape==(256,256)
BUDGETS=(57800,17200)
INSET=(1.068,2.411,1.191,2.479)
TIES=((.588,.864), (2.617,.874), (3.405,.921),
      (.610,2.846), (2.573,2.912), (3.423,2.879))
DAY=2.765
LOW=.374
INNER_MARGIN=.1925
NEAR="A-WALL-002-Near.glb"
FAR="A-WALL-002-Far.glb"
EDIT="A-WALL-002-Editable.blend"
ROOTS=("A_WALL_002_Near","A_WALL_002_Far")
PARTS=("A-WALL-002 | Closed Painted Cast","A-WALL-002 | Closed Painted Cast LOD1")
MAT_NAMES={"paint":"map001_a002_service_painted_concrete_m01",
           "cast":"map001_a002_reveal_cast_concrete_m01",
           "plinth":"map001_a002_grade_and_joint_concrete_m01"}
MAT={};IM={}
BASE="Neutral painted modern utility bay. Solely fictional asset; no engineering use."
def blend(k):
    a=min(1.,max(0.,float(k)))
    return a*a*(3.-2.*a)
def phase(x):
    # 1.40m vendor tile over the visible primary field. Only the explicit
    # late mating strip blends +.20m phase until the 4m bay is 3 repeats.
    return x+.2*blend((x-3.51)/.355)
def locked(x):
    return blend((min(x,W-x)-.175)/.143)
def terrain(x,z):
    # Vendor photo-derived broad correlation kept real in the sheet.
    u=(phase(x)/1.4)%1.*256
    v=(1.-z/1.4)%1.*256
    a,b=int(u),int(v);s=u-a;t=v-b
    return float((1.-t)*((1.-s)*HEIGHT[b%256,a%256]+s*HEIGHT[b%256,(a+1)%256])+
                 t*((1.-s)*HEIGHT[(b+1)%256,a%256]+s*HEIGHT[(b+1)%256,(a+1)%256]))
def gate():
    return (INSET[0],INSET[1],INSET[2],INSET[3])
def d_panel(x,z):
    a,b,c,d=INSET
    # An actual one-corner loss of cast material. Adjacent edges disagree
    # on purpose, rather than all having the same factory bevel.
    dent=.0087*blend(1.-math.hypot((x-a)/.071,(z-c)/.082))
    face=min(x-a,b-x,z-c,d-z)
    return face+dent
def d_day(x,z):
    x0=DAY+.00177*math.sin(6.10*z)+.00132*math.sin(17.2*z+.7)
    return abs(x-x0)
def bowl(x,z,near):
    d=0.;k0=False
    for i,(X,Z) in enumerate(TIES):
        dx=x-X;dz=z-Z
        r=math.hypot(dx,dz)
        if r>.035:continue
        a=math.atan2(dz,dx)
        ed=(.0204+.00155*math.sin(a*3.+i*.5)+.00235*math.cos(a*5.-i*.83))
        if not near:ed=.0222
        t=max(0.,min(1.,1.-r/ed))
        q=.0138*blend(t)+.0037*max(0.,1.-r/(ed*.39))
        chip=.0042*blend(1.-math.hypot((dx-.010*(1 if i%2 else -1))/.014,(dz+.006)/.011))
        d=max(d,q+(chip if near else 0.))
        k0|=t>.37
    return d,k0
def front(x,z,near=True):
    # y = inward coordinate; never project beyond front or wall bounds.
    f=min(x,W-x)
    edge=.0045+.0128*blend(f/.162)
    lift=blend((LOW-z)/.196)
    # Put the same quiet cast-face profile and waterboard in both outer bands.
    daybed=.00921*blend(1.-abs(z-LOW)/.0216)
    scale=locked(x)
    v=edge-.0058*lift+daybed
    if near:
        v+=scale*(terrain(x,z)*.92+.0015*math.sin(x*4.55+z*2.82)*math.sin(z*3.1-x*1.07))
    else:
        v+=scale*.00116*math.sin(x*4.55+z*2.82)*math.sin(z*3.1-x*1.07)
    dp=d_panel(x,z)
    # 51mm real recess, asymmetric shoulder, supported wall behind every ray.
    if dp>0.:
        v+=.0059*blend(dp/.0128)+.0396*blend((dp-.0128)/.0307)+.0107*blend((dp-.042)/.025)
        if near:
            v+=.00195*blend(dp/.08)*math.sin((x-1.14)*4.4+z*2.)*math.sin(z*5.2)
    dj=d_day(x,z)
    v+=.0116*blend(1.-dj/.0272)+.00434*blend(1.-dj/.01055)
    # Lower right spall and settled dryer drip are structural local rough zones.
    if near:
        for ax,bx,rx,rz,amp in ((1.103,1.218,.074,.081,.0115),(2.769,.395,.061,.048,.0087),
                                  (1.631,.357,.077,.029,.0051),(3.584,.406,.110,.036,.0073)):
            v+=amp*blend(1.-math.hypot((x-ax)/rx,(z-bx)/rz))
    hd,is_bowl=bowl(x,z,near)
    v+=hd
    tag="cast" if ((.005<dp<.067) or is_bowl) else("plinth" if z<LOW-.008 or dj<.0081 else "paint")
    if .0<dp<.077 and near and math.hypot((x-INSET[0])/.09,(z-INSET[2])/.1)<.87:tag="cast"
    return max(0.,v),tag
def back(z):
    a=.25
    for k,d in ((.376,.0049),(1.404,.0042),(2.714,.0038)):
        a-=d*blend(1.-abs(z-k)/.023)
    return a
def uniq(seq):
    t=set(round(max(0.,min(4.,float(x))),6)for x in seq)
    # Merge near-coincident posts deterministically; tiny strips hurt tangent
    # conditioning without changing a credible concrete shape.
    arr=[]
    for x in sorted(t):
        if not arr or x-arr[-1]>.0015:arr.append(x)
    assert arr[0]==0. and arr[-1] in (4.,3.999)
    arr[0]=0.;arr[-1]=4.;return arr
def grids(near):
    l=[0.,.020,.043,.072,.105,.139,.175,.1925,.215]
    x=l+[4.-q for q in l]+list(np.arange(.218,3.785,.054 if near else .161))
    z=[0.,.038,.075,.110,3.94,3.972,4.]+list(np.arange(.144,3.926,.058))
    for k in INSET[:2]:
        x+=list(k+np.array((-.060,-.026,-.009,0.,.016,.033,.052,.071))*(1 if k==INSET[0]else -1))
    for k in INSET[2:]:
        z+=list(k+np.array((-.060,-.027,-.011,0.,.015,.033,.051,.070))*(1 if k==INSET[2]else -1))
    x += [DAY+i for i in (-.041,-.027,-.018,-.009,-.004,0,.004,.009,.017,.027,.047)]
    for k in (LOW,.376,1.404,2.714):
        z+=[k+j for j in (-.027,-.018,-.008,0.,.008,.018,.028)]
    for X,Z in TIES:
        x += [X+i for i in ((-.024,-.017,-.011,-.006,0,.006,.011,.017,.024)if near else(-.022,0,.022))]
        z += [Z+i for i in (-.024,-.017,-.011,-.006,0,.006,.011,.017,.024)]
    return uniq(x),uniq(z)
def load_materials():
    def get(name,colour=False):
        record=S[name]
        if name not in IM:
            path=P/"Maps"/record["file"];D.must(D.H(path)==record["sha256"],"image pin "+name)
            a=bpy.data.images.load(str(path));a.colorspace_settings.name="sRGB"if colour else "Non-Color"
            a.pack();a.filepath="//Maps/"+path.name;a.packed_files[0].filepath=a.filepath
            IM[name]=a
        return IM[name]
    def links(tag,color,rough,normal_strength):
        m=bpy.data.materials.new(MAT_NAMES[tag]);m.use_nodes=True;m["stable_material_id"]=m.name
        N=m.node_tree.nodes;L=m.node_tree.links;Pbr=N.get("Principled BSDF")
        Pbr.inputs["Metallic"].default_value=0.;Pbr.inputs["Specular IOR Level"].default_value=.34
        for i,(k,f,label) in enumerate(((color,"Base Color","Original or derived real cast diffuse"),(rough,"Roughness","Independent micro roughness"),
                        ("NormalGL","Normal","Original local grain residual"),("AO","occlusion","Photographed source ambient occlusion"))):
            t=N.new("ShaderNodeTexImage");t.image=get(k,f=="Base Color");t.label=label;t.location=(-685,290-i*190)
            if f=="Normal":
                n=N.new("ShaderNodeNormalMap");n.location=(-364,-110);n.inputs["Strength"].default_value=normal_strength
                L.new(t.outputs["Color"],n.inputs["Color"]);L.new(n.outputs["Normal"],Pbr.inputs["Normal"])
            elif f=="occlusion":
                for label1 in ("glTF Material Output",):
                    gr=bpy.data.node_groups.get(label1)
                    if gr is None:
                        gr=bpy.data.node_groups.new(label1,"ShaderNodeTree")
                        gr.interface.new_socket(name="Occlusion",in_out="INPUT",socket_type="NodeSocketFloat")
                    nd=N.new("ShaderNodeGroup");nd.node_tree=gr;nd.location=(-340,-380)
                    L.new(t.outputs["Color"],nd.inputs["Occlusion"])
            else:L.new(t.outputs["Color"],Pbr.inputs[f])
        return m
    MAT.update({"paint":links("paint","ServicePaint","ServicePaintRoughness",.62),
                "cast":links("cast","BaseColor","Roughness",.66),
                "plinth":links("plinth","SeatedRawPlinth","Roughness",.68)})
def section(near,coll,root,flat=False):
    X,Z=grids(near)
    nx,nz=len(X),len(Z)
    V=[];F=[];parts=[];roles=[]
    def add(indices,kind,axis):
        F.append(tuple(indices));parts.append(kind);roles.append(axis)
    for z in Z:
        for x in X:
            y,_=front(x,z,near)
            V.append((x,.0129 if flat else y,z))
    fx=lambda i,k:i+k*nx
    for k in range(nz-1):
        for i in range(nx-1):
            x0,x1=X[i:i+2];z0,z1=Z[k:k+2]
            _,tag=front((x0+x1)*.5,(z0+z1)*.5,near)
            add((fx(i,k),fx(i+1,k),fx(i+1,k+1),fx(i,k+1)),tag,"front")
    if not flat:
        rx=(0.,.084,.175,.306,.67,1.26,1.81,2.44,3.16,3.694,3.825,3.916,4.)
        qr=len(V)
        re=lambda i,k:qr+i+k*len(rx)
        for z in Z:
            for x in rx:V.append((x,back(z),z))
        for k in range(nz-1):
            for i in range(len(rx)-1):
                add((re(i,k+1),re(i+1,k+1),re(i+1,k),re(i,k)),"cast","back")
        for i in range(nz-1):
            add((fx(0,i),fx(0,i+1),re(0,i+1),re(0,i)),"cast","side")
            l,s=nx-1,len(rx)-1
            add((re(s,i),re(s,i+1),fx(l,i+1),fx(l,i)),"cast","side")
        for k in (0,nz-1):
            z0=[fx(i,k)for i in range(nx)]+[re(i,k)for i in reversed(range(len(rx)))]
            if k==0:z0=list(reversed(z0))
            add(z0,"cast","cap")
    s=MAT["paint"]
    key="A-WALL-002 | Flat false control"if flat else PARTS[0 if near else 1]
    m=bpy.data.meshes.new(key+" individually editable surfaces");m.from_pydata(V,[],F);m.update(calc_edges=True)
    D.must(not m.validate(clean_customdata=False),"native mesh required correction")
    ob=bpy.data.objects.new(key,m);coll.objects.link(ob);ob.parent=root
    keys=("paint","cast","plinth")
    for q in keys:m.materials.append(MAT[q])
    uv=m.uv_layers.new(name="v1 Meter sampled datum | 1.4m donor tile")
    E=collections.defaultdict(list)
    for p in m.polygons:
        p.material_index=keys.index(parts[p.index]);axis=roles[p.index];p.use_smooth=axis not in ("side","cap")
        for a in p.loop_indices:
            x,y,z=m.vertices[m.loops[a].vertex_index].co
            if axis=="side":i,j=y,z
            elif axis=="cap":i,j=phase(x),-y
            else:i,j=phase(x),z
            uv.data[a].uv=(.077+i/1.4,.109+j/1.4)
        for e in p.edge_keys:E[e].append(p.index)
    for e in m.edges:
        q=E[e.key]
        e.use_edge_sharp=len(q)!=2 or m.polygons[q[0]].normal.dot(m.polygons[q[1]].normal)<.575
    if not flat:D.must(set(len(v)for v in E.values())=={2},"closed whole wall needed")
    m.calc_loop_triangles()
    ob["metres_grid"]="4 x 4 service bay, left foot datum; actual ring/closed rear"
    return ob,{"front_x_grid":len(X),"front_z_grid":len(Z),"diameter_closed":not flat}
def fixture(scene):
    g=[]
    for n in ("Near editable complete cast","Far same snap edited mesh","Neutral comparison rig excluded"):
        a=bpy.data.collections.new(n);scene.collection.children.link(a);g.append(a)
    roots=[]
    for c,k in zip(g,ROOTS):
        e=bpy.data.objects.new(k,None);c.objects.link(e);e.empty_display_type="PLAIN_AXES";e.empty_display_size=.22
        e["axis_local_metres"]="lower-left grade; authored +X span +Y into wall +Z up"
        roots.append(e)
    return g,roots
def tree(o,shift=0.):
    m=o.data;m.calc_loop_triangles()
    return BVHTree.FromPolygons([(q.co.x+shift,q.co.y,q.co.z)for q in m.vertices],
                               [tuple(p.vertices)for p in m.loop_triangles],all_triangles=True)
def y(T,x,z,d=.45):
    q,_,_,_=T.ray_cast(Vector((x,-.185,z)),Vector((0.,1.,0.)),d)
    return None if q is None else float(q.y)
def prove(a,b,flat):
    A,E,F=map(tree,(a,b,flat));M=tree(a,4.);N=tree(b,4.);bad=tree(a,4.020)
    bay=[];seam=[];ties=[];joins=[];caps=[]
    for x,z in itertools.product((1.21,1.525,1.913,2.23,2.35),(1.36,1.66,1.985,2.31)):
        n0=y(A,x,z);n1=y(E,x,z);base=y(A,.944,z);neg=y(F,x,z)
        D.must(n0 and n1 and base and neg and .045<n0-base<.072 and abs(n1-n0)<.007 and abs(neg-y(F,.944,z))<.000025,
               f"blind physical panel depth or false control {x,z,n0,n1,base,neg}")
        bay.append([x,z,n0,n1,base,neg])
    for z in (.532,.988,1.241,1.674,2.314,2.619,3.067,3.463,3.688):
        X=DAY+.00177*math.sin(6.10*z)+.00132*math.sin(17.2*z+.7)
        n0=y(A,X,z);n1=y(A,X-.06,z);w0=y(E,X,z)
        D.must(n0 and n1 and w0 and .010<n0-n1<.029,
               f"real continuous inward construction joint {z,X,n0,n1,w0}")
        seam.append([X,z,n0,n1,w0])
    for X,Z in TIES:
        a0=y(A,X,Z);b0=y(A,X+.029,Z);c0=y(A,X,Z+.033)
        D.must(a0 and b0 and c0 and .010<a0-min(b0,c0)<.034 and a0<.070,"hole/dimple not physically supported")
        ties.append([X,Z,a0,b0,c0])
    for z,d,order in itertools.product((.147,.292,.369,.412,.648,.872,1.067,1.556,1.916,2.422,2.669,3.007,3.608,3.949),
                     (.004,.013,.039,.076,.113,.151),("NearLeftFarRight","FarLeftNearRight")):
        U,V=(A,N)if order=="NearLeftFarRight"else (E,M)
        l0,r0=y(U,4.-d,z),y(V,4.+d,z)
        # Compare each mixed neighbour to matched true near; plane edges
        # themselves identical (UV authored side caps are internal to join).
        a0,b0=y(A,4.-d,z),y(M,4.+d,z)
        D.must(l0 and r0 and a0 and b0 and max(abs(l0-a0),abs(r0-b0),abs(l0-r0))<.000026,
               f"mixed native-facing canonical end mismatch {z,d,l0,r0,a0,b0}")
        D.must(y(bad,4.011,z) is None and y(A,4.011,z) is None,"wrong lateral join test invalid")
        joins.append([order,z,d,l0,r0])
    for x,g in itertools.product((.047,.23,.93,1.47,1.93,2.56,2.886,3.55,3.956),(.041,.092,.149,.205,.24)):
        p,_,_,_=A.ray_cast(Vector((x,g,-.05)),Vector((0,0,1)),.14)
        q,_,_,_=A.ray_cast(Vector((x,g,4.08)),Vector((0,0,-1)),.14)
        D.must(p and q and abs(p.z)<.000020 and abs(q.z-4.)<.000020,"actual continuous footing or header missing")
        caps.append([x,g,float(p.z),float(q.z)])
    return {"panel_physical_rays":bay,"measured_inward_day_seam":seam,"true_blind_form_ties":ties,
      "mated_mixed_orders_facing_rays":joins,"actual_flat_header_grade_rays":caps,"intentional_20mm_offset_probes_should_be_open":len(joins),
      "footing_not_a_walkable_production_scene":True}
def export(root,inst,outname):
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True); inst.hide_set(False);inst.select_set(True)
    bpy.context.view_layer.objects.active=root
    res=bpy.ops.export_scene.gltf(filepath=str(outname),export_format="GLB",use_selection=True,
            export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True,export_materials="EXPORT",
            export_animations=False,export_lights=False,export_cameras=False,export_extras=True)
    D.must(res=={"FINISHED"},"portable missing")
def render(s,A,B,F,X,out,draft=False,select=()):
    M=D.sm("One matte grey; no texture or map-based normals",(.462,.462,.462),.807)
    prop=D.sm("Scale diagnostic",(.176,.167,.151),.81)
    grd=D.sm("Neutral yard schematic",(.188,.183,.165),.85)
    c=bpy.data.collections.new("Excluded visual reviewer");s.collection.children.link(c)
    def box(name,p,dim,m):
        bpy.ops.mesh.primitive_cube_add(size=1.,location=p);o=bpy.context.object;o.name=name;o.scale=dim;o.data.materials.append(m)
        for g in list(o.users_collection):g.objects.unlink(o)
        c.objects.link(o);return o
    box("Auxiliary flat ground not a gameplay asset",(4.,.01,-.054),(32.,32.,.108),grd)
    marker=[box("1.70m detached stature marker",(4.276,-.225,.85),(.048,.044,1.70),prop)]
    for i in range(6):
        marker.append(box("Detached scale tick", (4.256,-.259,.20+i*.26),(.108,.030,.029),prop))
    m=A.copy();m.data=A.data;m.name="Excluded correctly snapped A2 neighbor";c.objects.link(m)
    m.parent=None
    def aim(o,p,t):
        o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler()
    CAM={
     "eye":((4.309,-5.126,1.55),(2.013,.012,1.866),35.5),
     "recess":((2.727,-1.257,1.55),(1.624,.030,1.749),46.5),
     "grazing":((2.491,-.455,1.55),(1.330,.044,1.493),54.2),
     "joint":((3.369,-1.177,1.55),(2.759,.021,1.497),51.8),
     "rear":((4.632,6.355,1.55),(1.855,.216,1.939),36.2),
     "two":((5.822,-7.00,1.55),(4.0,.01,1.84),28.6),
     "seam":((4.60,-2.108,1.55),(3.997,.016,1.523),53.5),
     "scale":((3.814,-5.22,1.55),(2.245,.005,1.812),35.0),
     "far":((3.573,-26.,1.55),(2.009,.020,1.846),42.)}
    cameras={}
    for n,(p,a,l)in CAM.items():
        q=bpy.data.cameras.new(n);q.sensor_width=36.;q.lens=l;q.clip_start=.018;q.clip_end=130.
        o=bpy.data.objects.new(n,q);c.objects.link(o);aim(o,p,a);cameras[n]=o
    sun=bpy.data.lights.new("Fixed real directional key","SUN")
    lamp=bpy.data.objects.new("Fixed real directional key",sun);c.objects.link(lamp)
    ar=bpy.data.lights.new("Soft outdoor bounce approximation","AREA");ar.shape="DISK";ar.size=5.2
    L=bpy.data.objects.new("Soft outdoor bounce approximation",ar);c.objects.link(L)
    aim(L,(4.0,-3.13,2.39),(1.32,.014,1.40))
    sky=bpy.data.worlds.new("Neutral/soft work yard sky");s.world=sky;sky.use_nodes=True
    bg=sky.node_tree.nodes.get("Background")
    wire=D.sm("Topology witness",(.44,.44,.44),.8)
    n=wire.node_tree.nodes.new("ShaderNodeWireframe");n.use_pixel_size=True;n.inputs["Size"].default_value=.72
    mx=wire.node_tree.nodes.new("ShaderNodeMixRGB");mx.inputs[1].default_value=(.43,.43,.43,1.);mx.inputs[2].default_value=(.042,.042,.042,1.)
    wire.node_tree.links.new(n.outputs[0],mx.inputs[0]);wire.node_tree.links.new(mx.outputs[0],wire.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.seed=1704;s.cycles.use_denoising=False
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=6 if draft else 12;s.cycles.adaptive_threshold=.045 if draft else .024
    s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.render.threads_mode="FIXED";s.render.threads=2;s.render.resolution_x=540 if draft else 1056;s.render.resolution_y=392 if draft else 768
    s.render.resolution_percentage=100;s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
    s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast";s.view_settings.exposure=.12
    plan={
       "01-eye-painted":("eye","finish","true"),"01-eye-flat-control":("eye","finish","flat"),
       "02-real-recess":("recess","finish","true"),"02-real-day-joint":("joint","finish","true"),
       "03-recess-rake":("grazing","rake","true"),"03-flat-rake-control":("grazing","rake","flat"),
       "04-recess-reverse":("grazing","reverse","true"),"04-flat-reverse-control":("grazing","reverse","flat"),
       "05-independent-rear":("rear","rear","true"),"06-actual-two-span":("two","finish","mate"),
       "07-two-span-joint":("seam","rake","mate"),"07-intentional-gap":("seam","rake","wrong"),
       "08-topology":("recess","wire","true"),"09-scale-1p70-m":("scale","finish","scale"),
       "10-far-real":("far","finish","true"),"10-far-LOD":("far","finish","far")}
    if select:plan={k:plan[k]for k in select}
    out.mkdir(exist_ok=False);report={}
    for n,(view,light,arm) in plan.items():
        s.camera=cameras[view]
        for o in marker:o.hide_render=arm!="scale"
        m.hide_render=arm not in ("mate","wrong");m.location=(4.02,0,.012)if arm=="wrong" else(4.,0.,0.)
        A.hide_render=arm in ("flat","far");B.hide_render=arm!="far";F.hide_render=arm!="flat"
        s.view_layers[0].material_override=(None if light in ("finish","rear")else(wire if light=="wire"else M))
        if light=="finish":
            p=(-4.8,-5.5,5.95);a=1.73;ar.energy=45.;bg.inputs[0].default_value=(.449,.487,.548,1.);bg.inputs[1].default_value=.52
            sun.color=(1.,.963,.900);ar.color=(.944,.975,1.)
        elif light=="rear":
            p=(4.4,6.69,6.14);a=1.67;ar.energy=29.;bg.inputs[0].default_value=(.506,.506,.506,1.);bg.inputs[1].default_value=.61
            sun.color=(1.,1.,1.);ar.color=(1.,1.,1.)
        else:
            p=(7.6,-2.08,3.58)if light in ("rake","wire")else(-4.35,-2.28,3.44)
            a=2.13;ar.energy=24.;bg.inputs[0].default_value=(.46,.46,.46,1.);bg.inputs[1].default_value=.37
            sun.color=(1.,1.,1.);ar.color=(1.,1.,1.)
        aim(lamp,p,(1.26,.009,1.52));sun.energy=a;sun.angle=math.radians(3.3 if light in ("rake","reverse","wire")else 4.8)
        s.cycles.samples=28 if draft else (72 if light in ("finish","rear")else 58)
        bpy.context.view_layer.update()
        d=out/(n+".png");s.render.filepath=str(d)
        print("A-WALL-002 ACTUAL PLATE",n,flush=True)
        bpy.ops.render.render(write_still=True)
        report[n]={"actual_sha256":D.H(d),"view":view,"arm":arm,"key":p,"clay_no_material_or_normals":light not in ("finish","rear"),"samples":s.cycles.samples}
    D.S(out/"A-WALL-002-Actual-Plates.json",{"renderer":"actual Blender 4.3.2 Cycles CPU, 2 threads", "not_Godot_or_playable":True,
     "locked_camera_XYZ_and_lens":CAM,"resolution":[s.render.resolution_x,s.render.resolution_y],"actual_comparison":report})
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);p.add_argument("--plates")
    p.add_argument("--draft",action="store_true");p.add_argument("--select",nargs="*")
    z=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    q=P/z.out;D.must(q.parent==P and not q.exists(),"fresh private stage")
    q.mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.name="A-WALL-002 service cast-bay source";s.unit_settings.system="METRIC";s.unit_settings.scale_length=1.
    cols,roots=fixture(s);load_materials()
    a,qa=section(True,cols[0],roots[0]);b,qb=section(False,cols[1],roots[1]);f,_=section(True,cols[-1],roots[0],True)
    crop=prove(a,b,f)
    bpy.data.objects.remove(f,do_unlink=True);bpy.data.collections.remove(cols[-1])
    Tri=[len(o.data.loop_triangles)for o in (a,b)]
    D.must(all(x<s0 for x,s0 in zip(Tri,BUDGETS)),"computed visual topology exceeds scoped budget "+str(Tri))
    for o in (b,):o.hide_render=True;o.hide_set(True)
    s.camera=None
    bpy.context.view_layer.objects.active=roots[0];roots[0].select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(q/EDIT),compress=False,relative_remap=False)
    export(roots[0],a,q/NEAR);export(roots[1],b,q/FAR)
    D.S(q/"A-WALL-002-Physical-Source.json",{"foundation_pin":PIN,"scope":BASE,
        "world_m_nominal_w_h_d":[4.,4.,.25],"local_origin":"lower-left exterior grade datum Blender",
        "world_Godot_xyz":[[0.,0.,-.25],[4.,4.,0.]],"triangles":Tri,"near_art":qa,"far_art":qb,
        "materials":MAT_NAMES,"actual_physical_proof":crop,"dependency_pins":K,
        "exact_editable_sha256":D.H(q/EDIT),"exact_near_sha256":D.H(q/NEAR),"exact_far_sha256":D.H(q/FAR),
        "tested_source_not_runtime_or_AAA":True,"bare_glb_has_no_collider_or_animation":True})
    print("A-WALL-002 actual closed near/far meshes",Tri,"signed positive and negative geometry passed",flush=True)
    if z.plates:
        c=bpy.data.collections.new("Excluded flat check");s.collection.children.link(c)
        f,_=section(True,c,roots[0],True)
        render(s,a,b,f,roots[0],P/z.plates,z.draft,z.select)
if __name__=="__main__":main()
