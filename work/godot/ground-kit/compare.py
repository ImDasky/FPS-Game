#!/usr/bin/env python3
"""Check actual locked Blender reach and grazing renders; only compare the original stone footprint."""
import hashlib,json,subprocess,sys
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation,label
from PIL import Image
IN,OUT=[Path(x).resolve() for x in sys.argv[1:3]]
D=Path(__file__).resolve().parent
p=json.loads((Path(sys.argv[3]).resolve() if len(sys.argv)>3 else D/"profile.json").read_text())
r=json.loads((IN/"render.json").read_text())
w,h=560,360
def hs(f):
    with f.open("rb") as b:return hashlib.file_digest(b,"sha256").hexdigest()
for label0,ss in r["shots"].items():
    for n,d in ss.items():
        if hs(IN/label0/n)!=d:raise ValueError("Actual rendered file drifted: "+n)
def rgb(k):
    a=np.asarray(Image.open(IN/k/"capture.png").convert("RGB"),dtype=np.int16)
    if a.shape!=(h,w,3):raise ValueError("Wrong native dimensions.")
    return a
def mask(k):
    f,=list((IN/k).glob("id_*.exr"))
    b=subprocess.check_output(["ffmpeg","-hide_banner","-v","error","-threads","1","-i",str(f),"-frames:v","1",
                             "-f","rawvideo","-vcodec","rawvideo","-threads","1","-pix_fmt","gbrpf32le","-"])
    a=np.frombuffer(b,dtype="<f4").reshape(3,h,w)[0]
    return a>76.5
def l(a):return a@np.array([.2126,.7152,.0722])
def pair(a,b,z):
    d=l(a-b)[z];u=np.abs(d)
    if not len(d):raise ValueError("No actual candidate coverage; camera obstructed.")
    return dict(resolved_px=len(d),mean_signed_luma_code=float(d.mean()),mean_absolute_luma_code=float(u.mean()),
                p90_abs_luma_code=float(np.quantile(u,.90)),p95_abs_luma_code=float(np.quantile(u,.95)),p995_abs_luma_code=float(np.quantile(u,.995)),
                fraction_abs_delta_above_3=float((u>3).mean()))
series={}
g=p["aesthetic_hold_gates"]
for view in ("eye","graze"):
    s,f,c=(rgb(view+"-"+name) for name in ("stock","flat-HOLD","candidate"))
    zs,zf,zc=(mask(view+"-"+name) for name in ("stock","flat-HOLD","candidate"))
    z=binary_dilation(zf|zc,iterations=1)
    # Compare the real footprint plus just one neighboring contact pixel; grain texture elsewhere is not counted.
    a=pair(c,s,z);b=pair(c,f,z);shadow=zc&~zf
    cc=int(label(zc)[1])
    xmax=float(np.quantile(l(c)[zc],.995))
    gates=dict(stock_has_no_candidate_geometry_on_screen=not zs.any(),
               adequately_framed_stone_coverage=int(zc.sum())>=30 and int(zf.sum())>=20,
               visibly_distinct_from_stock_in_fixed_region=a["p95_abs_luma_code"]>=g["min_abs_display_y95_over_visual_footprint"],
               visibly_distinct_from_flat_control=b["fraction_abs_delta_above_3"]>=g["min_different_from_flat_pixel_fraction_at_gt3"],
               no_white_speckler_overbright_clip=xmax<g["max_overbright_display_y995"])
    series[view]=dict(whole_frame_pixels=w*h,visible_stock_geometry_candidate_id_pixels=int(zs.sum()),
                      flat_marker_pixels=int(zf.sum()),variant_geometry_pixels=int(zc.sum()),
                      actual_peaks_outside_flat_pixels=int(shadow.sum()),candidate_id_connected_patches=cc,
                      candidate_minus_stock=a,candidate_minus_flat=b,candidate_display_luma_995=max(0,xmax),checks=gates)
z=binary_dilation(mask("clay-flat-HOLD")|mask("clay-candidate"),iterations=1)
cl=pair(rgb("clay-candidate"),rgb("clay-flat-HOLD"),z)
guard=dict(clay_candidate_real_relief_without_maps=cl["fraction_abs_delta_above_3"]>=.15,
           both_views_have_readable_geometric_change=all(all(v["checks"].values()) for v in series.values()))
ret=dict(scope="Actual matched Blender stock, same-pigment flattened negative, and geometric replacement. No prettier rerender or normalized exposure. Not a Godot display or game collision test.",
         visual_qualifier="Even a numeric pass needs independent visual taste review; the comparison applies solely to this optional foot-long ground patch.",
         measurements=series,clay_measured_relief_only=cl,review_guard=guard,g77_ready_for_independent_review=all(guard.values()),
         render_receipt_sha256=hs(IN/"render.json"))
OUT.write_text(json.dumps(ret,indent=2,sort_keys=True)+"\n")
print(json.dumps(ret,indent=2,sort_keys=True))
