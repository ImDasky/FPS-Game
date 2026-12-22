#!/usr/bin/env python3
"""Run a fresh native Godot GLB import and compare a separately measured reference."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile


TOLERANCE_M = 0.00010
DIRECTIONS = [[1.0, 0.21, 0.13], [-0.43, 0.83, 0.51], [0.31, -0.67, 0.62], [0.52, 0.10, -0.87]]
ARMS = ["intact", "mirror_z", "foreign_body"]
STAMP = "G17_RESULT="
SCOPE = "Visual geometry and imported node isolation only; no collision equivalence, materials, rendering, or human review."


def hash_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def portable_metadata(path):
    """Require a self-contained GLB. Metadata supplies no measurement ground truth."""
    with path.open("rb") as f:
        prefix = f.read(20)
        if len(prefix) != 20:
            raise ValueError("Missing GLB 2.0 header.")
        magic, rev, size, json_size, kind = struct.unpack("<4sIII4s",prefix)
        if (magic, rev, kind) != (b"glTF",2,b"JSON") or size != path.stat().st_size or not 0 < json_size <= min(size - 20, 16*1024*1024):
            raise ValueError("Invalid GLB container.")
        meta = json.loads(f.read(json_size))
    for item in meta.get("buffers", []) + meta.get("images", []):
        loc = item.get("uri")
        if loc is not None and not (isinstance(loc, str) and loc.startswith("data:")):
            raise ValueError("External GLB dependency is not portable.")
    return {"meshes":len(meta.get("meshes",[])), "embedded_images":len(meta.get("images",[]))}


def feature(row):
    v = row["min_m"] + row["max_m"] + [x for pair in row["supports_m"] for x in pair]
    if len(v) != 14 or not all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in v):
        raise ValueError("Invalid mesh bounds/anchor data.")
    count = row["triangles"]
    if not isinstance(count, int) or isinstance(count,bool) or count <= 0:
        raise ValueError("Invalid triangle count.")
    if any(a>b for a,b in zip(row["min_m"],row["max_m"])):
        raise ValueError("Inverted bounds.")
    return count, v


def max_delta(a, b):
    return max(abs(x-y) for x,y in zip(a,b,strict=True))


def match_geometry(ref, actual):
    """Maximum one-to-one match, independent of glTF/Blender object naming and order."""
    expected = [feature(row) for row in ref]
    found = [feature(row) for row in actual]
    adjacency = [
        [i for i,(t,f) in enumerate(found) if t==st and max_delta(sf,f)<=TOLERANCE_M]
        for st,sf in expected
    ]
    taken = {}
    def augment(src, seen):
        for target in adjacency[src]:
            if target in seen:
                continue
            seen.add(target)
            if target not in taken or augment(taken[target],seen):
                taken[target] = src
                return True
        return False
    for i in sorted(range(len(ref)),key=lambda k:len(adjacency[k])):
        augment(i,set())
    return {source:target for target,source in taken.items()}


def bary_box(row):
    return [(a+b)/2 for a,b in zip(row["min_m"],row["max_m"],strict=True)]


def measure(ref, arm):
    rows = arm["meshes"]
    if not rows or any("error" in row or not row.get("visible") for row in rows):
        raise ValueError("Expected finite, visible, populated mesh instances.")
    pairs = match_geometry(ref["meshes"],rows)
    lo = [min(x["min_m"][i] for x in rows) for i in range(3)]
    hi = [max(x["max_m"][i] for x in rows) for i in range(3)]
    triangles = sum(x["triangles"] for x in rows)
    bounds_ok = max_delta(lo+hi,ref["min_m"]+ref["max_m"])<=TOLERANCE_M
    all_matched = len(pairs)==len(ref["meshes"])==len(rows)
    foreign = arm["physics_nodes"]
    unmatched = [r for j,r in enumerate(rows) if j not in pairs.values()]
    mismatches = []
    if arm["arm"]=="intact":
        for i,r in enumerate(ref["meshes"]):
            if i in pairs:
                continue
            same_count = [q for q in unmatched if q["triangles"]==r["triangles"]]
            if not same_count:
                continue
            rfeat = feature(r)[1]
            closest = min(same_count,key=lambda q:max_delta(rfeat,feature(q)[1]))
            nfeat = feature(closest)[1]
            mismatches.append({"nearest_same_count_node":closest["node"],"source":r["source_object"],
                               "max_bound_delta_m":max_delta(rfeat[:6],nfeat[:6]),
                               "max_support_delta_m":max_delta(rfeat[6:],nfeat[6:])})
    anchors = []
    for i,j in sorted(pairs.items()):
        expected, actual = ref["meshes"][i], rows[j]
        if expected.get("source_type")=="FONT":
            a,b = bary_box(expected), bary_box(actual)
            anchors.append({"source":expected["source_object"],"node":actual["node"],
                "source_bbox_center_m":a,"native_bbox_center_m":b,"max_delta_m":max_delta(a,b)})
    return {
        "engine":arm["engine"],
        "meshes":len(rows),
        "triangles":triangles,
        "min_m":lo,"max_m":hi,
        "matched_meshes":len(pairs),
        "compressed_surfaces":sum(x["compressed_surfaces"] for x in rows),
        "max_matched_component_delta_m":max((max_delta(feature(ref["meshes"][i])[1],feature(rows[j])[1])
                                           for i,j in pairs.items()),default=None),
        "landmark_bbox_centers":anchors,
        "unmatched_sources":[r["source_object"] for i,r in enumerate(ref["meshes"]) if i not in pairs],
        "unmatched_native_nodes":[r["node"] for r in unmatched],
        "nearest_unmatched_pairs":mismatches,
        "native_physics_nodes":foreign,
        "gates":{"aggregate_bounds":bounds_ok,"triangle_count":triangles==ref["triangles"],
                 "per_mesh_bounds_and_support_anchors":all_matched,"visuals_contain_no_physics":not foreign},
    }


def native_run(godot, project, env, *args):
    p = subprocess.run([godot,"--headless","--path",str(project),*args],
                       env=env,capture_output=True,text=True,timeout=100)
    if p.returncode or "ERROR:" in p.stderr or "SCRIPT ERROR" in p.stderr:
        raise ValueError(f"Native Godot failed: {p.returncode}\n{p.stdout}\n{p.stderr}")
    return p.stdout


def audit(asset, ref_path, godot, precision):
    ref = json.loads(ref_path.read_text())
    if ref["directions"] != DIRECTIONS or not ref["meshes"] or sum(row["triangles"] for row in ref["meshes"]) != ref["triangles"]:
        raise ValueError("Invalid independent source reference.")
    metadata = portable_metadata(asset)
    input_sha = hash_file(asset)
    with tempfile.TemporaryDirectory(prefix="fps-g17-") as temp:
        tmp=Path(temp); p=tmp/"project"; p.mkdir()
        cache = tmp/"cache"; cache.mkdir()
        env = dict(os.environ,XDG_CACHE_HOME=str(cache),XDG_CONFIG_HOME=str(tmp/"config"),
                   XDG_DATA_HOME=str(tmp/"data"),GODOT_SILENCE_ROOT_WARNING="1",LC_ALL="C")
        (p/"project.godot").write_text('config_version=5\n[application]\nconfig/name="G17 visual audit"\n'
                                      '[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
        shutil.copyfile(asset,p/"asset.glb")
        if hash_file(p/"asset.glb") != input_sha:
            raise ValueError("Changed GLB during staging.")
        shutil.copyfile(Path(__file__).resolve().parent/"inspect_visual.gd",p/"inspect_visual.gd")
        native_run(godot,p,env,"--editor","--import")
        sidecar = p/"asset.glb.import"
        option = "meshes/force_disable_compression"
        if precision:
            settings = sidecar.read_text()
            if settings.count(option+"=false")!=1:
                raise ValueError("Expected Godot-generated default mesh compression parameter.")
            sidecar.write_text(settings.replace(option+"=false",option+"=true"))
            # Only this run's disposable cache is removed to force a fresh native import.
            shutil.rmtree(p/".godot")
            native_run(godot,p,env,"--editor","--import")
        expected_param = option+("=true" if precision else "=false")
        if expected_param not in sidecar.read_text().splitlines():
            raise ValueError("Import compression profile did not persist.")
        def one_arm(case):
            out = native_run(godot,p,env,"--script","res://inspect_visual.gd","--",case)
            hits = [line[len(STAMP):] for line in out.splitlines() if line.startswith(STAMP)]
            if len(hits)!=1:
                raise ValueError(f"Expected one native report from {case}: {out}")
            readback = json.loads(hits[0])
            if readback["arm"] != case:
                raise ValueError("Unexpected fixture arm.")
            return readback
        arms = {k:one_arm(k) for k in ARMS}
        independent_again = (one_arm("intact")==arms["intact"])
    data = {k:measure(ref,v) for k,v in arms.items()}
    actual, wrong, foreign = (data[k]["gates"] for k in ARMS)
    positive_passed = all(actual.values()) and independent_again
    mirror_detected = (wrong == {"aggregate_bounds":True,"triangle_count":True,
                                  "per_mesh_bounds_and_support_anchors":False,"visuals_contain_no_physics":True}
                       and data["mirror_z"]["matched_meshes"] < data["intact"]["matched_meshes"])
    foreign_detected = (not foreign["visuals_contain_no_physics"] and actual["visuals_contain_no_physics"]
                        and arms["foreign_body"]["meshes"]==arms["intact"]["meshes"])
    return {
        "scope":SCOPE,"source_sha256":ref.get("source_sha256"),"asset_sha256":input_sha,
        "reference_sha256":hash_file(ref_path),"source_triangles":ref["triangles"],
        "portability":metadata,"threshold_m":TOLERANCE_M,"import_parameter":expected_param,
        "intact_readback_identical_across_two_processes":independent_again,
        "mirror_detected_without_bounds_or_triangle_change":mirror_detected,
        "collision_injection_detected_without_geometry_change":foreign_detected,
        "gates_passed":positive_passed and mirror_detected and foreign_detected,
        "native":data,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("asset",type=Path)
    cli.add_argument("reference",type=Path)
    cli.add_argument("report",type=Path)
    cli.add_argument("--godot",default="godot")
    cli.add_argument("--position-precision",action="store_true",help="Set the fixture's Godot force_disable_compression import option.")
    args = cli.parse_args()
    if args.report.exists():
        cli.error("Use a fresh report destination.")
    report = audit(args.asset,args.reference,args.godot,args.position_precision)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    with args.report.open("x",encoding="utf-8") as f:
        json.dump(report,f,indent=2,sort_keys=True); f.write("\n")
    print(f"{args.report}: native visual checks passed={report['gates_passed']}")
    raise SystemExit(0 if report["gates_passed"] else 1)
