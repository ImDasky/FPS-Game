"""Original fictional brick fragment, closed irregular surface. No real fracture model."""
import collections,json,math,random
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

S=Path(__file__).resolve().parent
ROOT=S.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scan=json.loads((S/"scan_isolation.json").read_text())
regions=scan["isolated_regions"]
mins=(-.073,-.049,.0025)
maxs=(.074,.049,.0655)
axes=(.147,.098,.063)
RIM=.00235
palette=[]
for label,short,normal_strength in (("Bricks085_Fired_Exterior","scan",.47),
                                     ("Original_Exposed_Ceramic","cut",.61),
                                     ("Original_Clinging_Mortar","mortar",.55)):
    mat=bpy.data.materials.new(label);mat.use_nodes=True
    n=mat.node_tree.nodes
    b=n["Principled BSDF"];b.inputs["Metallic"].default_value=0
    for field,kind in (("Base Color","color"),("Normal","normal"),("Roughness","rough")):
        tex=n.new("ShaderNodeTexImage")
        tex.label=short+"_"+kind
        tex.image=bpy.data.images.load(str(S/"textures"/(short+"_"+kind+".png")),check_existing=True)
        tex.image.colorspace_settings.name="sRGB" if kind=="color" else "Non-Color"
        tex.location=(-600,220 if kind=="color" else -80 if kind=="rough" else -350)
        if field=="Normal":
            nm=n.new("ShaderNodeNormalMap");nm.inputs["Strength"].default_value=normal_strength
            nm.location=(-270,-340)
            mat.node_tree.links.new(tex.outputs["Color"],nm.inputs["Color"])
            mat.node_tree.links.new(nm.outputs["Normal"],b.inputs[field])
        else:mat.node_tree.links.new(tex.outputs["Color"],b.inputs[field])
    palette.append(mat)

def smooth(s):
    s=max(0.,min(1.,s));return s*s*(3-2*s)
def f_a(x):return min(1.,max(0.,x))
def coll(name):
    p=bpy.data.collections.new(name);scene.collection.children.link(p);return p
def empty(name,collection,parent=None):
    o=bpy.data.objects.new(name,None);collection.objects.link(o);o.parent=parent
    return o

def f(a):
    cu,cv=a
    x=cu*31.; y=(1.-cv)*15.
    i=min(30,int(x)); j=min(14,int(y))
    return i,j,x-i,y-j
def sampled(name,ab):
    i,j,x,y=f(ab)
    q=regions[name]["local_height_normalized"]
    return (q[j][i]*(1.-x)+q[j][i+1]*x)*(1.-y)+(q[j+1][i]*(1.-x)+q[j+1][i+1]*x)*y

def source_plane(u,v,w):
    if max(abs(v-.5),abs(w-.5))<.499999:
        return "heel",(v,w)
    if v<1e-5:return "front",(u,w)
    if v>1-1e-5:return "back",(1.-u,w)
    if w<1e-5:return "bottom",(u,v)
    return "top",(u,1.-v)

POCKETS=[(.153,.26,.064,.090,.0036),(.278,.48,.073,.055,.0046),
         (.367,.71,.078,.099,.0054),(.575,.32,.085,.081,.0039),
         (.528,.55,.048,.047,.0025),(.702,.74,.067,.069,.0049),
         (.873,.50,.073,.096,.0039),(.818,.20,.095,.072,.0035),
         (.229,.84,.047,.095,.0036),(.437,.18,.044,.064,.0027),
         (.622,.12,.056,.069,.0030),(.934,.79,.044,.079,.0026)]
def cutoff(v,w,wrong):
    # Asymmetrical broad split, two short separated returns instead of regular ribs or shelves.
    diagonal=v-.45+.34*(w-.47)+.09*math.sin(w*5.3+.57)
    foundation=(.0082*(2*smooth((diagonal+.10)/.22)-1)
                -.0084*smooth((w-.39+.23*v)/.31)
                -.0056*math.sin(v*4.89+w*2.2+.13)+.0033*math.sin(v*8.6-w*3.2))
    if wrong:return foundation
    micro=(.00165*math.sin(v*29.2+w*8.7+.40)+.00112*math.sin(v*44.7-w*28.2+.56)
           +.00062*math.sin(v*77.3+w*61.8))
    mark=0
    for y,z,a,b,d in POCKETS:
        r=math.hypot((v-y)/a,(w-z)/b)
        mark+=d*smooth(1.-r)
    # Isolated geometry wear pockets. The surrounding cap still follows the same broad split.
    ridge=.0045*smooth(1.-math.hypot((v-.72)/.12,(w-.50)/.157))
    ridge-=.0041*smooth(1.-math.hypot((v-.38)/.109,(w-.41)/.143))
    return foundation+micro-mark+ridge

def body_point(unit,wrong):
    u,v,w=unit
    base=[lo+n*q for lo,n,q in zip(mins,axes,unit)]
    cp=[min(hi-RIM,max(lo+RIM,x)) for lo,hi,x in zip(mins,maxs,base)]
    diff=[x-y for x,y in zip(base,cp)]
    ln=math.sqrt(sum(a*a for a in diff))
    if ln>RIM:
        base=[y+x*RIM/ln for x,y in zip(diff,cp)]
    flank=smooth(((base[0]-mins[0])/axes[0]-.31)/.69)
    base[0]+=flank*cutoff(v,w,wrong)
    name,uv=source_plane(u,v,w)
    skin=0 if wrong else sampled(name,uv)*.00176
    if name=="front":
        base[1]-=skin
    elif name=="back":
        base[1]+=skin
    elif name=="top":
        base[2]+=skin
    elif name=="bottom":
        base[2]-=skin
    elif u<1e-5:
        base[0]-=skin
    # A localized outside edge spall, not a repeating manufactured pattern.
    if not wrong and u<.73:
        slug=.0031*smooth(1.-math.hypot((u-.238)/.13,(w-.85)/.22))*(1.-v)**16
        base[1]+=slug
        base[2]-=.30*slug
    return tuple(base)

def validate(v,f):
    ec=collections.Counter(); vv=0;deg=0
    for ids in f:
        for a,b in zip(ids,ids[1:]+ids[:1]):ec[tuple(sorted((a,b)))]+=1
        a=Vector(v[ids[0]])
        for b,c in zip(ids[1:-1],ids[2:]):
            d,e=Vector(v[b]),Vector(v[c])
            vv+=a.dot(d.cross(e))/6
            deg+=(d-a).cross(e-a).length<1e-11
    assert set(ec.values())=={2} and vv>0 and deg==0
    return {"vertices":len(v),"faces":len(f),"edges":len(ec),"closed":True,"signed_liters_art_only":vv*1000,"degenerates":deg}

def exterior_uv(name,a):
    l,bot,r,top=regions[name]["pixels"]
    x,y=a
    return (l+(r-l)*f_a(x))/2048.,1.-(bot+(top-bot)*(1.-f_a(y)))/1024.

def geometry(name,reduced,wrong,group,parent):
    bank={}; vv=[]; ff=[]; uv=[]; which=[]; source={}
    steps=(11,8,7) if reduced else (17,15,12)
    # Deterministic same rim samples on neighboring faces, irregular interiors per face.
    tabs=[]
    for axis,n in enumerate(steps):
        vals=[0.]
        for i in range(1,n):
            q=i/n
            vals.append(q+.15/n*math.sin(i*2.66+axis*2.13))
        tabs.append(vals+[1.])
    counts={}
    for normal,j,k in ((0,1,2),(1,0,2),(2,0,1)):
        for side in (0,1):
            ring=[(i,0) for i in range(steps[j])]+[(steps[j],i) for i in range(steps[k])]+[
                (i,steps[k]) for i in range(steps[j],0,-1)]+[(0,i) for i in range(steps[k],0,-1)]
            xy=[Vector((tabs[j][a],tabs[k][b])) for a,b in ring]
            edges=[(i,(i+1)%len(ring)) for i in range(len(ring))]
            rrr=random.Random(normal*99+side*436+811)
            den=1 if reduced else 2
            for a in range(steps[j]*den):
                for b in range(steps[k]*den):
                    aa=(a+rrr.uniform(.12,.87))/(steps[j]*den)
                    bb=(b+rrr.uniform(.13,.88))/(steps[k]*den)
                    if .024<aa<.976 and .024<bb<.976:xy.append(Vector((aa,bb)))
            c,e,faces,orig,_,_=delaunay_2d_cdt(xy,edges,[list(range(len(ring)))],1,1e-8,True)
            indices=[]
            for i,xy in enumerate(c):
                face_unit=[0.,0.,0.]
                face_unit[normal]=float(side)
                ix=orig[i][0] if len(orig[i])==1 else -1
                if 0<=ix<len(ring):
                    a,b=ring[ix];face_unit[j]=tabs[j][a];face_unit[k]=tabs[k][b]
                    key=tuple(face_unit)
                    if key not in bank:
                        bank[key]=len(vv);vv.append(body_point(face_unit,wrong));source[len(vv)-1]=tuple(face_unit)
                    indices.append(bank[key])
                else:
                    face_unit[j],face_unit[k]=tuple(xy)
                    indices.append(len(vv));vv.append(body_point(face_unit,wrong));source[len(vv)-1]=tuple(face_unit)
            flip = (normal!=1 and not side) or (normal==1 and side)
            face_name=("heel" if normal==0 else ("front" if not side else "back") if normal==1 else ("bottom" if not side else "top"))
            for face in faces:
                a,b,cc=(c[z] for z in face)
                cross=(b.x-a.x)*(cc.y-a.y)-(b.y-a.y)*(cc.x-a.x)
                if (cross<0.)!=flip:face=list(reversed(face))
                ids=[indices[z] for z in face]
                assert len(set(ids))==3
                which.append(1 if normal==0 and side else 0)
                ff.append(ids)
                coords=[]
                for z in face:
                    s,t=c[z]
                    if normal==0 and side:
                        coords.append((s*.72+t*.20,t*.82-s*.12))
                    else:
                        coords.append(exterior_uv(face_name,(1.-s if face_name=="back" else s,1.-t if face_name=="top" else t)))
                uv.append(coords)
            counts[f"{normal}/{side}"]=len(faces)
    stats=validate(vv,ff)
    cap=[x for x,p in source.items() if p[0]==1.]
    cap_tip_samples=[[vv[i][0],source[i][1],source[i][2]] for i in cap]
    stats["cut_tip_depth_mm"]=round(1000*(max(v[0] for v in cap_tip_samples)-min(v[0] for v in cap_tip_samples)),3)
    stats["bbox_blender"]=[[round(fn(v[j] for v in vv),8) for j in range(3)] for fn in (min,max)]
    stats["faces_per_surface"]=counts
    me=bpy.data.meshes.new(name);me.from_pydata(vv,[],ff);me.update()
    for m in palette:me.materials.append(m)
    uvl=me.uv_layers.new(name="ExactAtlasIsolation")
    for fi,f in enumerate(me.polygons):
        f.material_index=which[fi]
        f.use_smooth=True
        for i,coord in zip(f.loop_indices,uv[fi]):uvl.data[i].uv=coord
    if hasattr(me,"set_sharp_from_angle"):me.set_sharp_from_angle(angle=math.radians(36))
    ob=bpy.data.objects.new(name,me);group.objects.link(ob);ob.parent=parent
    ob["role"]="Fictional solid original brick fragment; scanned intact face finish, original broken interior"
    return ob,stats

def mortar(name,group,parent,reduced=False):
    contour=[(-.069,-.035),(-.053,-.045),(-.033,-.036),(-.014,-.041),
             (.003,-.026),(.010,-.011),(-.011,-.009),(-.027,.002),
             (-.046,-.008),(-.069,-.017)]
    # Closed patch intersecting the brick heel/bottom. Contact, not a detached prop.
    obxy=contour[::2] if reduced else contour
    vv=[];ff=[]
    for layer,h in enumerate((0.,.0038,.0090)):
        scale=(.84,1.,.89)[layer]
        for i,(x,y) in enumerate(obxy):
            zz=h + (.0008+.0022*(i%3)/2 if layer==2 else .0003*((i+layer)%3))
            vv.append((-.024+(x+.024)*scale,-.024+(y+.024)*scale,zz))
    n=len(obxy)
    for layer in range(2):
        for i in range(n):
            a=layer*n+i; b=layer*n+(i+1)%n
            ff.extend(([a,b,b+n],[a,b+n,a+n]))
    bot,top=len(vv),len(vv)+1
    vv.extend([(-.024,-.024,0.),(-.024,-.024,.0103)])
    for i in range(n):
        ff.extend(([i,(i-1)%n,bot],[2*n+i,2*n+(i+1)%n,top]))
    # Input contour deliberately oriented CCW; verify actual packed volume.
    stats=validate(vv,ff)
    me=bpy.data.meshes.new(name);me.from_pydata(vv,[],ff);me.update();me.materials.append(palette[2])
    uv=me.uv_layers.new(name="MortarUV")
    for poly in me.polygons:
        poly.use_smooth=True
        for j,k in zip(poly.loop_indices,poly.vertices):
            q=me.vertices[k].co
            uv.data[j].uv=(q.x*17.3+q.y*8.1,q.y*22.9+q.z*21.1)
    ob=bpy.data.objects.new(name,me);group.objects.link(ob);ob.parent=parent
    return ob,stats

art=coll("F-BRICK-001_Art")
root=empty("F-BRICK-001_Visual_Pivot",art)
root["shape"]="Single closed fictional fired clay fragment with one physically seated residue patch."
h=empty("DetailLOD0",art,root);l=empty("ReducedLOD1",art,root)
main,stats=geometry("BrickChip_LOD0",False,False,art,h)
low,lstats=geometry("BrickChip_LOD1",True,False,art,l)
res,res_stats=mortar("Old_Mortar_Heel_LOD0",art,h)
lr,lr_stats=mortar("Old_Mortar_Heel_LOD1",art,l,True)
control=coll("PROOF_Only_Smooth_Control")
wr=empty("Proof_Smooth_Control",control)
wmain,wrstats=geometry("Wrong_Smooth_No_Local_Relief",False,True,control,wr)
wm,wmstats=mortar("Wrong_Mortar_Same",control,wr)
control.hide_render=True
bpy.ops.object.select_all(action="DESELECT")
for o in art.objects:o.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(ROOT/"prefab"/"art"/"f_brick_001.glb"),export_format="GLB",
                         use_selection=True,export_yup=True,export_animations=False,export_extras=True)
for o in (low,lr):
    o.hide_render=True;o.hide_set(True)

stage=coll("Studio_Not_Exported")
wire_coll=coll("PROOF_Only_Wire")
scale_coll=coll("PROOF_Only_ReferenceScale")
def m(label,color,rough):
    a=bpy.data.materials.new(label);a.use_nodes=True
    n=a.node_tree.nodes["Principled BSDF"];n.inputs["Base Color"].default_value=color
    n.inputs["Roughness"].default_value=rough
    return a
clay=m("Proof_Grey_Textureless",(.40,.40,.40,1),.76);clay.use_fake_user=True
wirecolor=m("Proof_Real_Edges_Dark",(.030,.035,.042,1),.8)
floorcolor=m("Studio_Neutral",(.23,.222,.21,1),.83)
dark=m("Scale_Dark",(.05,.052,.056,1),.84)
light=m("Scale_Light",(.64,.61,.58,1),.72)
def into(obj,c):
    for b in list(obj.users_collection):b.objects.unlink(obj)
    c.objects.link(obj)
bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.00055))
env=bpy.context.object;into(env,stage);env.name="StudioFloor";env.data.materials.append(floorcolor)
wm=main.data.copy();wm.materials.clear();wm.materials.append(wirecolor)
for face in wm.polygons:face.material_index=0
w=bpy.data.objects.new("Actual_Topology_Fragment_Wire",wm);wire_coll.objects.link(w)
w.modifiers.new("Real Wire Edges Render Only","WIREFRAME").thickness=.00021
wire_coll.hide_render=True
for i in range(10):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(-.079+(i+.5)*.01,-.073,.00055))
    o=bpy.context.object;into(o,scale_coll);o.scale=(.01,.009,.0011)
    o.data.materials.append(light if i%2==0 else dark)
scale_coll.hide_render=True
world=bpy.data.worlds.new("Daylight_Studio");scene.world=world;world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.56,.62,.69,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.56
def lum(name,loc,target,energy,color,size,kind="AREA"):
    d=bpy.data.lights.new(name,kind);d.energy=energy;d.color=color
    if kind=="AREA":d.shape="DISK";d.size=size
    else:d.angle=size
    o=bpy.data.objects.new(name,d);stage.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    return o
lum("Window_Key",(.19,-.23,.35),(0,0,.03),3.4,(1.,.965,.923),.21)
lum("Cool_Bounce",(-.21,.25,.24),(0,0,.028),2.1,(.87,.94,1.),.246)
lum("Glancing_Proof_Key",(.28,-.069,.16),(.05,0,.04),.55,(1.,.965,.925),.035,"SUN")
def camera(name,loc,target,f):
    d=bpy.data.cameras.new(name);d.lens=f;d.clip_start=.008;d.clip_end=100
    o=bpy.data.objects.new(name,d);stage.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    return o
scene.camera=camera("Material_ThreeQuarter",(.221,-.24,.161),(.007,0,.031),52)
camera("Material_Reverse",(.191,.239,.138),(.0,0,.03),52)
camera("Fracture_Clay_Close",(.135,-.121,.105),(.049,-.002,.033),53)
camera("Scale_Seat_Study",(.100,-.277,.192),(.006,-.017,.025),52)
scene.view_settings.view_transform="AgX";scene.view_settings.exposure=.12
scene.render.engine="CYCLES";scene.cycles.device="CPU"
scene.cycles.samples=64;scene.cycles.adaptive_min_samples=28;scene.cycles.adaptive_threshold=.015
scene.cycles.use_denoising=False
scene.cycles.max_bounces=6
scene.render.threads_mode="FIXED";scene.render.threads=2
scene.render.resolution_x=960;scene.render.resolution_y=720
scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG"
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(S/"F-BRICK-001.blend"),compress=True)
(ROOT/"proof"/"source_metrics.json").write_text(json.dumps({"detail":stats,"reduced":lstats,"wrong":wrstats,
 "adhesive_mortar_heel_detail":res_stats,"adhesive_mortar_heel_reduced":lr_stats,
 "source_texture_used":"ambientCG Bricks085 original UV-isolated exterior atlas only. Broken face and mortar are authored.",
 "maks_published_authored_scan_skin_relief_mm":1.76,"scale_reference_m":.10,
 "scope":"original closed fictional art shape, no real material damage simulation"},indent=2)+"\n")
