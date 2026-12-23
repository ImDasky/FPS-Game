"""G55 predeclared pixel guard for the roughness-only texture-size experiment."""
import hashlib
import json
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import binary_erosion
ROOT=Path(__file__).resolve().parents[1]
E=ROOT/"evidence"
MAT="Relay05_Stock_Cast_ProceduralBake"
REF="62a209344756bc718aa031651e555553c255c849584a8e13efb310b78e9e3651"
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pixels(p):
    with Image.open(p) as a:
        assert a.mode=="RGB" and a.size==(704,480)
        return np.asarray(a,dtype=np.float64)
def main():
    c=read(E/"mixed-receipt.json");r=read(E/"renders.json")
    assert c["reference_glb_sha256"]==REF==r["arms_glb_sha256"]["2k"]
    assert c["mixed_glb_sha256"]==r["arms_glb_sha256"]["mixed"]
    assert c["all_unrelated_buffer_views_byte_exact"] and c["embedded_images"]["basecolor"]["byte_exact"] and c["embedded_images"]["normal"]["byte_exact"]
    for f,h in r["frames_sha256"].items():assert sha(E/f)==h
    engine={k:read(ROOT/k/"evidence"/"godot-readback.json") for k in ("reference","mixed")}
    for k,row in engine.items():
        assert row["passed"] and row["geometric_match_indexed_triangles"]==1404
        assert (row["unchanged_collision_and_marker_records"],row["before_after_native_shape_casts"])==(31,12)
        assert row["changed_visual_paths"]==["StockArchitecture/StockFacade/Facade_004"]
        painted=row["materials"][MAT]
        dims=painted["texture_dimensions"]
        assert painted["triangles"]==108 and painted["metallic"]==0.0
        assert dims["albedo_texture"]==dims["normal_texture"]==[2048,2048]
        assert dims["roughness_texture"]==([1024,1024] if k=="mixed" else [2048,2048])
        assert painted["roughness_channel"]==1
    assert engine["reference"]["materials"][MAT]["world_bounds_m"]==engine["mixed"]["materials"][MAT]["world_bounds_m"]
    stats={};guard={}
    for view in ("reach","grazing"):
        m=pixels(E/(view+"-mask-surface.png"))
        inside=binary_erosion(m.min(axis=-1)>=253,iterations=8)
        assert inside.sum()>10000
        stats[view]={}
        for kind in ("beauty","roughness"):
            a=pixels(E/(view+"-"+kind+"-2k.png"));b=pixels(E/(view+"-"+kind+"-mixed.png"))
            d=abs(a-b)[inside]
            high=d.max(axis=1)
            row={"unoccluded_pixels":int(inside.sum()),
                "mean_abs_rgb_delta_codes":float(d.mean()),"root_mean_squared_delta_codes":float(np.sqrt(np.mean(d**2))),
                "p95_largest_channel_error_codes":float(np.percentile(high,95)),
                "p99_largest_channel_error_codes":float(np.percentile(high,99)),
                "pct_target_pixels_exceeding_2codes":float(100*(high>2.0).mean()),
                "max_code_delta_any_pixel":int(d.max())}
            if kind=="beauty":
                # Same previously recorded G49 scene, anchor, exposure, and 2K control. Decode both.
                prior=pixels(ROOT.parent/"godot-scene-budget"/"evidence"/(view+"-beauty-2k.png"))
                row["replayed_2k_max_reference_drift_codes"]=int(np.abs(prior-a).max())
            stats[view][kind]=row
            # Local guardrail chosen before reading mixed outputs; not a general visual-quality threshold.
            guard[view+"_"+kind+"_near_delta"]=row["mean_abs_rgb_delta_codes"]<=.60 and row["p95_largest_channel_error_codes"]<=2
    report={"pixel_guard_pass":all(guard.values()),"quality_gates":guard,"matched_native_blender_pixels":stats,
            "sizes":c["bytes"],"verified_unchanged_single_buffer_contract":True,
            "native_godot_reopen_and_physics":engine,
            "boundary":"Same Blender 4.3.2 Cycles CPU scene/light/cameras with roughness-only substitution. No target GPU, frame time, VRAM or Godot pixels measured; optional candidate only."}
    (E/"mixed-proof.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="native_godot_reopen_and_physics"},indent=2))
if __name__=="__main__":main()
