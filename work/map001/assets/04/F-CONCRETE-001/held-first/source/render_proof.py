"""Actual F-CONCRETE-001 Blender proof; shader-free gray, deliberate wrong and real edge overlay."""
import argparse,hashlib,json,math,struct,sys,time,zlib
from pathlib import Path
import bpy
from mathutils import Vector

root=Path(__file__).resolve().parent.parent
p=argparse.ArgumentParser()
p.add_argument("--fast",action="store_true")
p.add_argument("plates",nargs="*")
a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
plates={
    "01_material":("Material_ThreeQuarter","material"),
    "02_reverse":("Material_Reverse","material"),
    "03_clay_fracture":("Fracture_Clay_Close","clay"),
    "04_clay_smooth_control":("Fracture_Clay_Close","wrong"),
    "05_topology":("Fracture_Clay_Close","wire"),
    "06_scale_20cm":("Scale_Seat_Study","scale"),
}
proof=root/"proof";renders=root/"renders"
basis=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert Path(bpy.data.filepath)==(root/"source/F-CONCRETE-001.blend").resolve()
ledger=proof/("render_quick_receipts.json" if a.fast else "render_receipts.json")
results=json.loads(ledger.read_text()) if ledger.exists() else {}
results={k:v for k,v in results.items() if v["source_sha256"]==basis}
scene=bpy.context.scene
art=bpy.data.collections["F-CONCRETE-001_Art"]
control=bpy.data.collections["PROOF_Only_Flat_Control"]
scale=bpy.data.collections["PROOF_Only_ReferenceScale"]
wire=bpy.data.collections["PROOF_Only_Wire"]
clay=bpy.data.materials["Proof_Grey_Textureless"]
agg=bpy.data.objects["ExposedAggregate_LOD0"]
shell=bpy.data.objects["CementChunk_LOD0"]
floor=bpy.data.objects["StudioFloor"]
base_slots=list(shell.data.materials)
floor_mat=floor.data.materials[0]
key=bpy.data.objects["Glancing_Proof_Key"]
rot=key.rotation_euler.copy()
PNG=b"\x89PNG\r\n\x1a\n"

def sanitized(raw):
    # Strip only textual chunks that disclose local execution paths. Never touch IDAT.
    assert raw.startswith(PNG)
    pos=len(PNG); out=[PNG]; removed=[]; idat=[]
    while pos<len(raw):
        n,kind=struct.unpack_from(">I4s",raw,pos);end=pos+n+12
        tail=raw[pos+8:end-4]
        assert struct.unpack_from(">I",raw,end-4)[0]==(zlib.crc32(kind+tail)&0xffffffff)
        if kind==b"tEXt" and any(x in tail for x in (b"/workspace/",b"/home/",b"/tmp/",b"file://")):
            removed.append(kind.decode())
        else:
            out.append(raw[pos:end])
        if kind==b"IDAT":idat.append(tail)
        pos=end
    return b"".join(out),removed,hashlib.sha256(b"".join(idat)).hexdigest()

for name in a.plates or plates:
    camera,style=plates[name]
    scene.camera=bpy.data.objects[camera]
    style_clay=style in ("clay","wrong","wire")
    control.hide_render=style!="wrong"
    control.hide_viewport=style!="wrong"
    art.hide_render=style=="wrong";art.hide_viewport=style=="wrong"
    wire.hide_render=style!="wire";wire.hide_viewport=style!="wire"
    scale.hide_render=style!="scale";scale.hide_viewport=style!="scale"
    agg.hide_render=style=="wire"
    scene.view_layers[0].material_override=clay if style in ("clay","wrong") else None
    for i,old in enumerate(base_slots):
        shell.data.materials[i]=clay if style=="wire" else old
    floor.data.materials[0]=clay if style=="wire" else floor_mat
    if style_clay:
        direction=Vector((.70,-.26,math.hypot(.70,.26)*math.tan(math.radians(15))))
        key.rotation_euler=(-direction).to_track_quat("-Z","Y").to_euler()
    else:key.rotation_euler=rot
    scene.view_settings.exposure=.14
    scene.render.resolution_percentage=65 if a.fast else 100
    scene.cycles.samples=12 if a.fast else 64
    scene.cycles.adaptive_min_samples=7 if a.fast else 28
    scene.cycles.adaptive_threshold=.029 if a.fast else .014
    filename=("QUICK_" if a.fast else "")+name
    temp=proof/("raw_"+filename+".png")
    scene.render.filepath=str(temp)
    started=time.monotonic()
    bpy.ops.render.render(write_still=True)
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==basis
    raw=temp.read_bytes()
    clean,removed,idat=sanitized(raw)
    pic=renders/(filename+".png")
    pic.write_bytes(clean)
    results[name]={"path":str(pic.relative_to(root)),"style":style,"camera":camera,
        "camera_matrix_blender":[[round(v,9) for v in row] for row in scene.camera.matrix_world],
        "focal_mm":scene.camera.data.lens,"source_sha256":basis,"sha256":hashlib.sha256(clean).hexdigest(),
        "raw_sha256":hashlib.sha256(raw).hexdigest(),"unchanged_compressed_pixel_SHA256":idat,
        "removed_only_path_metadata_chunks":removed,
        "renderer":"actual Blender Cycles CPU not Godot pixels", "elapsed_s":round(time.monotonic()-started,3),
        "resolution":[scene.render.resolution_x*scene.render.resolution_percentage//100,
                      scene.render.resolution_y*scene.render.resolution_percentage//100],
        "max_spp":scene.cycles.samples,"min_adaptive_spp":scene.cycles.adaptive_min_samples}
    temp_receipt=ledger.with_suffix(".json.tmp")
    temp_receipt.write_text(json.dumps(results,indent=2)+"\n")
    temp_receipt.replace(ledger)
