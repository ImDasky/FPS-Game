"""Verify same-view material images and the lighting-independent crown diagnostic."""
import hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parent.parent
proof=root/"proof"
r2=root.parent/"F-BRICK-001-R2"
def data(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=data(r2/"proof/render_receipts.json");b=data(proof/"render_receipts.json")
m=data(proof/"localized_mapping_receipt.json");native=data(proof/"engine_receipt.json")
ident=data(proof/"native_geometry_identity.json");crops=data(proof/"atlas_crops.json")
assert m["reopened_exact_geometry_lighting_pose"] and ident["pass"] and native["pass"] and crops["pass"]
assert len(native["checks"])==16 and native["metrics"]["original_glb_sha256"]==ident["r3_glb_sha256"]
pairs={}
for name in ("01_material","02_reverse"):
    old,new=a[name],b[name]
    assert old["source_sha256"]==m["source_R2_sha256"] and new["source_sha256"]==m["candidate_R3_sha256"]
    assert old["camera_matrix_blender"]==new["camera_matrix_blender"] and old["focal_mm"]==new["focal_mm"]
    assert old["resolution"]==new["resolution"]==[960,720] and old["max_spp"]==new["max_spp"]==64
    pa,pb=r2/old["path"],root/new["path"]
    assert sha(pa)==old["sha256"] and sha(pb)==new["sha256"]
    assert Image.open(pb).tobytes()==Image.open(proof/("raw_"+pb.name)).tobytes()
    pairs[name]={"same_camera_and_sampling":True,"old_sha256":old["sha256"],"new_sha256":new["sha256"],
                 "new_only_path_metadata_removed":True}
rects={"front":[235,340,370,470],"crown":[342,186,646,285],"unchanged_broken_ceramic":[669,350,755,470]}
def region(p,box):
    im=Image.open(p).convert("RGB")
    w,h=im.size
    crop=[round(x*(w/960 if i%2==0 else h/720)) for i,x in enumerate(box)]
    return np.asarray(im.crop(tuple(crop)),dtype=np.float32)/255.
def y(m):return round(float(np.mean(m@np.array([.2126,.7152,.0722]))),6)
stats={}
for tag,beauty in (("R2",r2/a["01_material"]["path"]),("R3",root/b["01_material"]["path"])):
    base=root/"renders"/f"{tag}_base_color_diagnostic.png"
    info=data(proof/f"{tag}_base_color_diagnostic.json")
    assert info["image_sha256"]==sha(base)
    assert np.allclose(info["same_camera_matrix"],a["01_material"]["camera_matrix_blender"],atol=1e-7)
    assert Image.open(base).tobytes()==Image.open(proof/("raw_"+base.name)).tobytes()
    stats[tag]={key:{"full_neutral_mean_luma":y(region(beauty,roi)),"base_color_mean_luma":y(region(base,roi))}
        for key,roi in rects.items()}
delta={}
for key,roi in rects.items():
    aa,bb=region(r2/a["01_material"]["path"],roi),region(root/b["01_material"]["path"],roi)
    delta[key]=round(float(np.abs(aa-bb).mean()),6)
assert delta["unchanged_broken_ceramic"]<.012
result={"pass":True,"pairs":pairs,"luma_diagnostic":stats,"mean_rgb_roi_change":delta,
        "native_checks":16,"glb_before_after_bytes":ident["r2_r3_glb_bytes"],
        "scope":"Same Blender images and simple sRGB luma diagnostics, not calibrated photometry, visual approval or game screenshot."}
(proof/"comparison.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
