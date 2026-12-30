"""Exact active native revision/role preflight; only explicit current canonical+runtime paths.
Prior historical same-named/identical-blob scenes are not valid replacement identities.
Does not install, mutate, approve or rerun a native quality gate.
"""
import argparse,json,pathlib,re,hashlib
def load(path):return json.loads(pathlib.Path(path).read_bytes())
def canonical_identity(r):
    return (r.get("role"),r.get("canonical_path"),r.get("native_path"),r.get("git_blob"),r.get("sha256"),r.get("bytes"),r.get("authority"))
def check_plan(contract,plan):
    expected=contract["assets"].get(plan.get("asset_id"))
    if not expected:raise ValueError("unknown asset")
    if plan.get("active_root")!=expected["active_root"]:raise ValueError("active root canonical+runtime path precedence mismatch")
    if plan.get("revision")!=expected["active_revision"]:raise ValueError("active revision mismatch")
    actual=plan.get("roles",[]);required=expected["required_active_raw_roles"]
    ai=[canonical_identity(x)for x in actual];ei=[canonical_identity(x)for x in required]
    if len(ai)!=len(set(ai))or len(ei)!=len(set(ei)):raise ValueError("duplicate role identity")
    if sorted(ai,key=str)!=sorted(ei,key=str):raise ValueError("missing or wrong exact active role/path/body/source authority")
    runtime={}
    for x in actual:
        p=x["native_path"];token=(x.get("canonical_path"),x["git_blob"],x["sha256"],x["bytes"])
        if p in runtime and runtime[p]!=token:raise ValueError("multiple conflicting bodies for one actual native runtime path")
        runtime[p]=token
    return {"asset_id":plan["asset_id"],"exact_roles":len(actual),"unique_native_paths":len(runtime),"active_revision":plan["revision"],"scope":"Active exact role identity and path preflight only; original gate/quality hold unchanged."}
def verify_local(contract,host_roots):
    for asset,r in contract["assets"].items():
        host=pathlib.Path(host_roots[r["host_key"]])
        for x in r["required_active_raw_roles"]:
            body=(host/x["native_path"]).read_bytes()
            if len(body)!=x["bytes"] or hashlib.sha256(body).hexdigest()!=x["sha256"] or hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body).hexdigest()!=x["git_blob"]:raise ValueError(asset+" changed/missing exact active native raw "+x["native_path"])
    return True
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("contract",type=pathlib.Path);p.add_argument("proposed_plan",nargs="?",type=pathlib.Path);p.add_argument("--emit-expected");x=p.parse_args();c=load(x.contract)
    if x.emit_expected:
        if x.proposed_plan is not None:raise ValueError("choose one of emit-expected or proposed independent plan")
        d=c["assets"][x.emit_expected]
        print(json.dumps({"asset_id":x.emit_expected,"revision":d["active_revision"],"active_root":d["active_root"],"roles":d["required_active_raw_roles"]},indent=2))
    else:
        if x.proposed_plan is None:raise ValueError("proposed plan required")
        print(json.dumps(check_plan(c,load(x.proposed_plan)),indent=2))
