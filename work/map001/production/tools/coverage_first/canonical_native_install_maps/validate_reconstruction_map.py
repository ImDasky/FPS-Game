"""Read-only preflight for the nine exact source-to-native BOM records.
Does not write/install/import a project. A successful preflight is not acceptance.
"""
import argparse
import copy
import hashlib
import json
import pathlib
import re

HEX64 = re.compile(r"^[0-9a-f]{64}$")
HEX40 = re.compile(r"^[0-9a-f]{40}$")
def digest(b):
    return hashlib.sha256(b).hexdigest()

def native_path_ok(p):
    pp = pathlib.PurePosixPath(p)
    return not pp.is_absolute() and not any(x in ("", ".", "..", ".godot") for x in pp.parts) and "\\" not in p and ":" not in p

def normalized_params(p):
    return {k: re.sub(r"\s*,\s*", ",", v) if v.startswith("Vector3(") else v for k,v in p.items()}

def check(data, hosts=None):
    """Return a list of exact preflight failures, never alter a candidate."""
    errs = []
    for name, cohort in data["cohorts"].items():
        known = {}
        for row in cohort["raw_native_source_locators"]:
            q = row["native_path"]
            source = row.get("source", {})
            kind = source.get("kind")
            if not native_path_ok(q): errs.append(f"{name}: unsafe native path {q}")
            if q in known: errs.append(f"{name}: multiple writers for {q}")
            known[q] = row
            if not HEX64.fullmatch(str(source.get("sha256", ""))) or not isinstance(source.get("bytes"),int):
                errs.append(f"{name}: missing exact body pin {q}")
            if kind == "CANONICAL_ORDINARY_GIT":
                if not HEX40.fullmatch(str(source.get("git_blob",""))) or not str(source.get("path","")).startswith("work/"):
                    errs.append(f"{name}: incomplete canonical source {q}")
            elif kind == "EXISTING_RETAINED_LIBRARY_ARCHIVE_MEMBER":
                if not HEX64.fullmatch(str(source.get("archive_sha256",""))) or not source.get("member") or not source.get("local_actual_archive_readback_verified"):
                    errs.append(f"{name}: incomplete archive member {q}")
            elif kind == "GENERATE_ISOLATED_PROJECT_CONFIG":
                b = ("\n".join(source["utf8_config_lines"])+("\n" if source["newline_terminated"] else "")).encode()
                if len(b)!=source.get("bytes") or digest(b)!=source.get("sha256"):
                    errs.append(f"{name}: isolated project recipe changed {q}")
            elif kind == "DERIVE_ORDERED_JSON_FROM_CANONICAL":
                if not source.get("exact_historical_generated_bytes_recomputed") or len(source.get("input_source_locators",[]))!=4:
                    errs.append(f"{name}: derived expected source pin incomplete {q}")
            else: errs.append(f"{name}: invalid source location kind {q}")
            is_required_import=pathlib.PurePosixPath(q).suffix in (".png",".obj",".glb")
            im=row.get("required_import")
            if is_required_import and not im: errs.append(f"{name}: missing actual import setting record {q}")
            if im:
                sem=normalized_params(im["effective_params"])
                if digest(json.dumps(sem,sort_keys=True,separators=(",",":")).encode())!=im["semantic_params_sha256"]:
                    errs.append(f"{name}: actual import settings modified {q}")
                if im["mode"]=="SETTINGS_ONLY_RECONSTRUCTION_REQUIRED" and not im.get("hold"):
                    errs.append(f"{name}: missing reconstruction hold {q}")
                if im["mode"]=="RELOCATE_CANONICAL_SIDECAR_IF_EFFECTIVE_PARAMS_EQUAL" and not im.get("canonical_effective_semantic_params_equal"):
                    errs.append(f"{name}: relocated settings not equivalent {q}")
                if not im.get("actual_historical_import_cache"):
                    errs.append(f"{name}: no historical cache evidence {q}")
            if hosts and name in hosts:
                p=hosts[name]/q
                if not p.is_file():
                    errs.append(f"{name}: missing historical source {q}")
                    continue
                b=p.read_bytes()
                if digest(b)!=source.get("sha256") or len(b)!=source.get("bytes"):
                    errs.append(f"{name}: historical source body differs {q}")
                if im:
                    s=pathlib.Path(str(p)+".import")
                    if not s.is_file() or digest(s.read_bytes())!=im["historical_native_sidecar_sha256"]:
                        errs.append(f"{name}: historical import sidecar body differs {q}")
                    for c in im["actual_historical_import_cache"]:
                        cpath=hosts[name]/c["native_path"]
                        if "sha256" not in c or not cpath.is_file() or digest(cpath.read_bytes())!=c["sha256"]:
                            errs.append(f"{name}: historical native cache missing/differs {c['native_path']}")
        if cohort["raw_native_required_count"]!=len(known):
            errs.append(f"{name}: incomplete required source set")
        for a,b in cohort["declared_edges"]:
            if a not in known or b not in known:
                errs.append(f"{name}: unresolved original native edge {a} -> {b}")
        for q in cohort["original_known_runtime_roots"]:
            if q not in known: errs.append(f"{name}: missing original native scene root {q}")
    return errs

def selftest(data):
    checks=[]
    original=check(data)
    assert not original, original
    checks.append({"control":"positive exact existing map","expected_errors":0,"observed":original})
    q=copy.deepcopy(data);q["cohorts"]["C"]["raw_native_source_locators"].pop(0)
    observed=check(q); assert observed and any("required source set" in x for x in observed)
    checks.append({"control":"remove one exact existing C source","observed":observed})
    q=copy.deepcopy(data);q["cohorts"]["A"]["raw_native_source_locators"].append(copy.deepcopy(q["cohorts"]["A"]["raw_native_source_locators"][0]))
    observed=check(q);assert any("multiple writers" in x for x in observed)
    checks.append({"control":"planted second native writer","observed":observed})
    q=copy.deepcopy(data);s=next(a["required_import"] for a in q["cohorts"]["D"]["raw_native_source_locators"] if "required_import" in a);s["effective_params"]["meshes/generate_lods"]="false"
    observed=check(q);assert any("import settings modified" in x for x in observed)
    checks.append({"control":"alter actual D imported source settings","observed":observed})
    q=copy.deepcopy(data);a=next(a for a in q["cohorts"]["D"]["raw_native_source_locators"] if a["source"]["kind"]=="EXISTING_RETAINED_LIBRARY_ARCHIVE_MEMBER");a["source"]["archive_sha256"]=""
    observed=check(q);assert any("incomplete archive member" in x for x in observed)
    checks.append({"control":"remove actual retained GLB archive pin","observed":observed})
    return checks

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("manifest",type=pathlib.Path);p.add_argument("--historical-host",action="append",default=[]);p.add_argument("--selftest",action="store_true")
    a=p.parse_args();d=json.loads(a.manifest.read_text())
    hosts=dict((n,pathlib.Path(q)) for n,q in (x.split("=",1) for x in a.historical_host))
    errors=check(d,hosts)
    o={"scope":"Read-only BOM and optional existing source/import/cache hash preflight; no new native run, art or approval.","cohorts":len(d["cohorts"]),"historical_host_count":len(hosts),"errors":errors,"negative_controls":selftest(d) if a.selftest else []}
    print(json.dumps(o,indent=2))
    raise SystemExit(bool(errors))
