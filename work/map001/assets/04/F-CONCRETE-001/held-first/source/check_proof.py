"""Review assertion checks against the pinned candidate, not artistic acceptance."""
import argparse,hashlib,json,struct
from pathlib import Path
import numpy as np
from PIL import Image

p=argparse.ArgumentParser()
p.add_argument("--full",action="store_true")
p.add_argument("--output",type=Path)
args=p.parse_args()
root=Path(__file__).resolve().parent.parent
proof=root/"proof"
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def data(path):return json.loads(path.read_text())
checks={}
def check(name,ok,d=None): checks[name]={"pass":bool(ok),"detail":d}

source=sha(root/"source/F-CONCRETE-001.blend")
glb=root/"prefab/art/f_concrete_001.glb"
source_stats=data(proof/"source_metrics.json")
reopened=data(proof/"editable_receipt.json")
native=data(proof/"engine_receipt.json")
check("actual_editable_scene_and_native_source_are_exact_hash_matches",
    reopened["source_sha256"]==source and native["metrics"]["original_glb_sha256"]==sha(glb),
    {"editable":source,"native":sha(glb)})
check("clean_native_engine_checks_pass",native["pass"] and all(x["pass"] for x in native["checks"].values()),
        {"version":native["metrics"]["engine"],"checks":len(native["checks"])})
for level, group in (("detail","cut_aggregate"),("reduced","reduced_aggregate")):
    m=source_stats[level]; r=reopened["geometry_levels"][level]
    check("true_closed_shell_and_seated_clasts_"+level,
          m["zero_area_faces"]==0 and r["closed_binder_edge_incidents"]==2 and
          source_stats[group]["embedded_clasts"]==r["clasts_crossing_actual_saved_binder"] and
          min(r["proxy_inner_top_clearance_checks_m"])>0 and
          r["min_exposed_mm"]>=0,
          {"clasts":r["clasts_crossing_actual_saved_binder"],
           "exposure_range_mm":[r["min_exposed_mm"],r["max_exposed_mm"]],
           "triangles":m["with_aggregate_triangles"],
           "worst_inner_proxy_clearance_mm":min(r["proxy_inner_top_clearance_checks_m"])*1000})
with glb.open("rb") as f:
    magic,version,size=struct.unpack("<4sII",f.read(12))
    k,kind=struct.unpack("<I4s",f.read(8))
    g=json.loads(f.read(k))
mats=g["materials"]
check("glb_embeds_shared_authored_pbr_components",
    magic==b"glTF" and version==2 and size==glb.stat().st_size and kind==b"JSON" and
    all("uri" not in b for b in g["buffers"]) and all("bufferView" in x for x in g["images"]) and
    all(m["pbrMetallicRoughness"]["metallicFactor"]==0 and "baseColorTexture" in m["pbrMetallicRoughness"] and
        "metallicRoughnessTexture" in m["pbrMetallicRoughness"] and "normalTexture" in m for m in mats),
    {"materials":[m["name"] for m in mats],"native_meshes":len(g["meshes"])})
check("live_glb_contains_neither_wrong_control_nor_stage_scale",
    not any("Proof" in n.get("name","") or "Wrong" in n.get("name","") for n in g["nodes"]))
file=proof/("render_receipts.json" if args.full else "render_quick_receipts.json")
v=data(file)
expected={"01_material","02_reverse","03_clay_fracture","04_clay_smooth_control","05_topology","06_scale_20cm"} if args.full else {"01_material","03_clay_fracture","04_clay_smooth_control"}
check("all_required_actual_blender_plates_current_and_complete",expected<=v.keys() and
      all(r["source_sha256"]==source and sha(root/r["path"])==r["sha256"] and
          r["max_spp"]==(64 if args.full else 12) for r in v.values()),
      {"mode":"64 spp cap actual" if args.full else "12 spp cap actual review preview","plates":[k for k in v]})
for n,r in v.items():
    actual=root/r["path"]
    raw=proof/("raw_"+actual.name)
    a,b=Image.open(raw),Image.open(actual)
    check("privacy_clean_decoded_pixels_"+n,
        a.size==b.size and a.mode==b.mode and a.tobytes()==b.tobytes()
        and sha(raw)==r["raw_sha256"]
        and not any(str(x).startswith("/workspace/") or "/workspace/" in str(x) for x in b.info.values()),
        {"removed_only_path_chunks":r["removed_only_path_metadata_chunks"],"dimensions":list(b.size)})
a,b=(v[key] for key in ("03_clay_fracture","04_clay_smooth_control"))
img=[np.asarray(Image.open(root/x["path"]).convert("RGB"),dtype=np.float32)/255 for x in (a,b)]
delta=np.mean(np.abs(img[0]-img[1]),axis=2)
h,w=delta.shape
area=delta[int(h*.19):int(h*.81),int(w*.19):int(w*.84)]
check("matched_gray_control_is_not_a_material_swap",a["camera_matrix_blender"]==b["camera_matrix_blender"] and
      a["focal_mm"]==b["focal_mm"] and a["style"]=="clay" and b["style"]=="wrong" and
      area.mean()>.008,
      {"mean_delta_roi":round(float(area.mean()),4),
       "fraction_roi_above_4pct":round(float((area>.04).mean()),4)})
state={"pass":all(x["pass"] for x in checks.values()),"scope":"Candidate asset and actual proof only, no AAA grade/live integration.","checks":checks}
if args.output:args.output.write_text(json.dumps(state,indent=2)+"\n")
print(json.dumps({"pass":state["pass"],"checks":len(checks),"failed":[k for k,r in checks.items() if not r["pass"]]}))
raise SystemExit(0 if state["pass"] else 4)
