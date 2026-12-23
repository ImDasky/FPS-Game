#!/usr/bin/env python3
"""Measure unmodified native PNGs and decoder-linear OpenEXR bounce passes, not a subjective approval."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, label

p=Path(sys.argv[1]).resolve();o=Path(sys.argv[2])
s=json.loads((p/"render-evidence.json").read_text())
W,H=512,320
readability={"dry_median_core_drop_code_min":5.0,"fraction_eroded_core_drop_at_least_5_min":.44,
             "visible_trail_m_preestablished_camera_min":.22,"indoor_indirect_delta_luma_mean_native_units_ceiling":.002}
def h(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
for arm,names in s["captures"].items():
    for n,d in names.items():
        if h(p/arm/n)!=d:raise ValueError("Rendered evidence pin drifted.")

def ll(a):return np.asarray(a)@np.array([.2126,.7152,.0722])
def rgb(arm):
    a=np.asarray(Image.open(p/arm/"capture.png").convert("RGB"),dtype=np.int16)
    if a.shape!=(H,W,3):raise ValueError("Unexpected PNG geometry.")
    return a
def exr(arm,kind):
    path,=list((p/arm).glob(kind+"_*.exr"))
    raw=subprocess.check_output(["ffmpeg","-hide_banner","-v","error","-threads","1","-i",str(path),"-frames:v","1",
                                 "-f","rawvideo","-vcodec","rawvideo","-threads","1","-pix_fmt","gbrpf32le","-"])
    arr=np.frombuffer(raw,dtype="<f4")
    a=arr.reshape(3,H,W)[[2,0,1]].transpose(1,2,0).astype(np.float64)
    if not np.isfinite(a).all():raise ValueError("Non-finite linear pass.")
    return a
def msk(mode):
    with np.load(p/(mode+"-masks.npz"),allow_pickle=False) as cl:
        d={k:binary_erosion(cl[k],iterations=2) for k in cl.files}
        d["neighbor"]=binary_erosion(cl["solid"]&~cl["panel"],iterations=2)
    return d
def fm(d,g):
    y=d[g]
    if not y.size:return {"pixels":0}
    return {"pixels":int(y.size),"signed_mean":float(y.mean()),"median":float(np.median(y)),
            "mean_absolute":float(np.abs(y).mean()),"p95_absolute":float(np.quantile(np.abs(y),.95)),
            "p99_absolute":float(np.quantile(np.abs(y),.99)),"max_absolute":float(np.abs(y).max()),
            "fraction_positive_delta_gt5":float((y>=5).mean())}
r=msk("reach");i=msk("inside");b=rgb("reach-dry");q=rgb("reach-candidate");f=rgb("reach-source-off")
change=ll(b-q)
mask_labels,n=label((change>=5)&r["trail"])
cc=np.bincount(mask_labels.ravel())[1:]
reachstats={k:fm(change,v) for k,v in r.items()}
inside_delta=ll(rgb("inside-dry")-rgb("inside-candidate"))
inside_stats={k:fm(inside_delta,v) for k,v in i.items()}
def response(a):
    ex=lambda kind:exr(a,kind)
    gc=ex("gloss_color")
    gd=ex("gloss_direct")*gc
    gi=ex("gloss_indirect")*gc
    di=ex("diffuse_indirect")*ex("diffuse_color")
    return dict(direct_specular=ll(gd),indirect_specular=ll(gi),indirect_diffuse=ll(di),indirect_combined=ll(gi+di))
rs={}
for mode,masks in [("reach",r),("inside",i)]:
    dry=response(mode+"-dry");wet=response(mode+"-candidate")
    rs[mode]={k:{role:fm(wet[k]-dry[k],masks[role]) for role in (("core","trail","dry","neighbor") if mode=="reach" else ("solid","back","neighbor"))} for k in dry}
    for k in dry:
        rs[mode][k]["masked_mean_dry"]=float(dry[k][masks["core" if mode=="reach" else "solid"]].mean())
        rs[mode][k]["masked_mean_candidate"]=float(wet[k][masks["core" if mode=="reach" else "solid"]].mean())
gates=dict(source_off_png_rgb_exact=bool(np.array_equal(b,f)),
           camera_dry_run_geometry_visibility_enough=bool(s["camera"]["probe"]["visible_vertical_span_m"]>=readability["visible_trail_m_preestablished_camera_min"]),
           detectable_registered_core_darkening=bool(reachstats["core"]["median"]>=readability["dry_median_core_drop_code_min"] and reachstats["core"]["fraction_positive_delta_gt5"]>=readability["fraction_eroded_core_drop_at_least_5_min"]),
           indoor_indirect_response_bounded=bool(rs["inside"]["indirect_combined"]["solid"]["mean_absolute"]<=readability["indoor_indirect_delta_luma_mean_native_units_ceiling"]))
result={"scope":"Native Cycles renderer lab from the source authored eye-height. Readability thresholds selected as a numerical visual check, not subjective AAA approval. Camera, exposure and source pinned; no rerender version or Godot display.",
        "render_evidence_sha256":h(p/"render-evidence.json"),"signs":"PNG means dry minus candidate (positive darkens), EXR means candidate minus dry in un-tone-mapped Rec.709 luma scene units (positive elevates that pass). Gloss direct/indirect multiplied by GlossCol, diffuse indirect by DiffCol.",
        "readability_thresholds":readability,"checks":gates,"reach_png_luma_stats":reachstats,"inside_png_luma_stats":inside_stats,"scene_linear_renderer_passes":rs,
        "longest_darkened_component_pixels":int(max(cc,default=0)),"inside_offfront_panel_pixel_count":int(i["panel"].sum()),
        "candidate_png_pixels_differ":int(np.any(b!=q,axis=2).sum()),
        "decision":"eligible for subjective read review; never implies production approval" if all(gates.values()) else "HOLD: no propagation of unreadable or uncontrolled weather response"}
o.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps({k:result[k] for k in ("checks","decision","inside_offfront_panel_pixel_count","longest_darkened_component_pixels")},indent=2))
print("Core reach PNG:",reachstats["core"])
print("Protected inside AOV:",rs["inside"]["indirect_combined"]["solid"])
