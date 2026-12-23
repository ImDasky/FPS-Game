"""MAP001 A-WALL-001. Original 4 m closed residential masonry bay. Physical, near/far visual kit."""
import argparse,collections,hashlib,importlib.util,itertools,math,random,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
import bpy
H=Path(__file__).resolve().parent
s0=importlib.util.spec_from_file_location("map001_wall_dcc",H/"dcc.py")
D=importlib.util.module_from_spec(s0);s0.loader.exec_module(D);D.MAP=H/"Maps"
T=D.MATS
BAY=4.000; UP=3.; DEEP=.250
PITCH=.250; COURSE=.075; L=.120; NUM=40; BED=.0205
NAMES=("A-WALL-001 | Fired running bond","A-WALL-001 | Connected recessed lime body","A-WALL-001 | Visible backed block leaf")
ORIGIN="A_WALL_001_Near"
NEAR="A-WALL-001-Near.glb"; FAR="A-WALL-001-Far.glb"; MASTER="A-WALL-001-Editable.blend"
PORTABLE=NEAR
exec((H/"export_pure.py").read_text(),globals())
# x0/y0/z0 at lower-left exterior nominal datum. +Y goes into the masonry; GLB (x,z,-y).
BASE_INPUT="7f17b303c12e2b319c91a6e74ad64fbc86f64877"
BUDGETS=(64000,8500)
def groups():
    for r in range(NUM):
        stagger=0. if r%2 else .125
        for j in range(17):
            xc=stagger+PITCH*j
            x0=max(0.,xc-L);x1=min(4.,xc+L)
            if x1-x0>.01:
                yield r,j,xc,x0,x1
def wav(rc):
    r,j=rc; g=random.Random(23231+r*2371+j%16*5714)
    a=g.uniform(.00063,.00642)
    if (r,j%16)==(16,8):a=.00077
    shape=[g.uniform(-.00227,.00261) for i in range(5)]
    if (r,j%16)==(16,8):shape[2]=-.00077
    b=r*COURSE+.0054+g.uniform(-.00105,.00111)
    t=(r+1)*COURSE-.0055+g.uniform(-.00092,.00113)
    v1=g.uniform(.0023,.0074);v2=g.uniform(.0046,.0088)
    chip=(g.uniform(.0049,.0092) if (r*7+j%16*3)%8<=2 else 0.)
    idx=(g.randrange(12,16) if r in (0,1,2) else g.randrange(0,12))
    return a,shape,b,t,v1,v2,chip,idx
def micro_tumbler(rc):
    return (rc[0]*7+rc[1]%16*3)%2
def cut_profile(xrel,q,simple=False):
    p,w,b,t,v1,v2,chip,idx=q
    a=max(0.,min(1.,xrel))
    i=min(3,int(a*4)); t0=a*4-i
    v=w[i]*(1.-t0)+w[i+1]*t0
    # Positions are continuous across the world x=4m bond in odd courses;
    # slope is exactly zero at the assembled joint.
    if .43<a<.57:v=w[2]
    core=max(0.,p+v)
    lost=min(1.,abs(2*a-1.)**7)
    # The bevel controls edge spalls; no brick body may leave its own width.
    bend=lost*.0046
    cut=chip*max(0.,1.-abs(a-.80)*5.15)
    if simple:
        return [(core+.0013,b+.0011),(.131,b+.0011),(.131,t-.0011),(core+.0013,t-.0011)]
    return [(core+v1+bend,b+bend*.27),
            (.126,b+.00068),(.132,b+.0041),(.132,t-.0042),(.126,t-.00061),
            (core+v2+bend+cut,t-bend*.31-cut*.23),
            (core+bend+cut*.18,t-.0054-cut*.5),
            (core+bend,b+.0052)]
def build_one(rc,simple):
    r,j,xc,l,h=rc;q=wav((r,j));x0=xc-L;x1=xc+L
    split=(xc==0. or xc==4.)
    S=(.060,.300,.462,.50,.538,.828) if split else (.060,.300,.50,.828)
    sp=[l,h] if simple else sorted(set([l,h]+[x0+(x1-x0)*d for d in S if l<x0+(x1-x0)*d<h]))
    R=[]
    for x in sp:
        a=(x-x0)/(x1-x0)
        P=cut_profile(.5 if split and (simple or .451<a<.549) else a,q,simple)
        R.append([(x,y,z)for y,z in P])
    v,f=D.ring_solid(R)
    return v,f,(r,j,xc,q[-1],q[2],q[3]),R
def plaster_box(x0,x1,y0,y1,z0,z1):
    return D.ring_solid([[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)] for z in (z0,z1)])
def continuous_bed(simple):
    # Continuous solid independent substrate. Fine horizontal mortar bedding waviness
    # uses gradual changes along z, is real but intentionally understated.
    if simple:return plaster_box(0.,4.,BED,.232,0.,3.)
    P=[(BED+.0007,0.)]
    for i in range(1,41):
        z=COURSE*i
        yp=BED+math.sin(i*.643)*.00088+math.cos(i*1.431)*.00056
        P.extend([(yp,max(0.,z-.0053)),(yp*.986,min(3.,z+.0046))])
    P.extend([(.232,3.),(.232,0.)])
    return D.ring_solid([[(x,y,z)for y,z in P]for x in (0.,4.)])
def rear_blocks(simple):
    R=[]
    for n in range(12):
        z1=n*.25+.005;z2=(n+1)*.25-.005
        qs=([0.,1.5,2.5,4.] if n%2 else [0.,2.,4.]) if simple else ([0.,.5,1.5,2.5,3.5,4.]if n%2 else [0.,1.,2.,3.,4.])
        for j,(x,a) in enumerate(zip(qs,qs[1:])):
            x+=.005 if x else 0.;a-=.005 if a<4. else 0.
            d= .250 if n%3!=1 else .2489
            if simple:R.append(plaster_box(x,a,.228,d,z1,z2))
            else:
                v=[(.229,z1),(.247,z1), (d,z1+.004),(d,z2-.004),(.247,z2),(.229,z2)]
                R.append(D.ring_solid([[(k,y,z)for y,z in v]for k in (x,a)]))
    return R
def create_mesh(name,material,solids,c,root,kind=0,open_faces=False):
    v=[];f=[];idx=[];memo=[];labels=[]
    for s,(V,Fs,meta)in enumerate(solids):
        q=len(v);v.extend(V);f.extend(tuple(i+q for i in k)for k in Fs);idx+=[s]*len(V);memo.append(meta)
        if kind==1:
          # Deliberately follow the manufactured face, not a jitter-sensitive dominant
          # normal axis. End cuts consequently share the actual visible face mapping.
          if open_faces: labels+=["face"]*len(Fs)
          else:
            n=len(Fs[0]); m=len(Fs)-2
            labels+=["cut"]+[("bed" if i%n in ([0,4] if n==8 else [0,2]) else "face")for i in range(m)]+["cut"]
    m=bpy.data.meshes.new(name+" oriented editable");m.from_pydata(v,[],f);m.update(calc_edges=True)
    D.must(not m.validate(clean_customdata=False),"asset geometry needed automatic repair "+name)
    o=bpy.data.objects.new(name,m);c.objects.link(o);o.parent=root
    m.materials.append(T[material])
    uv=m.uv_layers.new(name="Architectural Metres PBR")
    adj=collections.defaultdict(list)
    for p in m.polygons:
        p.use_smooth=not open_faces and kind!=2
        nx,ny,nz=map(abs,p.normal)
        for k in p.loop_indices:
            a=m.loops[k].vertex_index;x,y,z=m.vertices[a].co
            if kind==1:
                rr,j,xc,slot,z0,z1=memo[idx[a]]
                q0=labels[p.index]
                u=(y/.132)*.815+.092 if q0=="cut" else .045+.91*(x-xc+L)/(2*L)
                v0=.287+.51*y/.132 if q0=="bed" else .492+(z-(z0+z1)*.5)*3.98
                q=(u+slot%4,(v0+3-slot//4))
                uv.data[k].uv=(q[0]/4.,q[1]/4.)
            else:
                if nx>max(ny,nz):u,v0=y,z
                elif nz>=ny:u,v0=x,-y
                else:u,v0=x,z
                uv.data[k].uv=(.031+u/.57,.143+v0/.525)
        for e in p.edge_keys:adj[e].append(p.index)
    for e in m.edges:
        f0=adj[e.key]
        e.use_edge_sharp=len(f0)!=2 or m.polygons[f0[0]].normal.dot(m.polygons[f0[1]].normal)<.57
    if not open_faces:D.must({len(i)for i in adj.values()}=={2},"nonmanifold solid "+name)
    m.calc_loop_triangles();return o
def build(prefix,c,root,simple=False):
    a=[];W=[]
    for r in groups():
        v,f,q,z=build_one(r,simple)
        a.append((v,f,q))
        if (r[2]==0. or r[2]==4.):
            k= 0 if r[2]==0. else -1
            W.append([r[0],r[2],[(float(p[1]),float(p[2]))for p in z[k]],q[-1]])
    # The split end on odd courses must be the same slice with the same finish slot.
    B={r:(v,q)for r,x,v,q in W if x==0.};E={r:(v,q)for r,x,v,q in W if x==4.}
    D.must(B==E and len(B)==20,"seam cross-section or atlas-slot discontinuity")
    b=[(*continuous_bed(simple),None)];v=[(*r,None)for r in rear_blocks(simple)]
    out=[create_mesh(prefix+NAMES[0],"clay",a,c,root,kind=1),create_mesh(prefix+NAMES[1],"lime",b,c,root),
          create_mesh(prefix+NAMES[2],"backup",v,c,root,kind=2)]
    return out,{"closed_fired_units":len(a),"setback_bed_units":1,"rear_block_count":len(v),"odd_shared_profiles":W}
def make_flat(c,root):
    # Same rectangles and per-unit UV slots are retained; all exposed joints and plane faces
    # share the same depth. Plane is a deliberately failed visual control, not a collider.
    V=[];F=[];R=[]
    for r,j,xc,l,h in groups():
        q=wav((r,j))
        a=[(l,.010,q[2]),(h,.010,q[2]),(h,.010,q[3]),(l,.010,q[3])]
        R.append((a,[(0,1,2,3)],(r,j,xc,q[-1],q[2],q[3])))
    A=create_mesh("A-WALL-001 x Flat finish / no relief","clay",R,c,root,kind=1,open_faces=True)
    z=[(0.,.0104,0.),(4.,.0104,0.),(4.,.0104,3.),(0.,.0104,3.)]
    B=create_mesh("A-WALL-001 x Flat lime face","lime",[(z,[(0,1,2,3)],None)],c,root,open_faces=True)
    return [A,B]
def bv(A,offset=None):
    q=[];f=[];keys=[]
    for o in A:
        m=o.data;b=len(q);d=(offset or {}).get(o.name,Vector())
        q.extend([v.co.copy()+d for v in m.vertices]);m.calc_loop_triangles()
        f.extend([tuple(b+j for j in r.vertices)for r in m.loop_triangles]);keys.extend([o.name]*len(m.loop_triangles))
    return BVHTree.FromPolygons(q,f,all_triangles=True),keys
def hit(A,p,v,m=.6):
    a,b,i,w=A[0].ray_cast(Vector(p),Vector(v).normalized(),m)
    return None if a is None else(a,b,A[1][i])
N=(0.,1.,0.)
G=(0.,0.,1.)
def measure(near,far,flat,recipe0,recipe1):
    hi=bv(near);lo=bv(far);BA=bv(flat);body=bv([near[1]])
    double_hi=bv(near,{o.name:Vector((4.,0.,0.))for o in near})
    bneg=bv(near,{o.name:Vector((4.020,0.,.012))for o in near})
    slab=bv([near[0]]);control=[];caps=[];ends=[];fars=[]
    for r,k in itertools.product((1,4,7,10,14,18,23,28,31,35,38),(1,3,5,7,9,11,13,14)):
        a=(PITCH*k+(.0 if r%2 else .125));z=COURSE*(r+.5); c=a+PITCH*.5
        s0=hit(hi,(a,-.273,z),N);s1=hit(hi,(c,-.273,z),N);l0=hit(lo,(a,-.273,z),N);l1=hit(lo,(c,-.273,z),N)
        v0=hit(BA,(a,-.273,z),N);v1=hit(BA,(c,-.273,z),N)
        D.must(all(x is not None for x in [s0,s1,l0,l1,v0,v1]),"one face not truly closed")
        w=s1[0].y-s0[0].y;wp=l1[0].y-l0[0].y;flat_y=v1[0].y-v0[0].y
        D.must(.0107<w<.0230 and .0095<wp<.0230 and abs(flat_y)<.001,"flat-only brick relief or near/far lip")
        control.append([a,c,z,s0[0].y,s1[0].y,flat_y]);fars.append(wp)
    for x,y in itertools.product((.086,.232,.507,.883,1.167,1.703,2.042,2.525,2.854,3.518,3.914),(.031,.068,.116,.161,.201,.229,.243)):
        A=hit(hi,(x,y,-.076),G,.13);B=hit(hi,(x,y,3.072),(0.,0.,-1.),.16)
        # Rear blocks have horizontal grooves away from the protected main plane.
        D.must(A and B and B[0].z>2.989 and abs(A[0].z)<.006,"level imperfect underside or top cap")
        if y<.232:D.must(abs(A[0].z)<.000010 and abs(B[0].z-3.)<.000012,"actual primary bearing plane not exact")
        caps.append([x,y,float(A[0].z),float(B[0].z)])
    for z in (0.1125,.2625,.4875,.7875,.9375,1.2375,1.5375,1.6875,1.9875,2.2875,2.5875,2.8875):
        for bx in (3.992,3.997,4.003,4.008):
            if bx<4.:
                a=hit(hi,(bx,-.215,z),N)
            else:a=hit(double_hi,(bx,-.215,z),N)
            D.must(a is not None,"correct assembly visible seam leak")
            b=hit(bneg,(4.009,-.215,z),N);c=hit(hi,(4.009,-.215,z),N)
            D.must(b is None and c is None,"planted rigid translation should expose a true seam leak")
            ends.append([bx,z,float(a[0].y),True])
    D.must(len(caps)==77 and len(ends)==48 and len(control)==88,"named proof witness counts")
    return {"solid_masonry_true_vs_flat":control,"far_physical_relief_m":fars,"top_bottom_bearing_m":caps,
        "canonical_end_20_split_courses_each":recipe0,"native_far_20_split_courses_each":recipe1,
        "double_wall_truth_and_20mm_lateral_open_seam_negative":ends,"physical_mesh_rays_are_not_collision_or_running_game":True}

def make_output(p,part,out,name):
    global PORTABLE
    PORTABLE=name
    emit(p,part,out)
def textures():
    cfg=D.J(D.MAP/"A-WALL-001-Shared-Maps.json")
    for k,b in cfg["all_materials"].items():T[k]=D.smooth_material(b)
    return cfg
def rig_render(s,P,L,flat,root,col,o,draft=False,select=()):
    c=bpy.data.collections.new("Excluded: inspection fixtures and studio");s.collection.children.link(c)
    T["ground"]=D.sm("Neutral uneven warm-grey yard",(.176,.174,.152),.84)
    T["clay"]=D.sm("Textureless clay; no bump, normal or color maps",(.418,.418,.418),.793)
    T["scale"]=D.sm("Neutral 1.70 metre marker unshipped",(.159,.157,.134),.847)
    W0=D.sm("Native mesh edges visible for topology review",(.39,.39,.39),.85);T["wire"]=W0
    N0=W0.node_tree.nodes;L0=W0.node_tree.links
    n=N0.new("ShaderNodeWireframe");n.use_pixel_size=True;n.inputs["Size"].default_value=.56
    rgba=N0.new("ShaderNodeMixRGB");rgba.inputs[1].default_value=(.43,.43,.43,1.);rgba.inputs[2].default_value=(.052,.052,.052,1.)
    L0.new(n.outputs[0],rgba.inputs[0]);L0.new(rgba.outputs[0],N0.get("Principled BSDF").inputs["Base Color"])
    def box(name,p,w,k):
        bpy.ops.mesh.primitive_cube_add(size=1.,location=p);a=bpy.context.object;a.name=name;a.scale=w
        a.data.materials.append(T[k])
        for q in list(a.users_collection):q.objects.unlink(a)
        c.objects.link(a)
        return a
    box("Detached yard, not an installed level",(3.66,.01,-.072),(28.,28.,.144),"ground")
    u=[box("Detached exact 1.70m height marker only",(4.270,-.17,.85),(.036,.049,1.70),"scale")]
    for i in range(6):
        u.append(box("Authored one mark at "+str(i*.25),(4.226,-.199,i*.25+.073),(.093,.035,.019),"scale"))
    def aim(o,p,t):
        o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler()
    F0={
      "eye":((2.607,-4.48,1.55),(2.026,.035,1.47),31.60),
      "oblique":((3.967,-1.132,1.55),(2.520,.015,1.327),37.0),
      "grazing":((3.731,-.617,1.55),(2.643,.015,1.367),49.0),
      "rear":((4.263,3.25,1.55),(1.956,.157,1.375),38.2),
      "seam":((4.584,-2.17,1.55),(3.975,.016,1.447),46.2),
      "scale":((2.711,-4.882,1.55),(2.125,.075,1.416),34.0),
      "far":((2.557,-23.25,1.55),(2.0,.035,1.479),34.5)}
    V={}
    for name,(p,t,z) in F0.items():
        a=bpy.data.cameras.new(name);a.sensor_width=36.;a.lens=z;a.clip_start=.019;a.clip_end=130.
        b=bpy.data.objects.new(name,a);c.objects.link(b);aim(b,p,t);V[name]=b
    q=bpy.data.lights.new("Locked paired neutral directional key","SUN");sun=bpy.data.objects.new(q.name,q);c.objects.link(sun)
    d=bpy.data.lights.new("Soft field low outdoor fill","AREA");d.shape="DISK";d.size=4.1
    fill=bpy.data.objects.new(d.name,d);c.objects.link(fill);aim(fill,(.172,-1.87,2.12),(2.07,.02,1.315))
    w=bpy.data.worlds.new("Locked neutral courtyard world");w.use_nodes=True;s.world=w;world=w.node_tree.nodes.get("Background")
    s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.seed=1701;s.cycles.use_denoising=False
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.050 if draft else .023;s.cycles.adaptive_min_samples=5 if draft else 12
    s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False;s.cycles.sample_clamp_direct=3.9;s.cycles.sample_clamp_indirect=2.
    s.render.threads_mode="FIXED";s.render.threads=2
    s.render.resolution_x=480 if draft else 1056;s.render.resolution_y=340 if draft else 744;s.render.resolution_percentage=100
    s.render.image_settings.color_mode="RGB";s.render.image_settings.file_format="PNG"
    s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast";s.view_settings.exposure=.22
    p0={
      "1-standing-real":("eye","finish","true"),"1-standing-flat":("eye","finish","flat"),
      "2-oblique-real":("oblique","finish","true"),"2-back-real":("rear","finish","true"),
      "3-rake-real":("grazing","rake","true"),"3-rake-flat":("grazing","rake","flat"),
      "4-opposed-real":("grazing","reverse","true"),"4-opposed-flat":("grazing","reverse","flat"),
      "5-seam-two-bays":("seam","finish","mate"),"5-seam-offset-wrong":("seam","finish","offset"),
      "6-topology":("grazing","wire","true"),"7-scale":("scale","finish","scale"),
      "8-far-original":("far","finish","true"),"8-far-proxy":("far","finish","far")}
    if select:p0={x:p0[x]for x in select}
    clone=[]
    for a1 in P:
        t=a1.copy();t.data=a1.data;t.name="Unshipped second bay / "+a1.name;c.objects.link(t);clone.append(t)
    if o.exists():
        D.must(not any(o.iterdir()),"write-once inspection folder")
    else:o.mkdir(exist_ok=False)
    m={}
    for p,(v,k,a) in p0.items():
        s.camera=V[v]
        s.view_layers[0].material_override=T["wire"]if k=="wire"else(None if k=="finish"else T["clay"])
        for pa in P:pa.hide_render=a in ("flat","far")
        for pa in L:pa.hide_render=a!="far"
        for pa in flat:pa.hide_render=a!="flat"
        for pa in clone:
            pa.hide_render=a not in ("mate","offset")
            pa.location=(4.020,.0,.012)if a=="offset"else(4.,0.,0.)
        for pa in u:pa.hide_render=a!="scale"
        if k=="finish":
            v0=(-2.996,-5.84,5.23); amt=1.66;d.energy=42.;w0=(.447,.505,.562,1.);BG=.53
        elif k in ("rake","wire"):
            v0=(7.012,-3.087,2.60);amt=2.09;d.energy=27.;w0=(.445,.445,.445,1.);BG=.44
        else:
            v0=(-4.592,-3.335,2.64);amt=2.09;d.energy=27.;w0=(.445,.445,.445,1.);BG=.44
        aim(sun,v0,(2.1,.01,1.35));q.energy=amt;q.angle=math.radians(4.9 if k=="finish"else 3.3)
        q.color=(1.,.944,.872)if k=="finish"else (1.,1.,1.);d.color=(.949,.972,1.)if k=="finish"else (1.,1.,1.)
        world.inputs[0].default_value=w0;world.inputs[1].default_value=BG
        s.cycles.samples=15 if draft else (64 if k=="finish"else 50)
        bpy.context.view_layer.update()
        key=[]
        for x,y,z in itertools.product((0.,.2,1.,2.,3.,3.8,4.,4.02,4.2,6.,8.),(0.,.021,.11,.25),(0.,.075,1.55,2.925,3.)):
            a0=world_to_camera_view(s,s.camera,Vector((x,y,z)))
            key.append([a0.x,1.-a0.y])
        s.render.filepath=str(o/(p+".png"));print("A-WALL-001 PLATE",p,flush=True)
        bpy.ops.render.render(write_still=True)
        m[p]={"camera":v,"light":k,"arm":a,"raw_png_sha256":D.H(o/(p+".png")),"matched_actual_projection":key,
              "normal_and_material_maps_disabled":k!="finish","samples":s.cycles.samples}
    D.S(o/"A-WALL-001-actual-plates.json",{"native_renderer":"Blender 4.3.2 Cycles CPU 2 threads; not Godot",
         "camera_parameters":F0,"resolution":[s.render.resolution_x,s.render.resolution_y],"plates":m})

def scene_new():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.name="MAP001 A-WALL-001 brick residential editable bay";s.unit_settings.system="METRIC";s.unit_settings.scale_length=1.
    for n in ("Near editable physical wall","Far editable physical wall","Disposable Art Controls"):
        c=bpy.data.collections.new(n);s.collection.children.link(c)
    N0,F0,Z0=list(s.collection.children)[:3]
    R=bpy.data.objects.new(ORIGIN,None);N0.objects.link(R)
    F0r=bpy.data.objects.new("A_WALL_001_Far",None);F0.objects.link(F0r)
    for r in (R,F0r):
      r.empty_display_type="PLAIN_AXES";r.empty_display_size=.22
      r["metre_axis"]="Lower-left outside grade datum [0,0,0]; +X spans bay, +Y into wall, +Z up"
    return s,(N0,F0,Z0),(R,F0r)
def main():
    a=argparse.ArgumentParser();a.add_argument("--output",required=True);a.add_argument("--plates")
    a.add_argument("--draft",action="store_true");a.add_argument("--selected",nargs="*")
    k=a.parse_args(sys.argv[sys.argv.index("--")+1:]); out=H/k.output
    D.must(out.resolve().parent==H,"exclusive path");out.mkdir(exist_ok=False)
    s,(cn,cf,cx),r=scene_new();Cfg=textures()
    A,a0=build("",cn,r[0]);B,b0=build("LOD1 ",cf,r[1],True)
    flat=make_flat(cx,r[0]);bpy.context.view_layer.update()
    Q=measure(A,B,flat,a0,b0)
    for x in flat:bpy.data.objects.remove(x,do_unlink=True)
    bpy.data.collections.remove(cx)
    J=native_manifest(A);K=native_manifest(B)
    tris=[sum(len(r["rows"])for r in x.values())for x in (J,K)]
    D.must(all(x<s for x,s in zip(tris,BUDGETS)),str(tris)+" exceeds art budget")
    bd=[]
    for M in (A,B):
        bd.append([[min(v.co[i]for o in M for v in o.data.vertices)for i in range(3)],
                   [max(v.co[i]for o in M for v in o.data.vertices)for i in range(3)]])
    D.must(all(abs(p[i]-q[i])<.0015 for j in bd for p,q in zip(j,[[0.,0.,0.],[4.,.25,3.]])for i in range(3)),str(bd)+" metric wall out of authored bounds")
    for o in B:o.hide_render=True;o.hide_set(True)
    for area in bpy.context.screen.areas if bpy.context.screen else []:
      if area.type=="VIEW_3D":
        z=area.spaces.active.region_3d;z.view_distance=5.2;z.view_location=Vector((1.97,.012,1.41))
        z.view_rotation=(Vector((2.76,-4.115,1.55))-z.view_location).to_track_quat("Z","Y")
    bpy.context.view_layer.objects.active=r[0];r[0].select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/MASTER),compress=False,relative_remap=False)
    make_output(r[0],A,out,NEAR)
    for o in B:o.hide_set(False);o.hide_render=False
    make_output(r[1],B,out,FAR)
    D.S(out/"A-WALL-001-authored-close.json",{
        "dependency_ref":BASE_INPUT,"neutral_build_step_G61_inputs_provided":True,
        "dimension_m_xyz_blender":[4.,.25,3.],"bounds_m_xyz_Blender_by_LOD":bd,"triangles":tris,"triangle_budget_by_LOD":BUDGETS,
        "actual_Godot_transform_axes":"Blender [x,y,z] meters => native [x,z,-y] meters. Origin lower-left front.",
        "physical_proof":Q,"original_PBR":Cfg,"authoring_sha256":D.H(out/MASTER),"near_sha256":D.H(out/NEAR),"far_sha256":D.H(out/FAR),
        "static_proxy_NOT_measured_here":True,"unsigned_independent_review_required":True})
    D.S(out/"A-WALL-001-pure-corners.json",{"near":J,"far":K})
    print("A-WALL-001 PHYSICAL PASS",tris,"exact volumes",bd,flush=True)
    if k.plates:
        x=bpy.data.collections.new("Unshipped flat controls");s.collection.children.link(x)
        flat=make_flat(x,r[0]);bpy.context.view_layer.update()
        rig_render(s,A,B,flat,r,x,H/k.plates,k.draft,k.selected)
if __name__=="__main__":main()
