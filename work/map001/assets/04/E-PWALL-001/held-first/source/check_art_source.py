"""Bounded inspect-only geometry, GLB, and matched evidence verifier for E-PWALL-001."""
import argparse, hashlib, json, statistics, struct
from pathlib import Path
from PIL import Image
import numpy as np

BASE = Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser()
parser.add_argument("--require-full-renders",action="store_true")
parser.add_argument("--output",type=Path)
args=parser.parse_args()
meta=json.loads((BASE/"proof/source_metrics.json").read_text())
m=meta["states"]
checks={}
def add(k,ok,value=None):
    checks[k]={"passed":bool(ok),"detail":value}
def solids(k):
    return {b[0]:b for row in m[k]["course"] for b in row["stock"]}
def extent(k):
    return [float(x) for row in m[k]["course"] for x in row["cut_ranges_m"]]
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def glb(path):
    with path.open("rb") as f:
        magic,version,total=struct.unpack("<4sII",f.read(12))
        n,tag=struct.unpack("<I4s",f.read(8))
        assert magic==b"glTF" and version==2 and tag==b"JSON" and total==path.stat().st_size
        g=json.loads(f.read(n))
    return g

i,d,r,w=map(solids,("Intact","Damaged","Destroyed","Wrong_FlatCut"))
base_ids={b[0] for row in m["Intact"]["course"][:10] for b in row["stock"]}
rem_base_ids={b[0] for row in m["Intact"]["course"][:3] for b in row["stock"]}
carried=sum(i[id][-1]==b[-1] for id,b in d.items())
add("source_stock_kept_byte_exact_outside_local_cut",
    all(i[x][-1]==d[x][-1] for x in base_ids) and carried >= 180,
    {"shared_untouched_damage_solids":carried,"all_exact_full_base_solids":len(base_ids)})
add("source_remnant_base_retained",all(i[x][-1]==r[x][-1] for x in rem_base_ids),
    {"exact_full_remnant_base_solids":len(rem_base_ids)})
add("matched_wrong_control_same_stock_clip_mask",
    all(b[:5]==w[k][:5] for k,b in d.items()) and set(d)==set(w),
    {"matched_damaged_brick_ids":len(d)})
for state in ("Intact","Damaged","Destroyed"):
    rec=m[state]
    add("closed_generated_cells_"+state.lower(),
        rec["beds"]["closed_cells"]==len(rec["course"]) and
        all(row["closed_cells"]==len(row["stock"]) for row in rec["course"]),
        {"closed_bricks":len(solids(state)),"closed_mortar_beds":rec["beds"]["closed_cells"]})
mins = {key: min(
    [d for row in rec["course"] for d in row["min_axial_spacing_m"]] + rec["beds"]["min_axial_spacing_m"]
) for key,rec in m.items() if [d for row in rec["course"] for d in row["min_axial_spacing_m"]]}
add("no_folded_clipped_boundary_ring_along_end_axis",len(mins)==5 and min(mins.values())>=0,
    {key:round(val*1e3,6) for key,val in mins.items()})
actual,negative,remnant=map(extent,("Damaged","Wrong_FlatCut","Destroyed"))
result={}
for key, seq in (("damaged",actual),("flat_control",negative),("remnant",remnant)):
    result[key]={ "cut_cells":len(seq),"span_min_mm":round(min(seq)*1e3,3),
        "span_median_mm":round(statistics.median(seq)*1e3,3),"span_max_mm":round(max(seq)*1e3,3)}
add("nonplanar_interior_true_vs_flat_wrong_control",
    len(actual)>=5 and len(actual)==len(negative) and min(actual)>.021 and not any(negative)
    and len(remnant)>0 and min(remnant)>.021,result)
add("flat_control_excluded_from_native_project",
    not any("wrong" in p.name.lower() for p in (BASE/"prefab/art").iterdir()))
for state in ("intact","damaged","destroyed","fragments"):
    path=BASE/"prefab/art"/f"epwall_{state}.glb"
    g=glb(path)
    gltf_mats=g.get("materials",[])
    add("GLB_self_contained_"+state,
        len(gltf_mats)>0 and not any("uri" in b for b in g["buffers"]) and
        all("bufferView" in x and "uri" not in x for x in g["images"]) and
        all("normalTexture" in mat and
            "metallicRoughnessTexture" in mat["pbrMetallicRoughness"] and
            "baseColorTexture" in mat["pbrMetallicRoughness"] and
            mat["pbrMetallicRoughness"].get("metallicFactor")==0
            for mat in gltf_mats),
        {"sha256":sha(path),"bytes":path.stat().st_size,"images":len(g["images"]),
         "meshes":len(g["meshes"]),"materials":[mat["name"] for mat in gltf_mats]})
reopen=BASE/"proof/edited_volume_receipt.json"
if reopen.exists():
    g=json.loads(reopen.read_text())
    add("readback_exact_saved_cut_volumes",
        g["pass"] and g["source_sha256"]==sha(BASE/"source/E-PWALL-001.blend") and
        sum(len(v) for v in g["states"].values())==37 and
        all(c["degenerate_faces"]==0 and c["signed_volume_art_only_liters"]>0
            for cells in g["states"].values() for c in cells),
        {"saved_source_sha256":g["source_sha256"],"receipt_sha256":sha(reopen),
         "checked_cells":sum(len(v) for v in g["states"].values())})
else:
    add("readback_exact_saved_cut_volumes",False)
receipt=BASE/"proof/engine_receipt.json"
if receipt.exists():
    e=json.loads(receipt.read_text())
    add("native_engine_proof",e.get("pass",False) and all(x["pass"] for x in e["checks"].values()),
        {"engine":e["metrics"]["engine"],"checks":len(e["checks"]),"sha256":sha(receipt)})
else:
    add("native_engine_proof",False,"no current native report")
expected={"01_intact_standing","02_damaged_standing","03_damaged_reverse","04_cut_clay",
          "05_wrong_flat_cut_clay","06_destroyed_standing","07_cut_material"}
render_ledger=BASE/"proof"/"render_receipts.json"
selected="full"
if not render_ledger.exists():
    render_ledger=BASE/"proof"/"render_quick_receipts.json"
    selected="quick"
if render_ledger.exists():
    v=json.loads(render_ledger.read_text())
    pinned=sha(BASE/"source/E-PWALL-001.blend")
    add("all_present_real_renders_match_current_source_and_bytes",
        all(x["input_scene_sha256"]==pinned and sha(BASE/x["path"])==x["sha256"] for x in v.values()),
        {"last_mode":selected,"recorded_plates":list(v)})
    keys=("04_cut_clay","05_wrong_flat_cut_clay")
    if all(k in v for k in keys):
        a,b=(v[k] for k in keys)
        imgs=[np.asarray(Image.open(BASE/x["path"]).convert("RGB"),dtype=np.float32)/255 for x in (a,b)]
        dif=np.mean(np.abs(imgs[0]-imgs[1]),axis=2)
        h,j=dif.shape
        def area(x,y,z,t):
            patch=dif[int(h*y):int(h*t),int(j*x):int(j*z)]
            return {"mean_rgb_delta":round(float(patch.mean()),6),
                    "share_above_4pct_rgb_delta":round(float((patch>.04).mean()),6),
                    "pixels":int(patch.size)}
        add("exact_camera_and_gray_override_for_fracture_wrong_pair",
            a["camera_matrix_blender"]==b["camera_matrix_blender"] and a["lens_mm"]==b["lens_mm"]
            and a["resolution"]==b["resolution"] and a["clay_all_material_override"]
            and b["clay_all_material_override"] and a["max_spp"]==b["max_spp"],
            {"cut_region":area(.39,.24,.76,.89),"opposite_stock_control_region":area(.03,.24,.35,.89),
             "samples_cap_per_plate":a["max_spp"],"comparison":"pixel change is diagnostic only, not a rubric score"})
    if args.require_full_renders:
        add("all_required_high_sample_plates",expected<=v.keys() and all(
            v[key]["max_spp"]==64 and v[key]["resolution"]==[1152,864] for key in expected),
            {"present":sorted(v),"remaining":sorted(expected-v.keys())})
elif args.require_full_renders:
    add("all_required_high_sample_plates",False)
payload={"schema":"E-PWALL-001-technical-review/1","pass":all(x["passed"] for x in checks.values()),
         "files_changed":"private scratch only","checks":checks}
if args.output: args.output.write_text(json.dumps(payload,indent=2)+"\n")
print(json.dumps({"pass":payload["pass"],"checks":len(checks),"failures":[k for k,v in checks.items() if not v["passed"]]},indent=2))
raise SystemExit(0 if payload["pass"] else 5)
