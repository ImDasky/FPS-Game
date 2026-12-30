"""Known root current-draft reader, explicit current authority dispatch by SAME-COMMIT index+receipt.
No fallback. Current physical expanded may be historical in v2. No repository writes or source changes.
"""
import argparse,json,pathlib,sys
import normalize_draft_registry as n
import verified_registry_snapshot as v
import verified_normalized_authority as a
from verified_registry_projection import materialize_legacy
def read_current(receipt,receipt_blob,normalized,index,index_blob,physical_expanded_same_commit_api_blob):
    r=n.strict_json(v.exact_identity(pathlib.Path(receipt).read_bytes(),receipt_blob))
    idx=n.strict_json(v.exact_identity(pathlib.Path(index).read_bytes(),index_blob))["draft_coverage"]
    if idx.get("registry_authority")=="dual-snapshot" and r.get("schema")==v.RECEIPT_SCHEMA:
        n.require(physical_expanded_same_commit_api_blob==r["expanded_snapshot"]["git_blob"],"current physical expanded compatibility API Git blob differs from dual receipt")
        raw,view=v.read_pinned(receipt,receipt_blob,normalized,"normalized",index=index,expected_index_blob=index_blob,require_current_index_snapshot_pin=True)
        physical={"state":"CURRENT","actual_Git_blob":physical_expanded_same_commit_api_blob,"actual_current_count":view["new_verified_editable_native_candidates"],"path":v.EXPANDED}
        authority="dual-snapshot"
    elif idx.get("registry_authority")=="normalized-only" and r.get("schema")==a.SCHEMA:
        raw,view=a.read_authoritative(receipt,receipt_blob,normalized,index,index_blob,physical_expanded_same_commit_api_blob)
        history=r["historical_expanded_compatibility"]
        physical={"state":a.LEGACY_STATE,"actual_Git_blob":physical_expanded_same_commit_api_blob,"historical_count":history["draft_count"],"historical_as_of":history["as_of"],"historical_last_verified_current_commit":history["last_verified_current_commit"],"path":history["path"]}
        authority="normalized-only"
    else:raise ValueError("current index/receipt authority mismatch or unavailable explicit strict migration; refuse stale fallback")
    return raw,{"current_registry_authority":authority,"actual_current_projection_git_blob":n.git_blob(raw),"actual_current_projection_sha256":n.sha(raw),"actual_current_projection_bytes":len(raw),"physical_expanded_compatibility":physical,"actual_current_draft_report":view,"unknown_external_readers_not_automatically_migrated":True}
def plan_current(receipt,receipt_blob,manifest,index,index_blob,physical_expanded_same_commit_api_blob):
    r=n.strict_json(v.exact_identity(pathlib.Path(receipt).read_bytes(),receipt_blob))
    idx=n.strict_json(v.exact_identity(pathlib.Path(index).read_bytes(),index_blob))["draft_coverage"]
    if idx.get("registry_authority")=="dual-snapshot" and r.get("schema")==v.RECEIPT_SCHEMA:
        n.require(physical_expanded_same_commit_api_blob==r["expanded_snapshot"]["git_blob"]==idx.get("expanded_registry_git_blob") and idx.get("normalized_snapshot_receipt_git_blob")==receipt_blob,"dual current metadata pins differ")
        return v.fetch_plan(receipt,receipt_blob,manifest)
    if idx.get("registry_authority")=="normalized-only" and r.get("schema")==a.SCHEMA:
        n.require(idx.get("expanded_registry_git_blob")==r["current_expanded_projection"]["git_blob"] and idx.get("normalized_snapshot_receipt_git_blob")==receipt_blob,"v2 projected current identity differs")
        n.require(idx.get("registry_legacy_pointer_only")is True and idx.get("expanded_compatibility_state")==a.LEGACY_STATE and idx.get("expanded_compatibility_snapshot")==r["historical_expanded_compatibility"] and physical_expanded_same_commit_api_blob==r["historical_expanded_compatibility"]["git_blob"],"v2 historical physical compatibility mismatch")
        rr,m,paths=a.active_fetch_plan(receipt,receipt_blob,manifest)
        return {"scope":"Fetch all active v2 current metadata at same pinned commit; historical expanded file not current.","paths":[{"repository_path":v.NORMALIZED+"/"+p,"native_relative_path":p}for p in paths]}
    raise ValueError("explicit index/receipt authority mismatch")
def main():
    p=argparse.ArgumentParser(description=__doc__);q=p.add_subparsers(dest="action",required=True)
    for mode in ("read","fetch-plan"):
        b=q.add_parser(mode);b.add_argument("receipt",type=pathlib.Path);b.add_argument("receipt_blob")
        b.add_argument("normalized_or_manifest",type=pathlib.Path);b.add_argument("current_index",type=pathlib.Path);b.add_argument("current_index_blob");b.add_argument("physical_expanded_same_commit_api_blob")
        if mode=="read":b.add_argument("--summary",action="store_true");b.add_argument("--new-local-expanded-output",type=pathlib.Path)
    x=p.parse_args()
    if x.action=="fetch-plan":print(json.dumps(plan_current(x.receipt,x.receipt_blob,x.normalized_or_manifest,x.current_index,x.current_index_blob,x.physical_expanded_same_commit_api_blob),indent=2));return
    raw,report=read_current(x.receipt,x.receipt_blob,x.normalized_or_manifest,x.current_index,x.current_index_blob,x.physical_expanded_same_commit_api_blob)
    if x.new_local_expanded_output:materialize_legacy(raw,x.new_local_expanded_output)
    elif x.summary:print(json.dumps(report,indent=2))
    else:sys.stdout.buffer.write(raw)
if __name__=="__main__":main()
