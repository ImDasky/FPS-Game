"""Pure evidence checks for the Relay F02 synthetic import pair. No UE dependency."""
import math
import re

TOL_CM = 0.01
GOOD_CM = (12.0, 6.0, 4.0)
BAD_CM = (120.0, 60.0, 40.0)
ZERO = (0.0, 0.0, 0.0)

class EvidenceError(ValueError):
    pass

def need(ok, message):
    if not ok:
        raise EvidenceError(message)

def package_prefix(run_id):
    need(isinstance(run_id, str) and re.fullmatch(r"run_[a-z0-9][a-z0-9_]{0,23}", run_id),
         "Choose a fresh run_[a-z0-9...] identifier (no separators).")
    return "/Game/RelayF02/" + run_id

def axis_map(values):
    need(isinstance(values, (tuple, list)) and len(values) == 3 and
         all(type(x) is int for x in values) and {abs(x) for x in values} == {1, 2, 3},
         "Axis map must be a signed permutation of the UE X/Y/Z indices 1,2,3.")
    return tuple(values)

def vector(values):
    need(isinstance(values, (tuple, list)) and len(values) == 3 and
         all(type(x) in (int, float) for x in values), "Expected a numeric XYZ triple.")
    try:
        result = tuple(float(x) for x in values)
    except OverflowError as exc:
        raise EvidenceError("Nonfinite XYZ") from exc
    need(all(math.isfinite(x) for x in result), "Nonfinite XYZ")
    return result

def within(actual, expected):
    # Compare to the rounded binary64 endpoints directly. Subtracting two
    # nearby lengths can turn the decimal boundary into 0.010000000000005.
    # The immediately adjacent float outside either endpoint still fails.
    return all(math.isfinite(a) and math.isfinite(b) and b - TOL_CM <= a <= b + TOL_CM
               for a,b in zip(actual, expected, strict=True))

def measure(read, mapping):
    """Map asset-local min/max to authored axes, never sort dimensions or use actor scale."""
    mapping = axis_map(mapping)
    need(type(read["lod0_vertices"]) is int and read["lod0_vertices"] >= 4 and
         type(read["lod0_triangles"]) is int and read["lod0_triangles"] >= 2,
         "Missing nonempty LOD0 render geometry.")
    for key in ("negative_extension_cm", "positive_extension_cm"):
        need(vector(read[key]) == ZERO, "Padded asset bounds are not mesh evidence.")
    lo, hi = vector(read["min_cm"]), vector(read["max_cm"])
    need(all(b > a and math.isfinite(b-a) for a,b in zip(lo,hi)),
         "Empty, inverted, or invalid local bounds.")
    a = tuple(lo[i-1] if i > 0 else -hi[-i-1] for i in mapping)
    b = tuple(hi[i-1] if i > 0 else -lo[-i-1] for i in mapping)
    size = tuple(v-u for u,v in zip(a,b))
    at_origin = within(a, ZERO)
    is_correct_size = within(size, GOOD_CM)
    return {"authored_min_cm": a, "authored_max_cm": b, "full_size_cm": size,
            "positive_guard": ("REJECT_ORIGIN" if not at_origin else
                               "PASS_SCALE" if is_correct_size else "REJECT_SCALE")}

def judge_pair(positive, negative, mapping):
    p, n = measure(positive,mapping), measure(negative,mapping)
    requirements = {
        "correct_passes": p["positive_guard"] == "PASS_SCALE",
        "control_hits_same_scale_guard": n["positive_guard"] == "REJECT_SCALE",
        "control_actually_is_10x": within(n["full_size_cm"], BAD_CM),
    }
    return {"passed": all(requirements.values()), "tolerance_cm": TOL_CM,
            "requirements": requirements, "positive": p, "negative": n}
