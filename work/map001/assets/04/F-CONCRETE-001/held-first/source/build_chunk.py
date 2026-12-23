"""F-CONCRETE-001 original one-piece fictional concrete sculpture, not a destructive model."""
import collections, json, math, random
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
TAU=math.tau
outline=[
(-.210,-.092),(-.178,-.125),(-.074,-.126),(.055,-.119),
(.137,-.094),(.183,-.048),(.197,.009),(.162,.091),(.088,.128),
(.010,.115),(-.057,.130),(-.144,.089),(-.204,.050)]
pivot=Vector((-.008,.005))
style_labels=["Cast_Cement","Fractured_Binder","Quartz_Inclusion","Basalt_Inclusion","Ochre_Inclusion"]
materials=[]
for label,base,rough,normal,strength in zip(style_labels,
 ("cast","cut","quartz","basalt","ochre"),("cast","fracture","mineral","mineral","mineral"),
 ("cast","fracture","mineral","mineral","mineral"),(.49,.51,.42,.40,.45)):
    m=bpy.data.materials.new(label)
    m.use_nodes=True
    n=m.node_tree.nodes
    p=n["Principled BSDF"]
    p.inputs["Metallic"].default_value=0
    for k,file,col in (("Base Color",base+"_base","sRGB"),("Roughness",rough+"_rough","Non-Color"),
                       ("Normal",normal+"_normal","Non-Color")):
        im=n.new("ShaderNodeTexImage")
        im.label=file
        im.image=bpy.data.images.load(str(SOURCE/"textures"/(file+".png")),check_existing=True)
        im.image.colorspace_settings.name=col
        im.location=(-620,250 if k=="Base Color" else -40 if k=="Roughness" else -320)
        if k=="Normal":
            no=n.new("ShaderNodeNormalMap")
            no.inputs["Strength"].default_value=strength
            no.location=(-280,-320)
            m.node_tree.links.new(im.outputs["Color"],no.inputs["Color"])
            m.node_tree.links.new(no.outputs["Normal"],p.inputs[k])
        else:
            m.node_tree.links.new(im.outputs["Color"],p.inputs[k])
    materials.append(m)

def mesh_object(name,coords,faces,mi,coll,parent=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(coords,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    coll.objects.link(obj); obj.parent=parent
    for mat in materials: mesh.materials.append(mat)
    layer=mesh.uv_layers.new(name="ConcreteUV")
    for f,m in zip(mesh.polygons,mi):
        f.material_index=m
        f.use_smooth=m in (0,2,3,4)
        for q,index in zip(f.vertices,f.loop_indices):
            co=mesh.vertices[q].co
            # Shared oblique projection avoids the old per-face axis flips
            # at the irregular cut, which read as false thin radial streaks.
            layer.data[index].uv=(3.48*co.x+2.84*co.y+.87*co.z,
                                  -1.71*co.x+2.92*co.y+3.36*co.z)
    return obj

def new_coll(label):
    c=bpy.data.collections.new(label)
    scene.collection.children.link(c)
    return c
def empty(name,coll,parent=None):
    ob=bpy.data.objects.new(name,None)
    coll.objects.link(ob); ob.parent=parent
    return ob
def unit(u):return max(0.,min(1.,u))
def ease(u):
    t=unit(u);return t*t*(3-2*t)

def detail(v):
    x,y=v
    wave=(.0038*math.sin(x*55.+y*43.) + .0036*math.cos(x*119.-y*86.+1.14)
          +.0032*math.sin(x*173.+y*123.+.71) + .0018*math.sin(x*372.-y*289.+.39))
    return wave

def cap_z(v,allow_detail):
    x,y=v
    ridge= -.043+.017*math.sin(y*20.9+.19)+.014*math.sin(y*46.9)
    broken=ease((x-ridge+.019)/.045)
    rough=detail(v) if allow_detail else 0.
    broad=.010*math.cos(x*18.+y*11.8)+.009*math.sin(y*22.-x*11.)+.006*math.sin(x*32.+y*23.)
    # Two subdued, imperfect adjacent cleavage-like visual planes. Art only.
    oblique=x+.31*y-.057+.006*math.sin(y*37.+.60)
    broad+=.011*ease(oblique/.018)-.008*ease((x-.115-.21*y)/.026)
    z_cast=.157+.044*x-.025*y + rough*.265
    z_cut=.149-.274*x+.178*y+broad + rough
    return max(.068,z_cast*(1-broken)+z_cut*broken),broken

def volume(coords,faces):
    edges=collections.Counter()
    signed=0.
    degenerate=0
    for q in faces:
        for a,b in zip(q,q[1:]+q[:1]): edges[tuple(sorted((a,b)))]+=1
        a=Vector(coords[q[0]])
        for i,j in zip(q[1:-1],q[2:]):
            b,c=Vector(coords[i]),Vector(coords[j])
            signed+=a.dot(b.cross(c))/6.
            if (b-a).cross(c-a).length<1e-10: degenerate+=1
    if not (set(edges.values())=={2} and signed>0 and degenerate==0):
        bad_edges=[(i,j,count) for (i,j),count in edges.items() if count!=2]
        print("F geometry rejected",len(coords),len(faces),collections.Counter(edges.values()),signed,degenerate,bad_edges[:12],flush=True)
        for i,j,k in bad_edges[:5]:
            print(i,j,k,coords[i],coords[j],flush=True)
        raise ValueError("Not a verified closed nondegenerate art volume")
    return {"edges":len(edges),"signed_volume_litres_art_only":signed*1000,"zero_area_faces":degenerate}

def make_shell(name,collection,parent,reduced=False,wrong=False):
    # Ordered layers around a hand-authored asymmetrical silhouette.
    # All dimensions are styling, not real-world impact or material simulations.
    ring=[]
    for i,first in enumerate(outline):
        a=Vector(first); b=Vector(outline[(i+1)%len(outline)])
        n=max(2,round((a-b).length/(.023 if reduced else .0098)))
        for j in range(n):
            s=j/n
            point=a.lerp(b,s)
            assert (point-pivot).length>.088
            normal=Vector((b.y-a.y,a.x-b.x)).normalized()
            unbound=math.sin(math.pi*s)*(.0025*math.sin(s*7.+i*8.)+.0031*math.sin(s*19.6-i*3.0))
            if i<=2 or i>=11: unbound*=.36
            ring.append((point+normal*unbound,i,s,normal))
    n=len(ring)
    layers=[(0.,.86),(.09,.936),(.325,.985),(.603,.982),(.805,.966),(1.,.945)] if reduced else [
        (0.,.86),(.042,.899),(.106,.95),(.226,.980),(.329,.994),(.451,.99),
        (.58,.982),(.686,.981),(.793,.968),(.893,.959),(.956,.951),(1.,.945)]
    vv=[];ff=[];ms=[]
    def add(ids,mat):
        ff.append(list(ids));ms.append(mat)
    for l,(height,scale) in enumerate(layers):
        for j,(p,e,s,normal) in enumerate(ring):
            v=pivot+(p-pivot)*scale
            t=ease(height)
            sway=(.0014*math.sin(height*15.5+j*.27)+.0021*math.cos(height*20.-j*.42)
                  +.0025*math.sin(height*29.+j*.74))
            sway*=math.sin(math.pi*t)*(.26 if e<=2 or e>=11 else 1.)
            v+=normal*sway
            h,_=cap_z(v,not wrong)
            height_drift=0 if wrong else math.sin(math.pi*height)*(
                .028*math.sin(j*.50+height*7.0)+.018*math.sin(j*.81-height*13.3))
            z=(height+height_drift)*h
            vv.append((v.x,v.y,z))
        if l:
            for j,(_,e,s,_) in enumerate(ring):
                cast=e<=2 or e>=11 or (e==3 and s<.45)
                if e==3 and height>.62:cast=False
                start=(l-1)*n
                after=l*n
                a,b,c,d=(start+j,start+(j+1)%n,after+(j+1)%n,after+j)
                if (j+l)%2:
                    add((a,b,c),0 if cast else 1);add((a,c,d),0 if cast else 1)
                else:
                    add((a,b,d),0 if cast else 1);add((b,c,d),0 if cast else 1)
    outer0=len(vv)-n
    outline2=[Vector(vv[outer0+j][:2]) for j in range(n)]
    def inside(x,y):
        hit=False
        for a,b in zip(outline2,outline2[1:]+outline2[:1]):
            if (a.y>y)!=(b.y>y) and x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x:
                hit=not hit
        return hit
    def inner_point(q):
        if not inside(q.x,q.y):return False
        for a,b in zip(outline2,outline2[1:]+outline2[:1]):
            edge=b-a
            closest=a+edge*unit((q-a).dot(edge)/edge.length_squared)
            if (q-closest).length<.0034:return False
        return True
    spacing=.027 if reduced else .0094
    pts=list(outline2)
    rng=random.Random(803)
    for j in range(math.ceil(.30/spacing)):
        for i in range(math.ceil(.45/spacing)):
            q=Vector((-.223+spacing*(i+rng.uniform(.11,.92)),
                      -.141+spacing*(j+rng.uniform(.12,.90))))
            if inner_point(q):pts.append(q)
    edge=[(j,(j+1)%n) for j in range(n)]
    # Actual constrained irregular triangulation, not a radial fan under textures.
    coords, edges, faces, old_vert, old_edge, old_face = delaunay_2d_cdt(
        pts,edge,[list(range(n))],1,1e-7,True)
    indices={}
    for index,orig in enumerate(old_vert):
        if len(orig)==1 and orig[0]<n:
            indices[index]=outer0+orig[0]
            continue
        v=coords[index]
        h,broken=cap_z(v,not wrong)
        if not wrong:
            h+=.00185*math.sin(v.x*287.6-v.y*251.8)*(.28+.72*broken)
        indices[index]=len(vv);vv.append((v.x,v.y,h))
    used_cap=0
    for face in faces:
        assert len(face)==3
        a,b,c=[coords[j] for j in face]
        mid=(a+b+c)/3
        # The solver can include triangles spanning the concave profile on
        # the outside of the constraints. Discard those before shell closure.
        if not inside(mid.x,mid.y):continue
        if (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)<0:face=list(reversed(face))
        h,broken=cap_z(mid,False)
        add(tuple(indices[j] for j in face),1 if broken>.51 else 0)
        used_cap+=1
    bottom=len(vv); vv.append((pivot.x,pivot.y,0.))
    for j in range(n):
        add((j,(j-1)%n,bottom),0)
    stats=volume(vv,ff)
    stats.update({"vertices":len(vv),"triangles":len(ff),"cut_triangles":ms.count(1),"irregular_constrained_cap_triangles":used_cap})
    ob=mesh_object(name,vv,ff,ms,collection,parent)
    return ob,vv,ff,ms,stats

# Each clast crosses its sampled binder face: a contained embedding rather than detached beads.
PHI=(1+math.sqrt(5))/2
ico=[(-1,PHI,0),(1,PHI,0),(-1,-PHI,0),(1,-PHI,0),(0,-1,PHI),(0,1,PHI),(0,-1,-PHI),(0,1,-PHI),(PHI,0,-1),(PHI,0,1),(-PHI,0,-1),(-PHI,0,1)]
icof=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
      (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
ico=[Vector(v).normalized() for v in ico]

def seed_inclusions(vv,ff,ms):
    samples=[]
    weights=[]
    for fi,(ids,m) in enumerate(zip(ff,ms)):
        if not m: continue
        a,b,c=[Vector(vv[x]) for x in ids]
        n=(b-a).cross(c-a)
        center=(a+b+c)/3
        if n.length<1e-6 or center.z<.020: continue
        normal=n.normalized()
        weight=n.length*(.63 if normal.z<.20 else 1.)
        weights.append(weight)
        samples.append((a,b,c,normal,fi))
    r=random.Random(420105)
    chosen=[]
    for attempt in range(4500):
        if len(chosen)==232:break
        a,b,c,n,fi=r.choices(samples,weights=weights,k=1)[0]
        t=math.sqrt(r.random());u=r.random()
        seat=a*(1.-t)+b*((1.-u)*t)+c*(t*u)
        ra=.00145+r.random()**2.3*.00815
        if seat.z<.018+ra or any((seat-rec[0]).length<(ra+rec[2])*.86 for rec in chosen):continue
        mineral=r.choices((2,3,4),weights=(39,44,17))[0]
        chosen.append((seat,n,ra,mineral,fi))
    return chosen

def reseat_for_reduced(chosen,vv,ff,ms):
    tree=BVHTree.FromPolygons([Vector(v) for v in vv],ff,all_triangles=True)
    subset=[]
    for i,(seat,n,r,mi,f) in enumerate(chosen):
        hit,n2,f2,d=tree.find_nearest(seat)
        if hit is not None and ms[f2]==1 and d<.012 and n.dot(n2)>.58:
            subset.append((i,hit,n2,r,mi,f2))
    primary=[x for x in subset if x[3]>=.0042 and x[0]%2==0]
    for mat in (2,3,4):
        if not any(x[4]==mat for x in primary):
            primary.append(max((x for x in subset if x[4]==mat),key=lambda z:z[3]))
    subset=[x[1:] for x in primary]
    assert len(subset)>=12
    return subset

def inclusion_object(name,chosen,coll,parent):
    out=[];ff=[];ms=[];review=[]
    for i,(seat,n,r,mi,f) in enumerate(chosen):
        rr=random.Random(i*192+8274)
        t=n.cross(Vector((0.,0.,1.) if abs(n.z)<.87 else (0.,1.,0.))).normalized()
        bt=n.cross(t).normalized()
        ang=rr.uniform(0,TAU)
        tangent=t*math.cos(ang)+bt*math.sin(ang)
        cross=n.cross(tangent).normalized()
        sink=r*.61
        center=seat-n*sink
        off=len(out)
        extrema=[]
        for xyz in ico:
            q=xyz*(.84+rr.random()*.31)
            final=center+tangent*(q.x*r*(1.1-.20*rr.random()))+cross*(q.y*r*.82)+n*(q.z*r*.85)
            out.append(tuple(final))
            extrema.append((final-seat).dot(n))
        assert min(extrema)<0<max(extrema)
        for fids in icof:
            ff.append([j+off for j in fids]);ms.append(mi)
        review.append({"source_face":f,"radius_mm":round(r*1000,4),"lowest_signed_mm":round(min(extrema)*1000,4),
                       "highest_signed_mm":round(max(extrema)*1000,4),"material":style_labels[mi]})
    summary=volume(out,ff)
    ob=mesh_object(name,out,ff,ms,coll,parent)
    return ob,{"vertices":len(out),"triangles":len(ff),"embedded_clasts":len(review),"units":review,**summary}

coll=new_coll("F-CONCRETE-001_Art")
asset=empty("F-CONCRETE-001_Visual_Pivot",coll)
asset["origin_contract"]="base Y=0 in Godot, centered under a seated art chunk; transform identity"
asset["usage"]="original fictional art. not modelled damage, production placement, weapons or dynamic response."
lo0=empty("DetailLOD0",coll,asset)
lo1=empty("ReducedLOD1",coll,asset)
ob,vv,ff,ms,detail_stats=make_shell("CementChunk_LOD0",coll,lo0)
lod,v2,f2,m2,low_stats=make_shell("CementChunk_LOD1",coll,lo1,reduced=True)
chosen=seed_inclusions(vv,ff,ms)
agg,agg_stats=inclusion_object("ExposedAggregate_LOD0",chosen,coll,lo0)
reduced_chosen=reseat_for_reduced(chosen,v2,f2,m2)
agg_low,low_agg_stats=inclusion_object("ExposedAggregate_LOD1",reduced_chosen,coll,lo1)
wrong=new_coll("PROOF_Only_Flat_Control")
control=empty("Proof_Wrong_NoFracture_Relief",wrong)
wrong_o,wv,wf,wm,wrong_stats=make_shell("Wrong_Flat_Binder_No_Clasts",wrong,control,wrong=True)
wrong.hide_render=True
bpy.ops.object.select_all(action="DESELECT")
for o in coll.objects:o.select_set(True)
bpy.context.view_layer.objects.active=asset
bpy.ops.export_scene.gltf(filepath=str(ROOT/"prefab"/"art"/"f_concrete_001.glb"),export_format="GLB",
                         use_selection=True,export_yup=True,export_animations=False,export_extras=True,
                         export_materials="EXPORT")
for obb in (lod,agg_low):
    obb.hide_render=True
    obb.hide_set(True)

# Use a neutral photographic studio key and a grey material override in actual Blender renders.
stage=new_coll("Studio_Not_Exported")
def to_stage(o,target=stage):
    for c in list(o.users_collection):c.objects.unlink(o)
    target.objects.link(o)
def material(label,color,rough):
    m=bpy.data.materials.new(label);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=color;p.inputs["Roughness"].default_value=rough
    m.diffuse_color=color
    return m
proof_clay=material("Proof_Grey_Textureless",(.40,.40,.40,1),.72);proof_clay.use_fake_user=True
wire=material("Proof_Real_Edges_Dark",(.038,.040,.042,1),.81)
floor=material("Proof_Floor_Matte",(.226,.218,.206,1),.86)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.0015))
o=bpy.context.object;to_stage(o);o.name="StudioFloor";o.data.materials.append(floor)
wire_coll=new_coll("PROOF_Only_Wire")
mesh=coll.objects["CementChunk_LOD0"].data.copy()
mesh.materials.clear();mesh.materials.append(wire)
for p in mesh.polygons:p.material_index=0
wob=bpy.data.objects.new("Proof_Actual_Shell_Edges",mesh)
wire_coll.objects.link(wob)
mod=wob.modifiers.new("Proof Only Actual Topology Edges","WIREFRAME");mod.thickness=.00046
wire_coll.hide_render=True

scale_coll=new_coll("PROOF_Only_ReferenceScale")
graphite=material("Scale_Dark",(.068,.069,.068,1),.82)
chalk=material("Scale_Light",(.62,.62,.58,1),.8)
for j in range(10):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(-.225+(j+.5)*.02,-.181,.0018))
    obb=bpy.context.object;to_stage(obb,scale_coll);obb.scale=(.02,.016,.0036)
    obb.data.materials.append(chalk if j%2==0 else graphite)
scale_coll.hide_render=True

world=bpy.data.worlds.new("Neutral Daylight")
scene.world=world;world.use_nodes=True
background=world.node_tree.nodes["Background"]
background.inputs[0].default_value=(.57,.63,.69,1)
background.inputs[1].default_value=.63
def light(label,loc,aim,energy,color,size,kind="AREA"):
    d=bpy.data.lights.new(label,kind);d.energy=energy;d.color=color
    if kind=="AREA":
        d.shape="DISK";d.size=size
    else:d.angle=size
    ob=bpy.data.objects.new(label,d);stage.objects.link(ob);ob.location=loc
    ob.rotation_euler=(Vector(aim)-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob
light("Large_Neutral_Window",(.49,-.87,1.05),(0,0,.03),18.0,(1.,.965,.918),.60)
light("Opposite_Soft_Sky",(-.45,.62,.82),(0,0,.08),12.0,(.86,.92,1.),.69)
light("Glancing_Proof_Key",(.82,-.19,.34),(-.0,.0,.075),.42,(1.,.96,.91),.055,"SUN")
def cam(label,loc,target,lens):
    d=bpy.data.cameras.new(label);d.lens=lens;d.clip_start=.015;d.clip_end=200
    o=bpy.data.objects.new(label,d);stage.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    return o
scene.camera=cam("Material_ThreeQuarter",(.63,-.55,.415),(-.006,.003,.083),54)
cam("Material_Reverse",(-.52,.67,.39),(-.018,.004,.078),52)
cam("Fracture_Clay_Close",(.36,-.337,.245),(.057,-.007,.102),63)
cam("Scale_Seat_Study",(.34,-.64,.54),(-.011,-.034,.038),53)
scene.view_settings.view_transform="AgX"
scene.view_settings.exposure=.14
scene.render.engine="CYCLES";scene.cycles.device="CPU"
scene.cycles.samples=64;scene.cycles.adaptive_min_samples=28;scene.cycles.adaptive_threshold=.014
scene.cycles.use_denoising=False
scene.cycles.max_bounces=6;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3
scene.render.threads_mode="FIXED";scene.render.threads=2
scene.render.resolution_x=960;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene["provenance"]="Original fictional visual sculpture only. No real damage modeling or actual game placement."
scene["scale_reference_m"]=.20
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/"F-CONCRETE-001.blend"),compress=True)
def bbox(v):
    return [[round(fun(x[i] for x in v),7) for i in range(3)] for fun in (min,max)]
(ROOT/"proof"/"source_metrics.json").write_text(json.dumps({
    "scope":"Original art volume; no attempt to model or verify real fracture behavior.",
    "detail":{**detail_stats,"binder_bbox_blender":bbox(vv),"with_aggregate_triangles":detail_stats["triangles"]+agg_stats["triangles"]},
    "reduced":{**low_stats,"binder_bbox_blender":bbox(v2),"with_aggregate_triangles":low_stats["triangles"]+low_agg_stats["triangles"]},
    "cut_aggregate":agg_stats,"reduced_aggregate":low_agg_stats,"wrong_flat":wrong_stats,
    "authoring_reference_m":.20,"art_translation_convention":"Blender x/y/z -> Godot x/z/-y",
},indent=2)+"\n")
