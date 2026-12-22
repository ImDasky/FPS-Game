"""Offline F02 probe for the repository's original metrology fixtures, not the Relay receiver.
Run 'build' then 'readback' in separate Blender 4.3.2 processes; see README.
"""
import argparse, hashlib, json, math, sys
from pathlib import Path
import bpy
import bmesh
import numpy as np
from mathutils import Vector

PINS = {
    "control":"a97c26e26bc447ba7dfd848376d5806a60876f54784b88fab1ef75f2f68c19ba",
    "jamb":"a01954b69bd29b625411d3ca8ec9121cbf9b1d130d3da91effa0bb70d730b1ad",
}
BASE = "be942a2dde57232413cd92770fc3d3f1032d11c0"
VOL_LOSS = {"control":0.0, "jamb":530.3008015896194}
def demand(ok,why):
    if not ok: raise RuntimeError(why)
def sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def dump(path,val):
    with path.open("x",encoding="utf-8") as f:
        json.dump(val,f,indent=2,sort_keys=True); f.write("\n")
def new():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
def mesh_read():
    meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
    demand(len(meshes)==1,"Expected a single mesh")
    o=meshes[0]; me=o.data
    v=np.empty(len(me.vertices)*3,dtype=np.float32); me.vertices.foreach_get("co",v)
    loops=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get("vertex_index",loops)
    M=np.asarray(o.matrix_world,dtype=np.float64)
    xyz=v.reshape((-1,3)).astype(np.float64)@M[:3,:3].T+M[:3,3]
    extent=np.ptp(xyz,axis=0)*1000.0
    bm=bmesh.new();bm.from_mesh(me);bm.transform(o.matrix_world)
    manifold_errors=sum(not e.is_manifold for e in bm.edges)
    volume=bm.calc_volume(signed=True)*1e9;bm.free()
    demand(len(me.polygons)*3==len(me.loops),"Expected the archived triangles")
    # Explicit fixed formats, stable across saving/reopening the same asset here.
    geom=hashlib.sha256(M.astype("<f8").tobytes()+v.astype("<f4").tobytes()+loops.astype("<i4").tobytes()).hexdigest()
    return dict(vertices=len(me.vertices),triangles=len(me.polygons),manifold_edge_errors=manifold_errors,
                extent_mm=[round(float(n),5) for n in extent],volume_mm3=round(float(volume),4),
                geom_signature=geom)
def checks(read,name):
    scale=max(abs(a-b) for a,b in zip(read["extent_mm"],[120,60,40]))<=0.002
    topology=read["vertices"]==29882 and read["triangles"]==59760 and read["manifold_edge_errors"]==0
    depth=abs((288000-read["volume_mm3"])-VOL_LOSS[name])<=0.2
    return {"axis_extents_within_0_002_mm":bool(scale), "closed_topology":bool(topology),"loss_within_0_2_mm3":bool(depth)}
def import_obj(path,scale):
    new()
    res=bpy.ops.wm.obj_import(filepath=str(path),global_scale=scale,forward_axis="Y",up_axis="Z",validate_meshes=True)
    demand("FINISHED" in res,"OBJ import did not finish")
    bpy.context.view_layer.update()
    return mesh_read()
def aim(o,point):
    o.rotation_euler=(Vector(point)-o.location).to_track_quat("-Z","Y").to_euler()
def render(path):
    s=bpy.context.scene
    src=next(o for o in s.objects if o.type=="MESH")
    mat=bpy.data.materials.new("Neutral metrology clay");mat.diffuse_color=(0.61,0.59,0.56,1)
    mat.use_nodes=True;bs=mat.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(0.61,0.59,0.56,1);bs.inputs["Roughness"].default_value=.82
    src.data.materials.clear();src.data.materials.append(mat)
    def obj(label,data):
        o=bpy.data.objects.new(label,data);s.collection.objects.link(o);return o
    cam=obj("F02 fixed camera",bpy.data.cameras.new("F02 camera"));cam.location=(.095,-.125,.100)
    cam.data.type="ORTHO";cam.data.ortho_scale=.113;cam.data.clip_start=.001;cam.data.clip_end=5;aim(cam,(.060,.008,.034));s.camera=cam
    key=obj("F02 fixed sun",bpy.data.lights.new("Sun","SUN"));key.data.energy=3.5;key.data.angle=math.radians(7)
    key.location=(-.13,-.08,.07);aim(key,(.05,.02,0))
    w=bpy.data.worlds.new("F02 neutral backdrop");w.use_nodes=True;w.node_tree.nodes["Background"].inputs["Color"].default_value=(.22,.22,.22,1);w.node_tree.nodes["Background"].inputs["Strength"].default_value=.55;s.world=w
    s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.samples=12;s.cycles.seed=2
    s.cycles.use_denoising=False;s.render.resolution_x=460;s.render.resolution_y=280;s.render.resolution_percentage=100;s.render.film_transparent=False
    s.render.image_settings.file_format="PNG";s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    demand(path.is_file() and path.stat().st_size>1024,"Rendered file not recovered")
def main():
    a=argparse.ArgumentParser();a.add_argument("mode",choices=["build","readback"]);a.add_argument("source",type=Path);a.add_argument("output",type=Path)
    ar=a.parse_args(sys.argv[sys.argv.index("--")+1:]);src=ar.source.resolve();out=ar.output.resolve()
    demand(tuple(bpy.app.version)==(4,3,2),"Use the pinned Blender 4.3.2 runner")
    for name,signature in PINS.items():demand(sha(src/(name+".obj"))==signature,"Source mismatch: "+name)
    if ar.mode=="build":
        out.mkdir(parents=True,exist_ok=False)
        records={}
        # Bounds deliberately false by exactly 10x; retain the measurements, not a false 'pass'.
        bad=import_obj(src/"jamb.obj",0.010);guard=checks(bad,"jamb")
        demand(not guard["axis_extents_within_0_002_mm"] and guard["closed_topology"],"Known unit error not caught")
        wrong_file=out/"wrong-units.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(wrong_file),compress=True)
        bad_digest=sha(wrong_file)
        for name in ["control","jamb"]:
            r=import_obj(src/(name+".obj"),.001);verdict=checks(r,name)
            demand(all(verdict.values()),"Good fixture failed: "+str([name,verdict,r]))
            output=out/(name+".blend")
            bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
            records[name]=dict(raw=r,checks=verdict,input_sha256=PINS[name],blend_sha256=sha(output))
        dump(out/"build.json",dict(base=BASE,blender=bpy.app.version_string,axis="OBJ: X right, Y inward, Z up. Authored mm x 0.001 => meters.",positive=records,wrong_units=dict(raw=bad,checks=guard,detected=True,blend_sha256=bad_digest)))
    else:
        build=json.loads((out/"build.json").read_text())
        records={}
        for name in ["control","jamb"]:
            b=out/(name+".blend");demand(sha(b)==build["positive"][name]["blend_sha256"],"Packed artifact drift")
            bpy.ops.wm.open_mainfile(filepath=str(b),load_ui=False,use_scripts=False)
            reopened=mesh_read();demand(reopened==build["positive"][name]["raw"] and all(checks(reopened,name).values()),"Readback changed geometry")
            plate=out/(name+".png");render(plate)
            records[name]=dict(readback=reopened,source_sha256=PINS[name],blend_sha256=sha(b),capture_sha256=sha(plate),capture_px=[460,280])
        demand(records["control"]["readback"]["geom_signature"]!=records["jamb"]["readback"]["geom_signature"],"Lost source difference")
        bad_path=out/"wrong-units.blend";demand(sha(bad_path)==build["wrong_units"]["blend_sha256"],"Wrong-unit fixture drifted")
        bpy.ops.wm.open_mainfile(filepath=str(bad_path),load_ui=False,use_scripts=False)
        wrong=mesh_read();wrong_checks=checks(wrong,"jamb")
        demand(wrong==build["wrong_units"]["raw"] and not wrong_checks["axis_extents_within_0_002_mm"] and wrong_checks["closed_topology"],"Fresh reader no longer detects wrong units")
        negative=dict(readback=wrong,checks=wrong_checks,expected="reject: unit scale",detected=True,blend_sha256=sha(bad_path))
        dump(out/"readback.json",dict(base=BASE,scope="Real Blender OBJ import, separate-process packed Blender readback and 12-sample CPU diagnostic captures only. Not a UE5 import, proof of performance, gameplay, or approval.",records=records,wrong_units=negative))
    print("CAPABILITY_PROBE_OK",ar.mode,flush=True)
main()
