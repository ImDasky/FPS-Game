"""Active-revision enforcement extension for the ordinary canonical/native BOM.
Run before any isolated reconstruction using an active overlay. Does not write,
copy, import, or load a scene; original host bytes are checked read-only.
"""
import argparse
import copy
import hashlib
import json
import pathlib
import re

def sha(b):
    return hashlib.sha256(b).hexdigest()

def git_hash(b):
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()

def selection_from_contract(d):
    return [dict(role=r["role"],native_path=r["native_path"],source=r["active_source"])
            for r in d["roles"]]

def validate_active_overlay(contract, selection, expected_geometry, prior_root=None):
    """Enforces exact selected revision (by path and body hash), one native writer."""
    errors=[]
    expected={r["role"]:r for r in contract["roles"]}
    by_role={}
    destinations=set()
    for c in selection:
        role=c.get("role")
        dest=c.get("native_path")
        if role in by_role: errors.append("multiple selections for "+str(role))
        if dest in destinations: errors.append("multiple writers for "+str(dest))
        by_role[role]=c
        destinations.add(dest)
        if role not in expected:
            errors.append("unexpected active role "+str(role))
            continue
        r=expected[role];s=c.get("source",{});a=r["active_source"]
        if dest!=r["native_path"]:errors.append("wrong native destination "+str(role))
        if any(s.get(k)!=a[k] for k in ("canonical_path","sha256","git_blob","bytes")):
            errors.append("inactive or unverified exact source "+str(role))
        if any(s.get("sha256")==z["sha256"] for z in r.get("rejected_historical_sources",[])):
            errors.append("rejected historical source "+str(role)+" "+str(s.get("sha256")))
        if prior_root is not None and s.get("canonical_path"):
            p=prior_root/s["canonical_path"]
            if not p.is_file():errors.append("missing retained body "+str(role))
            else:
                b=p.read_bytes()
                if sha(b)!=s.get("sha256") or git_hash(b)!=s.get("git_blob") or len(b)!=s.get("bytes"):errors.append("retained source body mismatch "+str(role))
    for role in expected:
        if role not in by_role:errors.append("missing active role "+role)
    if expected_geometry!=contract["active_expected_geometry"]:errors.append("inactive validation geometry expectation")
    return errors

def read_selection_from_raw_relative_prefab(contract, prior_root):
    """Actual rejected raw R1 canonical .tscn resolution; never stages or opens scene."""
    chosen=selection_from_contract(contract)
    pf=next(r for r in chosen if r["role"]=="prefab")
    pp=prior_root/pf["source"]["canonical_path"]
    t=pp.read_text()
    for role,ref in (("near_mesh","Near"),("far_mesh","Far")):
        match=re.search(r'\[ext_resource[^\]]+path="([^"]+)"[^\]]+id="'+ref+r'"\]',t)
        assert match, ref
        p=pp.parent/match.group(1);b=p.read_bytes()
        c=next(r for r in chosen if r["role"]==role)
        c["source"]={"canonical_path":p.relative_to(prior_root).as_posix(),"sha256":sha(b),"git_blob":git_hash(b),"bytes":len(b)}
        imp=pathlib.Path(str(p)+".import")
        ib=imp.read_bytes()
        c=next(r for r in chosen if r["role"]==role.replace("_mesh","_import"))
        c["source"]={"canonical_path":imp.relative_to(prior_root).as_posix(),"sha256":sha(ib),"git_blob":git_hash(ib),"bytes":len(ib)}
    return chosen

def actual_historical_overlay(contract, native_host):
    errors=[];obs=[]
    for row in contract["roles"]:
        p=native_host/row["native_path"]
        if not p.is_file():
            errors.append("missing actual prior native body "+row["role"]);continue
        b=p.read_bytes();h=sha(b)
        if h!=row["active_source"]["sha256"] or h!=row["historical_native_body_sha256"]:errors.append("prior native body identity mismatch "+row["role"])
        obs.append({"role":row["role"],"native_path":row["native_path"],"actual_sha256":h,"bytes":len(b)})
    p=native_host/contract["actual_historical_expected_json_native_path"]
    if not p.is_file() or sha(p.read_bytes())!=contract["actual_historical_expected_json_sha256"]:errors.append("actual historical expected JSON mismatch")
    return errors,obs

def selftest(contract, prior_root, native_host):
    chosen=selection_from_contract(contract)
    actual,observed=actual_historical_overlay(contract,native_host)
    errors=validate_active_overlay(contract,chosen,contract["active_expected_geometry"],prior_root)+actual
    assert not errors, errors
    controls=[{"control":"actual positive R1.1 overlay readback","errors":errors,"actual_native_bodies":observed}]
    bad=read_selection_from_raw_relative_prefab(contract,prior_root)
    failure=validate_active_overlay(contract,bad,contract["rejected_expected_geometry"],prior_root)
    assert any("rejected historical source near_mesh" in s for s in failure) and any("inactive validation geometry expectation" in s for s in failure),failure
    controls.append({"control":"actual raw canonical R1 prefab resolves rejected R1 relative Near object and import", "errors":failure,"actual_resolved_rejected_near":next(x["source"] for x in bad if x["role"]=="near_mesh"),"actual_resolved_rejected_near_import":next(x["source"] for x in bad if x["role"]=="near_import")})
    bad=copy.deepcopy(chosen);bad=[r for r in bad if r["role"]!="near_mesh"]
    failure=validate_active_overlay(contract,bad,contract["active_expected_geometry"],prior_root)
    assert "missing active role near_mesh" in failure
    controls.append({"control":"missing selected R1.1 Near role","errors":failure})
    bad=copy.deepcopy(chosen);bad.append(copy.deepcopy(next(r for r in chosen if r["role"]=="near_mesh")))
    failure=validate_active_overlay(contract,bad,contract["active_expected_geometry"],prior_root)
    assert any("multiple writers" in s for s in failure)
    controls.append({"control":"two destinations for actual active Near path","errors":failure})
    # Exact selected source geometry, not just geometry filename, must drive existing named test.
    exp=json.loads((native_host/contract["actual_historical_expected_json_native_path"]).read_text())[contract["asset_id"]]
    good=json.loads((prior_root/contract["active_expected_geometry"]["canonical_path"]).read_text())
    old=json.loads((prior_root/contract["rejected_expected_geometry"]["canonical_path"]).read_text())
    assert exp==good and exp!=old
    controls.append({"control":"actual historical test expectation selects exact corrected geometry document, not R1","active_equal":exp==good,"rejected_equal":exp==old})
    return controls

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("contract",type=pathlib.Path)
    p.add_argument("--retained-canonical-root",type=pathlib.Path,required=True)
    p.add_argument("--historical-host",type=pathlib.Path,required=True)
    a=p.parse_args()
    d=json.loads(a.contract.read_text())
    controls=selftest(d,a.retained_canonical_root,a.historical_host)
    print(json.dumps({"scope":"Active revision alias guard, actual original retained bodies and observed existing native overlay; no scene install/import/preview/acceptance.","passed":len(controls),"controls":controls},indent=2))
