"""F-BRICK R3: local material/UV changes only; no physical geometry or stage changes."""
import hashlib,json,struct,sys
from pathlib import Path
import bpy

S=Path(__file__).resolve().parent
ROOT=S.parent
R1=ROOT.parent/"F-BRICK-001"
R2=ROOT.parent/"F-BRICK-001-R2"
prior=R2/"source/F-BRICK-001.blend"
candidate=ROOT/"source/F-BRICK-001.blend"
proof=ROOT/"proof"
reopen="--reopen-only" in sys.argv
assert Path(bpy.data.filepath).resolve()==(candidate if reopen else prior).resolve()
counts=json.loads((R1/"proof/source_metrics.json").read_text())
atlas=json.loads((proof/"atlas_crops.json").read_text())
width,height=atlas["packed_atlas_px"]
px_m,py_m=atlas["source_pixels_per_m"]

def asset_fingerprint():
    result={}
    for o in bpy.context.scene.objects:
        if o.type not in ("MESH","CAMERA","LIGHT","EMPTY"):continue
        h=hashlib.sha256()
        def put(t):
            v=list(t);h.update(struct.pack("<"+"d"*len(v),*v))
        put(v for q in o.matrix_world for v in q)
        if o.parent:h.update(o.parent.name.encode())
        h.update(o.type.encode())
        if o.type=="MESH":
            m=o.data
            put((len(m.vertices),len(m.polygons),len(m.edges)))
            for v in m.vertices:put(v.co)
            for f in m.polygons:put((len(f.vertices),*f.vertices,*f.normal,int(f.use_smooth)))
            for e in m.edges:put((*e.vertices,int(e.use_edge_sharp)))
        elif o.type=="LIGHT":
            q=o.data;put((q.energy,*q.color,getattr(q,"size",0),getattr(q,"angle",0)))
        elif o.type=="CAMERA":
            q=o.data;put((q.lens,q.sensor_width,q.clip_start,q.clip_end,q.shift_x,q.shift_y))
        result[o.name]=h.hexdigest()
    return result

if reopen:
    v=json.loads((proof/"localized_mapping_receipt.json").read_text())
    assert v["locked_geometry_stage_signature"]==asset_fingerprint()
    v["reopened_exact_geometry_lighting_pose"]=True
    v["reopened_source_sha256"]=hashlib.sha256(candidate.read_bytes()).hexdigest()
    (proof/"localized_mapping_receipt.json").write_text(json.dumps(v,indent=2)+"\n")
    print("R3 reopen: R2 shape/stage equal, localized UV and press-bed only")
    raise SystemExit(0)

old_sig=asset_fingerprint()
ext=bpy.data.materials["Bricks085_Fired_Exterior"]
old_images=[]
for label,kind in (("scan_color","color"),("scan_rough","rough"),("scan_normal","normal")):
    node=next(n for n in ext.node_tree.nodes if n.type=="TEX_IMAGE" and n.label==label)
    old_images.append(node.image)
    im=bpy.data.images.load(str(S/"textures"/f"fired_atlas_{kind}.png"),check_existing=False)
    im.colorspace_settings.name="sRGB" if kind=="color" else "Non-Color"
    assert list(im.size)==[width,height]
    node.image=im
mat=bpy.data.materials.new("Original_Press_Bed_R3");mat.use_nodes=True
n=mat.node_tree.nodes
bs=n["Principled BSDF"]
bs.inputs["Metallic"].default_value=0
bs.inputs["IOR"].default_value=1.46
for field,kind in (("Base Color","color"),("Roughness","rough"),("Normal","normal")):
    tex=n.new("ShaderNodeTexImage");tex.label="press_bed_"+kind
    tex.image=bpy.data.images.load(str(S/"textures"/(tex.label+".png")),check_existing=False)
    tex.image.colorspace_settings.name="sRGB" if field=="Base Color" else "Non-Color"
    tex.location=(-600,220 if field=="Base Color" else -70 if field=="Roughness" else -350)
    if field=="Normal":
        nm=n.new("ShaderNodeNormalMap");nm.inputs["Strength"].default_value=.48;nm.location=(-280,-320)
        mat.node_tree.links.new(tex.outputs["Color"],nm.inputs["Color"]);mat.node_tree.links.new(nm.outputs["Normal"],bs.inputs[field])
    else:
        mat.node_tree.links.new(tex.outputs["Color"],bs.inputs[field])

results={}
for obj_name,m in (("BrickChip_LOD0","detail"),("BrickChip_LOD1","reduced"),("Wrong_Smooth_No_Local_Relief","wrong")):
    ob=bpy.data.objects[obj_name]
    data=ob.data
    data.materials.append(mat)
    uv=data.uv_layers["ExactAtlasIsolation"].data
    counts_for=counts[m]["faces_per_surface"]
    faces={}
    i=0
    for k in ("0/0","0/1","1/0","1/1","2/0","2/1"):
        faces[k]=list(range(i,i+counts_for[k]))
        i+=counts_for[k]
    assert i==len(data.polygons)
    metrics={"exact_previous_uv_source_pixel_loops":0,"new_world_metric_front_loops":0,"new_bed_loops":0,
      "cut_loops_unchanged":0,"meter_mapping_room_px":[]}
    for spec,face in (("0/0","heel"),("0/1","cut"),("1/0","front"),("1/1","back"),("2/0","bottom"),("2/1","crown")):
        for fi in faces[spec]:
            poly=data.polygons[fi]
            if face=="cut":
                assert poly.material_index==1
                metrics["cut_loops_unchanged"]+=len(poly.loop_indices);continue
            assert poly.material_index==0
            if face=="crown":poly.material_index=len(data.materials)-1
            for vi,ui in zip(poly.vertices,poly.loop_indices):
                before=uv[ui].uv.copy()
                p=data.vertices[vi].co
                if face=="crown":
                    # Authored material dimensions per tile: 190 by 128 mm.
                    a=(p.x+.094)/.190
                    b=(p.y+.064)/.128
                    assert 0.<a<1. and 0.<b<1.
                    uv[ui].uv=(a,b)
                    metrics["new_bed_loops"]+=1
                elif face=="front":
                    a,b,c,d=atlas["regions"][face]["atlas_px"]
                    u=a+(p.x+.077)*px_m
                    v=d-3.5-(p.z-.001)*py_m
                    guard_gap=min(u-a,c-u,v-b,d-v)
                    assert guard_gap>0.,(obj_name,vi,(u,v),guard_gap)
                    uv[ui].uv=(u/width,1.-v/height)
                    metrics["meter_mapping_room_px"].append(guard_gap)
                    metrics["new_world_metric_front_loops"]+=1
                else:
                    reg=atlas["regions"][face]
                    a,b,c,d=reg["atlas_px"]
                    x0,y0,x1,y1=reg["official_4K_px"]
                    a2=before.x*4096-x0
                    b2=(1.-before.y)*2048-y0
                    assert -.004<=a2<=x1-x0+.004 and -.004<=b2<=y1-y0+.004
                    u=a+a2
                    v=b+b2
                    uv[ui].uv=(u/width,1-v/height)
                    metrics["exact_previous_uv_source_pixel_loops"]+=1
    metrics["minimum_metric_front_interior_pixel_guard"]=round(min(metrics.pop("meter_mapping_room_px")),5)
    results[obj_name]=metrics

assert asset_fingerprint()==old_sig,"geometry/stage changed from R2"
for old in old_images:
    if old.users==0:bpy.data.images.remove(old)
bpy.ops.file.pack_all()
carrier=bpy.data.collections["F-BRICK-001_Art"]
bpy.ops.object.select_all(action="DESELECT")
before={}
for obj in carrier.objects:
    before[obj.name]=obj.hide_get()
    obj.hide_set(False);obj.select_set(True)
bpy.context.view_layer.objects.active=carrier.objects["F-BRICK-001_Visual_Pivot"]
bpy.ops.export_scene.gltf(filepath=str(ROOT/"prefab/art/f_brick_001.glb"),export_format="GLB",
                         use_selection=True,export_yup=True,export_animations=False,export_extras=True)
for obj in carrier.objects:
    obj.select_set(False);obj.hide_set(before[obj.name])
assert asset_fingerprint()==old_sig
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(candidate),compress=True)
receipt={"pass":True,"source_R2_sha256":hashlib.sha256(prior.read_bytes()).hexdigest(),
         "candidate_R3_sha256":hashlib.sha256(candidate.read_bytes()).hexdigest(),
         "locked_geometry_stage_signature":old_sig,
         "localized_mapping":results,"front_pixels_per_m":[px_m,py_m],"bed_authored_tile_m":[.190,.128],
         "status":"localized press-bed and physical front mapping, no physical geometry, cut, or game changes"}
(proof/"localized_mapping_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
print("R3 local press-bed & metric front, locked mesh PASS",results)
