"""F01-02: one detached, procedural Blender visibility fixture; no Relay assets."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import shutil
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import numpy as np


SIZE = (1024, 640)
SEED = 44
CAM_POS = (0.0, -6.0, 1.63)
CAM_AIM = (0.0, 0.0, 1.63)
DOOR_X, DOOR_WIDTH, DOOR_HEIGHT = 2.40, 1.30, 2.25
PANE_X, PANE_Z, PANE_WIDTH, PANE_HEIGHT = 1.10, 1.55, .64, .70
BADGE_X, BADGE_Y, BADGE_Z = 1.5033, 2.20, 1.55
BADGE_WIDTH, BADGE_HEIGHT = .544, .400
ROUTE = ((2.40, -.90), (2.40, .65), (2.40, 1.70), (2.40, 2.92), (1.97, 3.38))
# Both arms always use the same hidden source truth. Reviewer receives PNGs only.
TRUTH = -1 if random.Random(821135).getrandbits(1) == 0 else 1
INSERT_NAME = "F01-02 / Pair of destination inserts"
GUARD = {
    "relay-reference/evidence-render-01/evidence.json":
        "20aadc1884dc1dde429fd9367957e5ae9b00152015e0b45389cd85c4c6aac8bf",
    "relay-reference/evidence-render-01/baseline.png":
        "a721ffe47f32f5b85616b6d2fceda678d7e3d48b3b841bfc7cf116e70aea516e",
    "relay-scene/generated/Range/contact/Relay.blend":
        "4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e",
}


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def digest(path):
    hash_ = sha256()
    with path.open("rb") as fp:
        while block := fp.read(1 << 20):
            hash_.update(block)
    return hash_.hexdigest()


def short(v):
    return [round(float(x), 7) for x in v]


def state_digest(rows):
    return sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()


def box_data(vertices, faces, center, size):
    x, y, z = center
    a, b, c = (v * .5 for v in size)
    n = len(vertices)
    vertices.extend((x+i*a, y+j*b, z+k*c) for k in (-1, 1)
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
    faces.extend(tuple(n+i for i in f) for f in
                 ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                  (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))


def build_boxes(scene, name, items, material):
    verts, faces = [], []
    for center, size in items:
        box_data(verts, faces, center, size)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    return ob


def box(scene, name, center, size, material):
    return build_boxes(scene, name, [(center, size)], material)


def mat(name, color, rough=.8, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    m.diffuse_color = (*color, 1)
    return m


def text_obj(scene, name, label, center, size, width, material):
    d = bpy.data.curves.new(name, "FONT")
    d.body, d.align_x, d.align_y, d.size = label, "CENTER", "CENTER", size
    d.materials.append(material)
    ob = bpy.data.objects.new(name, d)
    scene.collection.objects.link(ob)
    ob.location = center
    ob.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.view_layer.update()
    ob.scale.x = min(1.0, width / ob.dimensions.x)
    return ob


def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def light(scene, name, xyz, target, power, color, size):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.color, d.shape, d.size = power, color, "DISK", size
    ob = bpy.data.objects.new(name, d)
    scene.collection.objects.link(ob)
    ob.location = xyz
    aim(ob, target)


def fixed_front(scene, limestone):
    apertures = [(s*DOOR_X-DOOR_WIDTH/2, s*DOOR_X+DOOR_WIDTH/2, 0, DOOR_HEIGHT)
                 for s in (-1, 1)]
    apertures += [(s*PANE_X-PANE_WIDTH/2, s*PANE_X+PANE_WIDTH/2,
                   PANE_Z-PANE_HEIGHT/2, PANE_Z+PANE_HEIGHT/2) for s in (-1, 1)]
    stops = sorted({-4.20, 4.20, *(x for span in apertures for x in span[:2])})
    pieces = []
    for x0, x1 in zip(stops[:-1], stops[1:]):
        mid = (x0+x1)*.5
        cuts = [(z0, z1) for lo, hi, z0, z1 in apertures if lo < mid < hi]
        if not cuts:
            cuts = [(0,0)]
        z0,z1 = cuts[0]
        for low, high in ((0,z0),(z1,3.28)):
            if high > low:
                pieces.append(((mid, .08, (high+low)*.5), (x1-x0, .16, high-low)))
    build_boxes(scene, "Façade / exact portal and preview cuts", pieces, limestone)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "F01-02 • Detached twin-bay visibility fixture"
    sc.unit_settings.system = "METRIC"
    cement = mat("Pale warm concrete", (.43,.42,.38))
    road = mat("Warm slightly dark pavement", (.24,.25,.245))
    coal = mat("Dark blue-grey steel", (.063,.080,.091), .55, .18)
    brushed = mat("Satin nickel frame", (.29,.32,.329), .48, .30)
    warm = mat("Muted ceramic orange", (.43,.198,.061), .64)
    light_ink = mat("Cream enamel", (.79,.77,.65), .70)
    display = mat("Instrument face", (.035,.057,.069), .88)
    insert_mat = mat("Closed identical patterned inserts", (.096,.118,.13), .7)
    sc.world = bpy.data.worlds.new("Shared soft studio environment")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (.61,.69,.79,1)
    bg.inputs[1].default_value = .28
    light(sc,"Front soft key",(0,-4.6,6.75),(0,0,1.0),1050,(1.0,.88,.72),5.5)
    light(sc,"Central cool fill",(0,-3.8,3.7),(0,.6,1.35),170,(.72,.86,1.0),4.0)
    box(sc,"Ground / approach slab",(0,-3.6,-.075),(8.65,14.0,.15),road)
    box(sc,"Ground / common interior floor",(0,1.95,-.074),(8.25,4.0,.148),road)
    box(sc,"Blind end / rear wall",(0,4.1,1.615),(8.40,.18,3.23),cement)
    box(sc,"Internal / between two bays",(0,2.02,1.615),(.16,4.0,3.23),cement)
    box(sc,"Ceiling / single deck",(0,2.03,3.29),(8.50,4.2,.18),coal)
    fixed_front(sc,cement)
    box(sc,"Façade / centered structural seam",(0,-.025,1.65),(.06,.06,3.30),coal)

    for side in (-1,1):
        S="west" if side<0 else "east"
        x = side*DOOR_X; u=side*PANE_X; bx=side*BADGE_X
        light(sc,S+" / identical interior", (side*2.10,1.25,2.96),(side*1.9,2.28,1.05),
              125,(.74,.86,1.0),1.55)
        box(sc,S+" / side wall",(side*4.20,2.02,1.62),(.18,4.1,3.24),cement)
        box(sc,S+" / dark eave liner",(side*2.09,-.087,2.83),(4.07,.26,.22),coal)
        box(sc,S+" / lintel band",(side*2.10,-.20,2.74),(4.03,.043,.045),warm)
        for i in (-1,1):
            box(sc,S+f" / door side {i}",(x+i*.695,-.035,1.125),(.09,.28,2.25),coal)
            box(sc,S+f" / nickel strip {i}",(x+i*.681,-.19,1.12),(.025,.035,2.17),brushed)
            box(sc,S+f" / preview side {i}",(u+i*.364,-.04,PANE_Z),(.088,.12,.87),coal)
            box(sc,S+f" / preview rail {i}",(u,-.047,PANE_Z+i*.394),(.744,.128,.088),coal)
            box(sc,S+f" / stripe path {i}",(x+i*.56,-2.25,.003),(.037,4.48,.006),warm)
        box(sc,S+" / header",(x,-.084,2.295),(1.49,.30,.09),coal)
        box(sc,S+" / throat cover",(x,-.214,2.38),(1.45,.041,.052),brushed)
        box(sc,S+" / equipment casing",(bx,2.54,1.29),(.67,.66,1.22),coal)
        badge=box(sc,S+" / destination face",(bx,2.226,BADGE_Z),(BADGE_WIDTH,.052,BADGE_HEIGHT),display)
        badge["destination_side"]=side
        lab="SIGNAL" if side==TRUTH else "AUX"
        tx=text_obj(sc,S+" / destination identifier",lab,(bx,BADGE_Y-.013,BADGE_Z+.023),.165,.48,light_ink)
        tx["destination_side"]=side
        box(sc,S+" / identical badge baseline",(bx,BADGE_Y-.008,BADGE_Z-.104),(.38,.014,.017),warm)["destination_side"]=side
        box(sc,S+" / access plate",(x,-.114,2.57),(.52,.075,.152),coal)
        text_obj(sc,S+" / identical access label","ACCESS",(x,-.155,2.573),.093,.41,light_ink)
        box(sc,S+" / far empty bench",(side*3.35,3.52,.66),(.65,.41,.94),coal)
        box(sc,S+" / far bench enamel top",(side*3.35,3.52,1.153),(.70,.46,.045),brushed)

    inserts = build_boxes(sc, INSERT_NAME,
                          [((s*PANE_X,-.024,PANE_Z),(PANE_WIDTH+.002,.026,PANE_HEIGHT+.002))
                           for s in (-1,1)], insert_mat)
    # One object holds both front inserts. They affect only primary visibility
    # (no ambient bounce, shadowing, glare or secondary reflection changes).
    for attr in ("visible_shadow", "visible_diffuse", "visible_glossy",
                 "visible_transmission", "visible_volume_scatter"):
        setattr(inserts,attr,False)
    require(inserts.visible_camera, "Expected camera-visible inserts")
    sd=bpy.data.cameras.new("Fixed detached view")
    sd.lens=28; sd.sensor_width=36; sd.sensor_fit="HORIZONTAL"; sd.clip_start=.02; sd.clip_end=50
    cam=bpy.data.objects.new("Fixed detached view",sd)
    sc.collection.objects.link(cam)
    cam.location=CAM_POS
    aim(cam,CAM_AIM)
    sc.camera=cam
    sc.render.engine="CYCLES"
    sc.cycles.device="CPU"; sc.cycles.samples=32; sc.cycles.seed=SEED
    sc.cycles.use_adaptive_sampling=False; sc.cycles.use_denoising=False
    sc.cycles.max_bounces=5
    sc.render.resolution_x,sc.render.resolution_y=SIZE
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_mode="RGB"
    sc.render.image_settings.color_depth="8"
    sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"
    sc.render.use_persistent_data=True
    bpy.context.view_layer.update()
    return sc, cam, inserts


def probe(sc, start, end, pad=0.0):
    delta=Vector(end)-Vector(start)
    dep=bpy.context.evaluated_depsgraph_get()
    ok, hit, _, _, ob, _=sc.ray_cast(dep, Vector(start), delta.normalized(),
                                     distance=delta.length+pad)
    return (ob, short(hit)) if ok else (None, None)


def run_path(sc):
    result={}
    for side in (-1,1):
        tested=0
        for pair in zip(ROUTE[:-1],ROUTE[1:]):
            for station in (-.28,-.14,0,.14,.28):
                for height in (.25,1.02,1.63,1.95):
                    seq=[(side*x+station,y,height) for x,y in pair]
                    for v,w in (seq,seq[::-1]):
                        ob,hit=probe(sc,v,w)
                        require(ob is None,f"Fixed route fails for {side}: {getattr(ob,'name',None)} {hit}")
                        tested+=1
        result[str(side)]={"rays":tested,"blocked":0,"fixture_waypoints":[[side*x,y] for x,y in ROUTE]}
    return result


def verify_previews(sc, inserts, is_clear):
    observations = []
    poses=(-.25,0.0,.25)
    for eye_x in poses:
        eye=(eye_x,CAM_POS[1],CAM_POS[2])
        for side in (-1,1):
            bx=side*BADGE_X
            points=[(bx,BADGE_Y,BADGE_Z)]+[(bx+dx,BADGE_Y,BADGE_Z+dz)
                                         for dx in (-.260,.260) for dz in (-.18,.18)]
            for target in points:
                ratio=(0.0-eye[1])/(target[1]-eye[1])
                cross=[eye[i]+ratio*(target[i]-eye[i]) for i in range(3)]
                require(abs(cross[0]-side*PANE_X)<PANE_WIDTH/2 and abs(cross[2]-PANE_Z)<PANE_HEIGHT/2,
                        "Badge cue ray leaks outside assigned aperture")
                ob, hit=probe(sc,eye,target,pad=.02)
                if is_clear:
                    require(ob and ob.original.get("destination_side")==side, f"Open pane does not see correct ID, {eye,target,getattr(ob,'name',None),hit}")
                else:
                    require(ob and ob.original==inserts and abs(hit[0]-side*PANE_X)<PANE_WIDTH/2 and hit[1]<0,
                            f"Covered pane leaks destination: {eye,target,getattr(ob,'name',None),hit}")
                observations.append({"eye":eye,"side":side,"probe_target":target,
                                     "front_intersection":short(cross),"first_hit":ob.name,"hit":hit})
    return observations


def scene_state(sc, cam):
    objects=[]
    for o in sc.objects:
        if o.name == INSERT_NAME:
            continue
        info={"name":o.name,"type":o.type,"transform":[short(row) for row in o.matrix_world]}
        if o.type=="LIGHT":
            info.update(energy=o.data.energy, color=short(o.data.color), light_type=o.data.type, size=o.data.size)
        if o.type in ("FONT","MESH"):
            info["materials"]=[m.name for m in o.data.materials]
            if o.type=="FONT":
                info["body"]=o.data.body
            else:
                info["mesh_digest"]=state_digest({"xyz":[short(v.co) for v in o.data.vertices],
                                                 "faces":[tuple(f.vertices) for f in o.data.polygons]})
        objects.append(info)
    camera={"location":short(cam.location),"lens_mm":cam.data.lens,"sensor_width_mm":cam.data.sensor_width,
            "matrix":[short(row) for row in cam.matrix_world]}
    return {"fixed_objects":len(objects),"fixed_digest":state_digest(sorted(objects,key=lambda x:x["name"])),
            "camera":camera,"seed":sc.cycles.seed,"spp":sc.cycles.samples,"size":SIZE}


def pane_regions(sc, cam):
    result={}
    for side in (-1,1):
        coords=[]
        for x in (-PANE_WIDTH/2-.001,PANE_WIDTH/2+.001):
            for y in (-.037,-.011):
                for z in (-PANE_HEIGHT/2-.001,PANE_HEIGHT/2+.001):
                    uv=world_to_camera_view(sc,cam,Vector((side*PANE_X+x,y,PANE_Z+z)))
                    coords.append((uv.x*SIZE[0],(1.0-uv.y)*SIZE[1]))
        roi=[math.floor(min(p[0] for p in coords))-5, math.floor(min(p[1] for p in coords))-5,
             math.ceil(max(p[0] for p in coords))+5, math.ceil(max(p[1] for p in coords))+5]
        require(0<roi[0]<roi[2]<SIZE[0] and 0<roi[1]<roi[3]<SIZE[1],"Unknown aperture framing")
        result[str(side)]=roi
    require(result["-1"][2]<result["1"][0], "Aperture regions overlap")
    return result


def raw_rgb(path):
    im=bpy.data.images.load(str(path),check_existing=False)
    try:
        w,h=tuple(im.size)
        require((w,h)==SIZE, "Unexpected PNG dimensions")
        a=np.empty(w*h*4,dtype=np.float32)
        im.pixels.foreach_get(a)
        return np.flipud(a.reshape(h,w,4))[:,:,:3].copy()
    finally:
        bpy.data.images.remove(im)


def image_check(out, rois):
    d=np.max(np.abs(raw_rgb(out/"revealed.png")-raw_rgb(out/"concealed.png")),axis=2)
    outside=np.ones(d.shape,dtype=bool)
    stats={}
    for side,(x0,y0,x1,y1) in rois.items():
        outside[y0:y1,x0:x1]=False
        a=d[y0:y1,x0:x1]
        stats[side]={"pixels_changed_any_code":int(np.sum(a>0)),
                     "pixels_changed_above_point_025":int(np.sum(a>.025))}
        require(stats[side]["pixels_changed_above_point_025"]>500, f"Insufficient actual aperture signal for {side}")
    require(not np.any(d[outside]>0), f"Pixels outside the panes changed: {np.sum(d[outside]>0)}")
    return {"apertures":stats,"any_changes_outside":int(np.sum(d[outside]>0)),
            "maximum_channel_difference_outside":float(np.max(d[outside]))}


def blind_packet(out):
    dest=out/"blind"
    dest.mkdir()
    order=["revealed","concealed"]
    random.Random(19372).shuffle(order)
    key={}
    for code,arm in zip(("A.png","B.png"),order):
        shutil.copyfile(out/(arm+".png"),dest/code)
        key[code]=arm
    (dest/"QUESTION.txt").write_text(
        "You're looking for the signal receiver. Which entrance would you take to reach it? "
        "Mark that entrance, or say 'Can't tell which leads there.' What in this frame tells you? "
        "Record your first answer before opening the next frame.\n",encoding="utf-8")
    return key


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--guard-root",type=Path)
    p.add_argument("--mechanical-only",action="store_true")
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    require(bpy.app.version==(4,3,2),"Wrong Blender revision")
    out=a.out.resolve()
    require(not out.exists() and out.parent.is_dir(),"Use a fresh output folder and an existing parent")
    before={k:digest(a.guard_root/k) for k in GUARD} if a.guard_root else None
    if before is not None:
        require(before==GUARD,"Previous scene or evidence does not match frozen hash")
    sc,cam,inserts=build()
    sc.collection.objects.unlink(inserts)
    bpy.context.view_layer.update()
    rois=pane_regions(sc,cam)
    open_state=scene_state(sc,cam)
    clear_paths=run_path(sc)
    seen=verify_previews(sc,inserts,True)
    sc.collection.objects.link(inserts)
    bpy.context.view_layer.update()
    covered_state=scene_state(sc,cam)
    closed_paths=run_path(sc)
    blocked=verify_previews(sc,inserts,False)
    require(open_state==covered_state,"A fixed object, light or rig changed")
    require(clear_paths==closed_paths,"Observation inserts changed static route-ray results")
    require(len(seen)==len(blocked)==30,"Incomplete held-out preview registration")
    out.mkdir()
    rec={"status":"MECHANICAL PLACEMENT ONLY" if a.mechanical_only else "DETACHED FIXTURE VERIFIED; PERCEPTION UNRUN",
         "source":"New synthetic fixture built from factory empty; no Relay assets used",
         "script_sha256":digest(Path(__file__).resolve()),"blender":bpy.app.version_string,
         "truth_side":TRUTH,"case_change":"one pair of visual-only inserts linked/unlinked",
         "fixed_scene":open_state,"equivalent_static_routes":clear_paths,
         "clear_preview_probes":seen,"blocked_preview_probes":blocked,
         "predeclared_padded_rois_xyxy":rois,"perception_observation":None,"human_acceptance":False,
         "previous_input_guards":before,
         "limits":"Static synthetic fixture; no authored map changes, camera motion, movement, engine, match or sign-off."}
    print("F01_02_MECHANICAL PASS",flush=True)
    if not a.mechanical_only:
        frames={}
        for arm in ("revealed","concealed"):
            if arm=="revealed":
                sc.collection.objects.unlink(inserts)
            else:
                sc.collection.objects.link(inserts)
            bpy.context.view_layer.update()
            require(scene_state(sc,cam)==open_state,"Fixed scene drift before render")
            f=out/(arm+".png")
            sc.render.filepath=str(f)
            bpy.ops.render.render(write_still=True)
            require(f.is_file() and f.stat().st_size>0,f"Missing {arm} render")
            frames[arm]={"path":f.name,"sha256":digest(f),"bytes":f.stat().st_size}
        rec["frames"]=frames
        rec["pixel_isolation"]=image_check(out,rois)
        rec["blind_key_not_for_reader"]=blind_packet(out)
    if before is not None:
        require({k:digest(a.guard_root/k) for k in GUARD}==before,"Previous input guard changed")
    (out/"evidence.json").write_text(json.dumps(rec,indent=2)+"\n",encoding="utf-8")
    print("F01_02_DONE",rec["status"],str(out/"evidence.json"),flush=True)


if __name__=="__main__":
    main()
