"""G49 exact asset signature and masked measurements on native matched renders."""
from pathlib import Path
import hashlib
import json
import struct
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion,gaussian_filter

ROOT=Path(__file__).resolve().parents[1]
ARMS={"1k":"one","2k":"two"}
K=np.array([.2126,.7152,.0722])
PAINT="Relay05_Stock_Cast_ProceduralBake"
RAW_2K="62a209344756bc718aa031651e555553c255c849584a8e13efb310b78e9e3651"

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())

def decode_glb(path):
    blob=path.read_bytes()
    assert struct.unpack_from("<4sII",blob,0)==(b"glTF",2,len(blob))
    n,tag=struct.unpack_from("<I4s",blob,12); assert tag==b"JSON"
    doc=json.loads(blob[20:20+n])
    m,tag=struct.unpack_from("<I4s",blob,20+n); assert tag==b"BIN\0"
    body=memoryview(blob)[28+n:28+n+m]
    def array(acc_index):
        acc=doc["accessors"][acc_index]
        view=doc["bufferViews"][acc["bufferView"]]
        assert not acc.get("sparse") and not acc.get("normalized") and view.get("buffer")==0
        c={"VEC2":2,"VEC3":3,"VEC4":4,"SCALAR":1}[acc["type"]]
        dt=np.dtype({5123:"<u2",5125:"<u4",5126:"<f4"}[acc["componentType"]])
        return np.ndarray((acc["count"],c),dt,body,
          offset=view.get("byteOffset",0)+acc.get("byteOffset",0),
          strides=(view.get("byteStride",dt.itemsize*c),dt.itemsize))
    root_nodes=doc["scenes"][doc["scene"]]["nodes"]
    assert len(root_nodes)==1
    node=doc["nodes"][root_nodes[0]]
    assert node["name"]=="CastPanelVisualG26" and not (
        {"matrix","translation","rotation","scale","children"} & node.keys())
    surfaces={}
    for prim in doc["meshes"][node["mesh"]]["primitives"]:
        mat=doc["materials"][prim["material"]]["name"]
        surfaces[mat]={name:array(v) for name,v in prim["attributes"].items()}
        surfaces[mat]["INDICES"]=array(prim["indices"])
    return surfaces

def rmse(im):
    return float(np.sqrt(np.mean(im**2)))
def band_energy(luma,mask,a=.65,b=2.1):
    return rmse((gaussian_filter(luma,a)-gaussian_filter(luma,b))[mask])
def ssim_luma(a,b,mask):
    x,y=gaussian_filter(a,1.5),gaussian_filter(b,1.5)
    sx=gaussian_filter(a*a,1.5)-x*x
    sy=gaussian_filter(b*b,1.5)-y*y
    sxy=gaussian_filter(a*b,1.5)-x*y
    return float(((2*x*y+6.5025)*(2*sxy+58.5225)/((x*x+y*y+6.5025)*(sx+sy+58.5225)))[mask].mean())
def image(p):
    with Image.open(p) as x:
        assert x.mode=="RGB" and x.size==(704,480)
        return np.array(x).astype(np.float64)
def main():
    out=ROOT/"evidence"; renders=read(out/"renders.json")
    for f,want in renders["frames_sha256"].items(): assert sha(out/f)==want, f
    blobs={k:ROOT/arm/"visual"/"relay_cast_panel.glb" for k,arm in ARMS.items()}
    assert sha(blobs["2k"])==RAW_2K
    for lab,p in blobs.items(): assert sha(p)==renders["arms_glb_sha256"][lab]
    surface={name:decode_glb(p) for name,p in blobs.items()}
    assert set(surface["1k"])==set(surface["2k"])=={PAINT,"Forge_Cast_aggregate"}
    same={}
    for name in surface["2k"]:
        a,b=surface["1k"][name],surface["2k"][name]
        assert set(a)==set(b)=={"POSITION","NORMAL","TANGENT","TEXCOORD_0","INDICES"}
        same[name]={k:bool(np.array_equal(a[k],b[k])) for k in a}
        assert all(same[name].values()),"Any geometry, tangent or UV drift invalidates the experiment"
    arm_checks={x:read(ROOT/arm/"evidence"/"godot-readback.json") for x,arm in ARMS.items()}
    for arm,row in arm_checks.items():
        assert row["passed"] and row["geometric_match_indexed_triangles"]==1404
        assert row["changed_visual_paths"]==["StockArchitecture/StockFacade/Facade_004"]
        assert (row["before_after_native_shape_casts"],row["unchanged_collision_and_marker_records"])==(12,31)
    a,b=[arm_checks[k]["materials"][PAINT] for k in ARMS]
    assert a["world_bounds_m"]==b["world_bounds_m"]
    assert a["roughness_channel"]==b["roughness_channel"]
    assert a["triangles"]==b["triangles"]==108
    for data,res in [(a,1024),(b,2048)]:
        assert set(data["texture_dimensions"])=={"albedo_texture","roughness_texture","normal_texture"}
        assert all(v==[res,res] for v in data["texture_dimensions"].values())
    matrix={}
    for view in ("reach","grazing"):
        mask_img=image(out/f"{view}-mask-surface.png")
        # Ignore ambiguous antialiasing/occlusion/chip boundaries and leave filter support inside the mask.
        keep=binary_erosion(mask_img.min(axis=-1)>=253,iterations=8)
        assert keep.sum()>10000
        matrix[view]={}
        for kind in ("beauty","color"):
            frames={z:image(out/f"{view}-{kind}-{z}.png") for z in ("original","1k","2k")}
            delta=frames["1k"]-frames["2k"]
            luma={z:v@K for z,v in frames.items()}
            rmse_1k=rmse((frames["1k"]-frames["original"])[keep])
            rmse_2k=rmse((frames["2k"]-frames["original"])[keep])
            bands={z:band_energy(v,keep) for z,v in luma.items()}
            stats={
              "eroded_fully_visible_panel_pixels":int(keep.sum()),
              "rgb_rmse_codes_1k_vs_2k":rmse(delta[keep]),
              "p95_max_abs_rgb_codes_1k_vs_2k":float(np.percentile(np.max(abs(delta[keep]),axis=1),95)),
              "luma_ssim_1k_vs_2k":ssim_luma(luma["1k"],luma["2k"],keep),
              "rgb_rmse_codes_against_original":{"1k":rmse_1k,"2k":rmse_2k},
              "pct_increase_in_rgb_rmse_against_original":100*(rmse_1k/rmse_2k-1),
              "luma_grain_band_rms":bands,
              "pct_screen_grain_band_loss_1k_vs_2k":100*(1-bands["1k"]/bands["2k"])}
            matrix[view][kind]=stats
    one,two=[blobs[k].stat().st_size for k in ARMS]
    guard={}
    for view,m in matrix.items():
        r=m["color"]
        # Guardrail is local to this near camera test, not a general perceived quality threshold.
        guard[view]={"no_over_10pct_unlit_grain_energy_loss":r["pct_screen_grain_band_loss_1k_vs_2k"]<=10,
            "no_over_15pct_extra_unlit_color_error_against_stock":r["pct_increase_in_rgb_rmse_against_original"]<=15}
    report={"geometry_normals_tangents_uv_indices_exact":same,
      "budget":{"1k_glb_bytes":one,"2k_glb_bytes":two,"bytes_saved":two-one,"pct_smaller_glb":100*(1-one/two),
          "texture_texel_reduction_pct":75,"verified_gpu_memory_or_frame_rate":False},
      "camera":renders["camera"],"decoded_blender_stats":matrix,"predeclared_near_quality_guardrails":guard,
      "recommended_hold":not all(ok for view in guard.values() for ok in view.values()),
      "headless_godot":arm_checks,
      "scope":"One already-held Relay G26 panel; only atlas resolution changed in candidate. Actual Blender CPU frames, actual Godot resource/geometry and physics readback, no Godot pixels or human/production quality approval."}
    (out/"budget-proof.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in {"headless_godot","geometry_normals_tangents_uv_indices_exact"}},indent=2))
if __name__=="__main__":main()
