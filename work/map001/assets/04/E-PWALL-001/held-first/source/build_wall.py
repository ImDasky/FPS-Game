"""E-PWALL-001: original, editable game-art wall. Run from Blender 4.3 (see README)."""
import argparse
import json
import hashlib
import math
import struct
import random
import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
parser = argparse.ArgumentParser()
parser.add_argument("--skip-export", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

mats = dict()

def material(label, tex, rough_tex, norm_tex, scale=1., base=(.3,.2,.15,1)):
    m = bpy.data.materials.new(label)
    m.diffuse_color = base
    m.use_nodes = True
    n = m.node_tree.nodes
    p = n["Principled BSDF"]
    p.inputs["Metallic"].default_value = 0
    p.inputs["Roughness"].default_value = .82
    mats[label] = m
    for channel, path, space in (("Base Color", tex, "sRGB"), ("Roughness", rough_tex, "Non-Color"), ("Normal", norm_tex, "Non-Color")):
        if not path:
            continue
        node = n.new("ShaderNodeTexImage")
        node.label = path
        node.image = bpy.data.images.load(str(HERE / "textures" / (path+".png")), check_existing=True)
        node.image.colorspace_settings.name = space
        node.location = (-620, 340 - ["Base Color","Roughness","Normal"].index(channel) * 310)
        if channel == "Normal":
            norm = n.new("ShaderNodeNormalMap")
            norm.inputs["Strength"].default_value = scale
            norm.location = (-260, -260)
            m.node_tree.links.new(node.outputs["Color"], norm.inputs["Color"])
            m.node_tree.links.new(norm.outputs["Normal"], p.inputs["Normal"])
        else:
            m.node_tree.links.new(node.outputs["Color"], p.inputs[channel])
    return m

palette = ["Clay_Red", "Clay_Umber", "Clay_Buff", "Clay_Scorch"]
for label, tex, col in zip(palette, ["clay_red", "clay_umber", "clay_buff", "clay_scorch"],
                           [(0.19,.085,.06,1),(.14,.068,.053,1),(.22,.096,.067,1),(.12,.068,.056,1)]):
    material(label, tex+"_base", "clay_rough", "clay_normal", .55, col)
material("Exposed_Fired_Clay", "fracture_base", "fracture_rough", "fracture_normal", .66, (.32,.17,.13,1))
material("Recessed_Mortar", "mortar_base", "mortar_rough", "mortar_normal", .58, (.073,.07,.06,1))
bench = material("Neutral_Concrete_Stage", "floor_base", "floor_rough", "floor_normal", .5, (.066,.064,.056,1))

states = {}
state_roots = {}
mesh_groups = {}
for name in ("Intact", "Damaged", "Destroyed", "Wrong_FlatCut", "Fragments"):
    coll = bpy.data.collections.new("Art_"+name)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new("Visual_"+name, None)
    coll.objects.link(root)
    root["module"] = "E-PWALL-001"
    root["asset_origin"] = "lower-left exterior module joint"
    root["purpose"] = "abstract fictional art variant; not predictive of physical damage"
    states[name] = coll
    state_roots[name] = root
    for level in ("DetailLOD0", "ReducedLOD1"):
        group = bpy.data.objects.new(f"{name}_{level}", None)
        coll.objects.link(group)
        group.parent = root
        group.hide_render = level == "ReducedLOD1"
        group.hide_viewport = level == "ReducedLOD1"
        mesh_groups[(name, level)] = group

MAT_NAMES = palette + ["Exposed_Fired_Clay", "Recessed_Mortar"]
Q = dict()
COUNT = 26
PITCH = 2.0 / COUNT
Y0 = .002
Y1 = .248
DAMAGE_EDGE = [
    1.945, 1.905, 1.821, 1.701, 1.562, 1.554, 1.481, 1.399,
    1.453, 1.353, 1.424, 1.282, 1.327, 1.249, 1.376, 1.304,
]
LOW_EDGE = [.939,.851,.703,.592,.493,.376,.296,.181]
TWO_PI = 2 * math.pi

def blend(t): return (0 if t <= 0 else 1 if t >= 1 else t*t*(3-2*t))

def new_mesh(coll, name, vertices, faces, uv, mi, asset_id, stats):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vertices, [], faces)
    me.update()
    for label in MAT_NAMES:
        me.materials.append(mats[label])
    layer = me.uv_layers.new(name="PBR_UV")
    for p, slots, coords in zip(me.polygons, mi, uv):
        p.material_index = slots
        p.use_smooth = slots != 4  # soft clay edge normals, real discrete freshly exposed fracture facets
        for index, coord in zip(p.loop_indices, coords):
            layer.data[index].uv = coord
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.parent = mesh_groups[(coll.name.removeprefix("Art_"),
        "ReducedLOD1" if name.endswith("_LOD1") else "DetailLOD0")]
    ob.hide_render = name.endswith("_LOD1")
    ob["physical_primitive"] = "closed meshed cells, not a shading-only wall"
    ob["immutable_asset_id"] = asset_id
    ob["closed_cells"] = int(stats["closed_cells"])
    ob["cut_cells"] = int(stats["cut_cells"])
    return ob

def shell(buf, lo, hi, ident, face_mat, clipped=False, wrong=False, is_bed=False, reduced=False):
    verts, facs, uvs, mis, stats = buf
    rng = random.Random(ident)
    phase = [rng.uniform(0, TWO_PI) for _ in range(12)]
    ax = hi[0] - lo[0]; ay = hi[1] - lo[1]; az = hi[2] - lo[2]
    # Boundary grids share all boundary vertices. Real two-sided skin and real volume.
    if reduced:
        gx = [0,.04,.51,.96,1]
        gy = [0,.040,.48,.96,1]
        gz = [0,.11,.48,.89,1]
    else:
        gx = [0,.024,.09,.278,.480,.732,.91,.976,1]
        gy = [0,.018,.055,.185,.36,.58,.765,.943,.982,1]
        gz = [0,.071,.215,.390,.630,.833,.932,1]
    if is_bed and not clipped:
        gx = [0, 1]; gy = [0,.5,1]; gz = [0,.35,.70,1]
    # Meshed fillet bounds expressed in art metres, never physical wall simulations.
    bevel = .0023 if is_bed else .0033 + rng.random() * .0017
    amp = .0011 + rng.random() * .0017
    warp = (.002 + rng.random()*.0016) * (0 if is_bed else 1)
    # Art-only hand-cut shape variation at the front and rear, driven by stock ID.
    chip_bias = int(rng.random()>.46)
    chip_center = rng.uniform(.11,.89)
    chip_halfspan = rng.uniform(.072,.158)
    chip_amount = rng.uniform(.004,.011) if rng.random()>.30 and not is_bed else 0.
    rear_chip_center = rng.uniform(.20,.85)
    rear_chip_amount = chip_amount*.42
    roll = rng.uniform(-.0031,.0031) if not is_bed else 0.
    local = {}; start = len(verts)
    sizes = (len(gx),len(gy),len(gz))
    frac_lo = float("inf"); frac_hi = -float("inf")
    for i,u in enumerate(gx):
        for j,v in enumerate(gy):
            for k,w in enumerate(gz):
                if not (i in (0,sizes[0]-1) or j in (0,sizes[1]-1) or k in (0,sizes[2]-1)):
                    continue
                p = [u*ax, v*ay, w*az]
                raw = [ax,ay,az]
                c = [min(max(x,bevel),lim-bevel) if lim > bevel*2 else lim*.5 for x,lim in zip(p,raw)]
                delta = [x-y for x,y in zip(p,c)]
                norm = math.sqrt(sum(x*x for x in delta))
                if norm > bevel:
                    p = [y + x / norm * bevel for x,y in zip(delta,c)]
                # Keep shared external module envelope and exact intact stock identity.
                p[1] += warp * math.sin(math.pi*v) * (math.cos(u*13.1+phase[0]) + .32*math.sin(w*10.8+phase[1]))
                p[1] += amp * (1 if not is_bed else .44) * math.sin(math.pi*u) * math.sin(math.pi*w) * (math.sin(u*18. + w*15. + phase[2]) + .55*math.sin(u*31. - w*13.+phase[3]))
                p[2] += (amp*.63 if not is_bed else .0005)* math.sin(math.pi*u)* math.sin(math.pi*v)* math.sin(u*10. + v*14. + phase[4])
                if is_bed:
                    p[1] += (.00125+ .0011*math.sin(u*20.4+w*13.+phase[7]))*math.sin(u*48.+phase[6])
                else:
                    border = (w if chip_bias else 1.-w) ** 7
                    shape = blend(1.-abs(u-chip_center)/chip_halfspan) * border
                    rear_shape = blend(1.-abs(u-rear_chip_center)/chip_halfspan) * (1.-border*.80)
                    face_chip = chip_amount * shape * (1.-v) ** 11
                    rear_chip = rear_chip_amount * rear_shape * v ** 11
                    p[1] += face_chip - rear_chip
                    p[2] += (face_chip*(.72 if not chip_bias else -.72)
                             + rear_chip*.19 + roll*(u-.5))
                if clipped:
                    # Offset the end in a sufficiently wide, order-preserving region.
                    # taper derivative <= 1.5/.59; limiting inward displacement
                    # to 0.32*ax maintains a strictly positive extent derivative.
                    flank = blend((p[0]/ax-.41)/.59)
                    cross = (
                        -.014 + .011*math.sin(v*6.4 + phase[5])
                        + .011*math.sin(v*17.9+w*9.0+phase[6])
                        + .0072*math.cos(v*34.-w*11.1+phase[7])
                        + .0044*math.sin(v*46.+w*20.3+phase[8])
                        + .006*math.sin(w*10.6+phase[9]) + .0054 * (w-.5)
                    )
                    if wrong:
                        p[0] = ax-.010 if i==sizes[0]-1 else p[0]-.010*flank
                    else:
                        p[0] += flank * min(.017, max(-min(.046,ax*.32),cross))
                if clipped and i == sizes[0]-1:
                    frac_lo = min(frac_lo,p[0]+lo[0]); frac_hi=max(frac_hi,p[0]+lo[0])
                local[i,j,k] = len(verts)
                # No primitive extends beyond its snap footprint, even chipped end caps.
                verts.append(tuple(round(min(limit,max(0.,m+x)),7) for m,x,limit in zip(lo,p,(2.,.25,2.))))
    specs = [(0, 1, 2, 0, True), (0,1,2,sizes[0]-1,False),
             (1, 0, 2, 0, False), (1,0,2,sizes[1]-1,True),
             (2, 0, 1, 0, True), (2,0,1,sizes[2]-1,False)]
    edge_used = Counter()
    for axis,s,t,plane,rev in specs:
        for a in range(sizes[s]-1):
            for b in range(sizes[t]-1):
                corners = ((a,b),(a+1,b),(a+1,b+1),(a,b+1))
                if rev:
                    corners = corners[::-1]
                ids = []
                for ii,jj in corners:
                    key = [0,0,0]; key[axis]=plane; key[s]=ii; key[t]=jj
                    ids.append(local[tuple(key)])
                expose = clipped and axis==0 and plane==sizes[0]-1 and not is_bed
                # Broken surfaces are triangular facets and survive a clay override.
                poly_list = ([ids[0],ids[1],ids[2]],[ids[0],ids[2],ids[3]]) if expose and not wrong else (ids,)
                for poly in poly_list:
                    facs.append(poly)
                    for x,y in zip(poly,poly[1:]+poly[:1]):
                        edge_used[tuple(sorted((x,y)))] += 1
                    mul = (5.1 if expose else 1.21 if is_bed else 1.56)
                    uvs.append([(verts[q][s]*mul + phase[10]/TWO_PI,
                                 verts[q][t]*mul + (phase[11]/TWO_PI if axis==0 else 0.))
                                for q in poly])
                    mis.append(4 if expose and not wrong else face_mat)
                    if expose:
                        stats["cut_polygons"] += 1
    if set(edge_used.values()) != {2}:
        raise ValueError(("nonmanifold",ident))
    if len(verts)==start:
        raise ValueError(("empty",ident))
    stats["closed_cells"] += 1
    if clipped:
        # Guard for folded rings, which can still have closed topological connectivity.
        min_gap = min(
            x2-x1
            for j in range(sizes[1]) for k in range(sizes[2])
            for xs in [[verts[local[i,j,k]][0] for i in range(sizes[0]) if (i,j,k) in local]]
            for x1,x2 in zip(xs,xs[1:])
        )
        if min_gap < -1e-7:
            raise ValueError(("folded end ring",ident,min_gap))
        stats["min_axial_spacing_m"].append(round(min_gap,7))
    if clipped and not is_bed:
        stats["cut_cells"] += 1
        stats["cut_ranges_m"].append(round(frac_hi-frac_lo,6))
    # Byte-level original stock comparisons use all actual positions, not a source claim.
    d=hashlib.sha256()
    for q in verts[start:]:
        d.update(struct.pack("<3f",*q))
    return d.hexdigest()

def buffer():
    return [],[],[],[],{"closed_cells":0,"cut_cells":0,"cut_polygons":0,"cut_ranges_m":[],"min_axial_spacing_m":[]}

def finish_buffer(buf, coll, name,id):
    vv,ff,uv,mi,st=buf
    if not vv: return None
    st["vertices"],st["polygons"]=len(vv),len(ff)
    return new_mesh(coll,name,vv,ff,uv,mi,id,st)

def asset(variant, reduced=False):
    suffix = "_LOD1" if reduced else ""
    coll=states[variant]
    broken = variant in ("Damaged","Wrong_FlatCut")
    is_remnant = variant=="Destroyed"
    group_rec=[]
    beds=buffer()
    for row in range(COUNT):
        zlow=row*PITCH
        zup=(row+1)*PITCH
        edge = DAMAGE_EDGE[row-10] if broken and row >=10 else 2.
        if is_remnant:
            if row>=len(LOW_EDGE)+3: break
            edge=LOW_EDGE[row-3] if row>=3 else 2.
        bricks=buffer()
        stock=[]
        xstep=.2218
        xstart = -xstep*.50 if row%2 else 0.
        for j in range(11):
            rb=random.Random(17301+row*31+j)
            center_reveal=.0098+rb.uniform(-.00165,.00165)
            jolt=0 if j==0 else rb.uniform(-.0055,.0055)
            x0=max(0.,xstart+j*xstep+center_reveal*.5+jolt)
            x1=min(2.,xstart+(j+1)*xstep-center_reveal*.5+jolt)
            if x0>.0 and x0<.007: x0=0.
            if x1>1.990: x1=2.
            if x1 - x0 < .031 or x0>=edge:
                continue
            clipped = x1 > edge + .011
            if edge-x0 < .083 and clipped: continue
            x1=min(x1,edge)
            h=0.0069+rb.uniform(-.0014,.0014)
            dz=rb.uniform(-.001, .001)
            z0=0 if row==0 else zlow+h*.50+dz
            z1=2 if row==COUNT-1 else zup-h*.5+dz
            y0=Y0+rb.uniform(0,.0052)
            y1=Y1-rb.uniform(0,.0052)
            cohort=rb.choices(range(4),weights=(59,23,14,4))[0]
            ident=4000+29*row+j
            digest=shell(bricks,(x0,y0,z0),(x1,y1,z1),ident,cohort,clipped,variant=="Wrong_FlatCut",reduced=reduced)
            stock.append([ident,round(x0,6),round(x1,6),cohort,clipped,digest])
        if not stock: continue
        actual_lim = stock[-1][2]
        # Bed is solid behind the recessed joint face, never stretched across open air.
        bed_end=max(.082, actual_lim- (.010 if edge==2. else .039))
        shell(beds,(0.,.016,zlow),(bed_end,.234,zup),10011+row,5,
              clipped=edge!=2.,wrong=variant=="Wrong_FlatCut", is_bed=True,reduced=reduced)
        rec = bricks[4]
        group_rec.append({"row":row,"first_m":round(zlow,6),"top_m":round(zup,6),"stock":stock,
                          "min_supported_x_m":round(bed_end,6), **rec,
                          "vertices":len(bricks[0]),"polygons":len(bricks[1])})
        finish_buffer(bricks,coll,f"{variant}_Course_{row:02d}{suffix}",f"course-{row:02d}")
    finish_buffer(beds,coll,f"{variant}_Recessed_Beds{suffix}","bed-stack")
    return {"course":group_rec,"beds":beds[4]}

def make_fragments():
    for i,(x,y,z) in enumerate(((.172,.103,.057),(.134,.121,.052),(.108,.135,.056),(.142,.094,.049))):
        buf = buffer()
        shell(buf,(0,0,0),(x,y,z),9150+i,i%3,True,reduced=False)
        ob=finish_buffer(buf,states["Fragments"],f"Fragment_{i:02d}",f"inert-{i}")
        mid = Vector((x*.5,y*.5,z*.5))
        for vert in ob.data.vertices:
            vert.co-=mid
        ob["nominal_extent_blender_xyz_m"]= [x, y, z]

Q["Intact"]=asset("Intact")
Q["Damaged"]=asset("Damaged")
Q["Destroyed"]=asset("Destroyed")
Q["Wrong_FlatCut"]=asset("Wrong_FlatCut")
for state in ("Intact","Damaged","Destroyed"):
    Q[state+"_LOD1"]=asset(state,reduced=True)
make_fragments()

def export_variant(variant):
    # Editable names and identity parent retained. Visual-only; collision is authored in Godot.
    bpy.ops.object.select_all(action="DESELECT")
    for o in states[variant].objects:
        was_hidden=o.hide_viewport
        if was_hidden: o.hide_viewport=False
        o.select_set(True)
    bpy.context.view_layer.objects.active=state_roots[variant]
    bpy.ops.export_scene.gltf(filepath=str(ROOT/"prefab"/"art"/f"epwall_{variant.lower()}.glb"),
                             export_format="GLB",use_selection=True,export_apply=False,
                             export_yup=True, export_animations=False, export_cameras=False,
                             export_lights=False, export_extras=True, export_image_format="AUTO")

if not args.skip_export:
    for variant in ("Intact","Damaged","Destroyed","Fragments"):
        export_variant(variant)

# Save an editable review scene with optically neutral surround, no external imagery.
stage = bpy.data.collections.new("Stage_Not_Exported")
scene.collection.children.link(stage)

def move_to_stage(o):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    stage.objects.link(o)

def plane(label, loc, size, material):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    o=bpy.context.object; o.name=label
    move_to_stage(o)
    for p in o.data.uv_layers.active.data:
        p.uv *= size*.91
    o.data.materials.append(material)
    return o

plane("Stage_Floor_Not_Prefab",(1,0,-.0011),26,bench)

# Smooth curved neutral studio background. It is never exported in any asset GLB.
backmat=bpy.data.materials.new("Stage_Background_Not_Prefab")
backmat.use_nodes=True
p=backmat.node_tree.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value=(.17,.18,.18,1)
p.inputs["Roughness"].default_value=.85
rings=[(7.0,.001),(7.6,.007),(8.1,.112),(8.65,.38),(9.14,.77),
       (9.48,1.27),(9.64,1.78),(9.68,2.45),(9.68,5.9)]
vv=[(1+math.cos(TWO_PI*i/72)*radius,math.sin(TWO_PI*i/72)*radius,z)
    for radius,z in rings for i in range(72)]
ff=[(row*72+i,(row+1)*72+i,(row+1)*72+(i+1)%72,row*72+(i+1)%72)
    for row in range(len(rings)-1) for i in range(72)]
me=bpy.data.meshes.new("Stage_Cyclorama")
me.from_pydata(vv,[],ff); me.update()
for f in me.polygons: f.use_smooth=True
o=bpy.data.objects.new("Stage_Cyclorama_Not_Prefab",me)
stage.objects.link(o)
o.data.materials.append(backmat)
clay=bpy.data.materials.new("Proof_Clay_Grey_No_Maps")
clay.diffuse_color=(.43,.43,.43,1); clay.use_nodes=True; clay.use_fake_user=True
p=clay.node_tree.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value=(.43,.43,.43,1)
p.inputs["Roughness"].default_value=.76

world = bpy.data.worlds.new("Overcast_Coastal_Study")
scene.world=world
world.use_nodes=True
background=world.node_tree.nodes["Background"]
background.inputs[0].default_value=(.28,.35,.45,1)
background.inputs[1].default_value=.43

def light(name, kind, loc, target, energy, color, size):
    data=bpy.data.lights.new(name,kind)
    data.energy=energy; data.color=color
    if kind=="AREA": data.shape="DISK"; data.size=size
    else: data.angle=size
    ob=bpy.data.objects.new(name,data)
    stage.objects.link(ob); ob.location=loc
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob

light("Grazing Sun Key","SUN",(4.4,-2.7,2.33),(1.1,0,1.13),2.0,(1.,.929,.829),.028)
light("Large Cool Rebound","AREA",(-2.75,-1.7,3.8),(1.1,0,.9),218,(.79,.866,1.),4.)
light("Soft Back Edge","AREA",(3.95,2.7,3.05),(1.17,0,1.12),173,(1.,.945,.865),2.6)

def camera(name,loc,target,focal):
    d=bpy.data.cameras.new(name); d.lens=focal; d.clip_start=.04; d.clip_end=120
    ob=bpy.data.objects.new(name,d); stage.objects.link(ob); ob.location=loc
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob

scene.camera=camera("Matched_Standing_Exterior",(3.58,-4.59,1.55),(1.00,.13,.995),59)
camera("Break_Edge_Volume_Close",(2.25,-1.59,1.55),(1.397,.123,1.420),70)
camera("Reverse_Raking_Interior",(3.31,3.75,1.55),(1.05,.13,.998),56)
camera("Remnant_Standing",(2.93,-4.24,1.55),(.95,.12,.50),67)
scene.view_settings.view_transform="AgX"
scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.samples=64
scene.cycles.adaptive_threshold=.012
scene.cycles.use_denoising=False
scene.cycles.max_bounces=7
scene.cycles.diffuse_bounces=3
scene.cycles.glossy_bounces=3
scene.render.resolution_x=1152; scene.render.resolution_y=864
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.film_transparent=False
scene.render.threads_mode="FIXED"; scene.render.threads=2

for name,coll in states.items():
    coll.hide_render=name!="Damaged"
    coll.hide_viewport=name!="Damaged"
    group=mesh_groups[(name,"ReducedLOD1")]
    group.hide_viewport=False
    for ob in group.children:
        ob.hide_set(True)
scene["review_scope"]="Detached fictional art; render plates are Blender, not game or hardware evidence."
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"E-PWALL-001.blend"),compress=True)

manifest={
    "schema":"fictional-wall-source-metrics-v1", "module":"E-PWALL-001", "seed":1917,
    "blender_space":"X bay / Y depth / Z up; exterior at minus Y",
    "godot_space":"X bay / Y up / Z forward; exterior at plus Z",
    "meters":{"width":2,"height":2,"thickness":.25,"course_pitch":PITCH,"facing_standing_eye":1.55},
    "provenance":"original authored meshed clay, mortar and PBR; no photogrammetry or external material files",
    "states":Q}
(ROOT/"proof"/"source_metrics.json").write_text(json.dumps(manifest,indent=2) + "\n")
