"""Create a frozen Unreal import pair from a single pinned FPS-Game OBJ.

Writes only a new output directory. No UE calls, installations, online operations
or approval claims. Numeric OBJ coordinates have no embedded unit metadata.
"""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path

BASE = "be942a2dde57232413cd92770fc3d3f1032d11c0"
SOURCE_SHA = "a01954b69bd29b625411d3ca8ec9121cbf9b1d130d3da91effa0bb70d730b1ad"
SOURCE_GIT_BLOB = "b9f82d3d30ddc4b4de22eddf75b290e97fafc1e8"
SOURCE_BYTES = 2260895

def digest(data):
    return hashlib.sha256(data).hexdigest()

def demand(ok, message):
    if not ok:
        raise ValueError(message)

def parse(data):
    verts, tris = [], []
    for line in data.decode("ascii").splitlines():
        t = line.split()
        if not t or t[0].startswith("#"):
            continue
        demand(len(t) == 4 and t[0] in ("v", "f"), "Unexpected source OBJ row")
        if t[0] == "v":
            p = tuple(Decimal(x) for x in t[1:])
            demand(all(n.is_finite() for n in p), "Nonfinite source position")
            verts.append(p)
        else:
            tri = tuple(int(x) for x in t[1:])
            demand(len(set(tri)) == 3, "Repeated index in triangle")
            tris.append(tri)
    demand((len(verts), len(tris)) == (29882, 59760), "Pinned fixture counts changed")
    demand(all(1 <= i <= len(verts) for t in tris for i in t), "Invalid OBJ index")
    return verts, tris

def metrics(vertices):
    columns = list(zip(*vertices))
    lo, hi = list(map(min, columns)), list(map(max, columns))
    return {"min": [float(v) for v in lo], "max": [float(v) for v in hi],
            "size": [float(b - a) for a,b in zip(lo,hi)]}

def make_variant(out, name, scale, verts, tris):
    positions = [tuple(n * scale for n in v) for v in verts]
    tag = f"{name}: pinned unit diagnostic. Numeric coordinates only; import profile must be fixed."
    body = [f"# {tag}", f"o {name}"]
    body += ["v " + " ".join(format(n, ".9f") for n in t) for t in positions]
    body += ["f " + " ".join(str(n) for n in t) for t in tris]
    data = ("\n".join(body) + "\n").encode("ascii")
    target = out / f"{name}.obj"
    with target.open("xb") as f:
        f.write(data)
    return {"file": target.name, "sha256": digest(data), "bytes": len(data),
            "factor_applied_to_mm_source": str(scale), "obj_coordinate_bounds": metrics(positions)}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pinned_jamb_obj", type=Path)
    ap.add_argument("fresh_output", type=Path)
    ar = ap.parse_args()
    raw = ar.pinned_jamb_obj.read_bytes()
    demand(len(raw) == SOURCE_BYTES and digest(raw) == SOURCE_SHA, "Not the pinned v7 jamb OBJ")
    verts, tris = parse(raw)
    original = metrics(verts)
    demand(original["size"] == [120,60,40], "Source dimensions changed")
    out = ar.fresh_output
    out.mkdir(parents=True, exist_ok=False)
    pos = make_variant(out, "SM_F02_Positive", Decimal("0.1"), verts, tris)
    bad = make_variant(out, "SM_F02_WrongUnits", Decimal("1.0"), verts, tris)
    demand(pos["obj_coordinate_bounds"]["size"] == [12,6,4] and
           bad["obj_coordinate_bounds"]["size"] == [120,60,40], "Derived dimensions changed")
    manifest = {"base": BASE, "scope": "Offline OBJ preparation only; Unreal import and readback not run.",
                "source": {"path": "DOT-FPS-Production-v7/primitives/bench/jamb.obj", "sha256": SOURCE_SHA,
                           "git_blob": SOURCE_GIT_BLOB, "bytes": SOURCE_BYTES, "bounds_mm": original},
                "topology_in_both_before_import": {"vertices": len(verts), "triangles": len(tris)},
                "positive": pos, "negative": bad,
                "receiver_contract": {"units": "cm", "expected_positive_size_in_authored_axis_order": [12,6,4],
                                      "expected_negative_size_in_authored_axis_order": [120,60,40],
                                      "component_tolerance_cm": 0.01}}
    with (out / "fixture-plan.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    print("PREPARED_NOT_IMPORTED_YET", pos["sha256"], bad["sha256"])

if __name__ == "__main__":
    main()
