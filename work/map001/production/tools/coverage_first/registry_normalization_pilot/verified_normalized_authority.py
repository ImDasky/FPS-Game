"""Explicit future normalized-authoritative mode, separate v2 receipt. Local source projection only.
Requires prior independently verified coherent remote snapshot and explicit root opt-in.
No Git, no deletion, no automatic authority change, no source/approval edits.
"""
import argparse,copy,json,pathlib,re,sys
import normalize_draft_registry as n
import verified_registry_snapshot as v
from verified_registry_projection import materialize_legacy

SCHEMA="map001-draft-normalized-authoritative-receipt-v2"
LEGACY_STATE="HISTORICAL_NOT_CURRENT"
def full_sha(x,label):
    n.require(isinstance(x,str) and re.fullmatch(r"[0-9a-f]{40}",x)!=None,label+" full exact commit/Git blob required")
    return x
def ident(raw):return v.source_identity(raw)
def body(path,git):
    return v.exact_identity(pathlib.Path(path).read_bytes(),full_sha(git,"independent"))
def load_receipt(path,api_blob):
    raw=body(path,api_blob);r=n.strict_json(raw)
    n.require(r["schema"]==SCHEMA and r["registry_authority"]=="normalized-only","unsupported explicit normalized authority receipt")
    n.require(r["current_expanded_projection"]["physical_git_file_current"] is False,"v2 projection must not claim current physical expanded Git file")
    n.require(r["historical_expanded_compatibility"]["path"]==v.EXPANDED and r["historical_expanded_compatibility"]["state"]==LEGACY_STATE,"historical compatibility contract mismatch")
    n.require(r["normalized_manifest"]["path"]==v.NORMALIZED+"/manifest.json","unexpected normalized manifest path")
    return r
def active_fetch_plan(receipt_path,receipt_blob,manifest_path):
    r=load_receipt(receipt_path,receipt_blob);mraw=pathlib.Path(manifest_path).read_bytes();m=n.strict_json(mraw)
    n.require(ident(mraw)=={k:r["normalized_manifest"][k]for k in ("git_blob","sha256","bytes")},"actual manifest receipt identity mismatch")
    n.require(m["format"]==n.FORMAT and all(m["source"][k]==r["current_expanded_projection"][k]for k in ("git_blob","sha256","bytes")),"manifest projected current identity mismatch")
    paths=["manifest.json"]
    for grp,ids in (("paths",m["path_buckets"]),("receipts",m["receipt_buckets"]),("families",m["family_ids"]),("assets",m["asset_order"])):
        n.require(len(ids)==len(set(ids)),"duplicate active shard ID")
        for a in ids:
            n.require(isinstance(a,str)and n.ID_RE.fullmatch(a)!=None,"unsafe active shard ID")
            paths.append(grp+"/"+a+".json")
    n.require(len(paths)==r["normalized_active_file_count"],"active path count mismatch")
    return r,m,paths
def read_authoritative(receipt,receipt_blob,normalized,current_index,current_index_blob,historical_actual_git_blob):
    """Known migrated readers must supply same-commit actual root index and historical file metadata pin.
    There is deliberately NO verify-both-with-current-expanded mode for v2."""
    base=pathlib.Path(normalized);r,m,paths=active_fetch_plan(receipt,receipt_blob,base/"manifest.json")
    raw=n.expand(n.read_shards(base));i=ident(raw)
    n.require(i=={k:r["current_expanded_projection"][k]for k in ("git_blob","sha256","bytes")},"current projected expanded body identity mismatch")
    files=v.full_repack_check(base,raw,m)
    n.require(set(paths)==set(files)and sum(map(len,files.values()))==r["normalized_active_total_bytes"],"active shard corpus mismatch")
    s=v.report_summary(raw);n.require(s==r["actual_draft_report"],"target report counts mismatch")
    index=body(current_index,current_index_blob);d=v.check_index(index,s)
    n.require(d.get("registry_authority")=="normalized-only" and d.get("registry_legacy_pointer_only")is True,"current index has not explicitly authorized normalized-only")
    n.require(d.get("expanded_registry_git_blob")==i["git_blob"]and d.get("normalized_registry_receipt")==v.RECEIPT and d.get("normalized_snapshot_receipt_git_blob")==receipt_blob,"current index projected/receipt authority mismatch")
    n.require(d.get("expanded_compatibility_state")==LEGACY_STATE and d.get("expanded_compatibility_snapshot")==r["historical_expanded_compatibility"],"current index historical compatibility contract mismatch")
    n.require(full_sha(historical_actual_git_blob,"actual retained historical expanded") == r["historical_expanded_compatibility"]["git_blob"],"still-present historical compatibility actual Git blob mismatch")
    return raw,s
def prior_verified(prior_normalized,prior_receipt,prior_receipt_blob,prior_index,prior_index_blob,prior_commit,historical_actual_git_blob):
    full_sha(prior_commit,"root independently verified prior publication")
    r=n.strict_json(body(prior_receipt,prior_receipt_blob))
    if r["schema"]==v.RECEIPT_SCHEMA:
        raw,view=v.read_pinned(prior_receipt,prior_receipt_blob,prior_normalized,"normalized",index=prior_index,expected_index_blob=prior_index_blob)
        n.require(n.git_blob(raw)==full_sha(historical_actual_git_blob,"actual previously current expanded"),"prior dual compatibility body actual Git pin differs")
        historical={"path":v.EXPANDED,"state":LEGACY_STATE,**ident(raw),"last_verified_current_commit":prior_commit,"draft_count":view["new_verified_editable_native_candidates"],"as_of":view["as_of"]}
    elif r["schema"]==SCHEMA:
        raw,view=read_authoritative(prior_receipt,prior_receipt_blob,prior_normalized,prior_index,prior_index_blob,historical_actual_git_blob)
        historical=r["historical_expanded_compatibility"]
    else:raise ValueError("unsupported exact prior receipt")
    return raw,view,historical
def propose(prior_normalized,prior_receipt,prior_receipt_blob,prior_index,prior_index_blob,prior_commit,historical_actual_git_blob,target_normalized,target_projected,target_index_input,source_evidence_commit,explicit_root_election):
    n.require(explicit_root_election is True,"explicit root authority election required; do not assume a connector limit")
    full_sha(source_evidence_commit,"actual root source evidence")
    prior_raw,pview,historical=prior_verified(prior_normalized,prior_receipt,prior_receipt_blob,prior_index,prior_index_blob,prior_commit,historical_actual_git_blob)
    target=pathlib.Path(target_projected).read_bytes();ts=n.read_shards(pathlib.Path(target_normalized))
    n.require(n.expand(ts)==target,"target normalized projection not exact")
    files=v.full_repack_check(target_normalized,target,ts["manifest"])
    patch=n.draft_patch(prior_raw,target)
    prior_shards=n.read_shards(pathlib.Path(prior_normalized))
    n.require(n.shard_files(n.apply_draft_patch_to_shards(prior_shards,patch))==files,"authority transition patch does not reconstruct exact target")
    summary=v.report_summary(target);input_index=pathlib.Path(target_index_input).read_bytes();v.check_index(input_index,summary)
    r={"schema":SCHEMA,"scope":"Explicit future normalized-only root authority. Current expanded is exact projected bytes only; historical compatibility remains a physical retained Git file. Known migrated readers only; other external raw readers are historical, not assumed migrated.",
        "registry_authority":"normalized-only","source_evidence_commit":source_evidence_commit,"source_evidence_commit_scope":"Root supplied actual new source/evidence commit; NOT a claim that current projected expanded is physically stored in Git.",
        "previous_verified_normalized_publication":{"commit":prior_commit,"receipt_git_blob":prior_receipt_blob,"projected_expanded_git_blob":n.git_blob(prior_raw),"draft_count":pview["new_verified_editable_native_candidates"]},
        "target_index_input":{"kind":"local proposed input, not published current index identity",**ident(input_index)},
        "current_expanded_projection":{"physical_git_file_current":False,**ident(target)},
        "historical_expanded_compatibility":historical,
        "normalized_manifest":{"path":v.NORMALIZED+"/manifest.json",**ident(files["manifest.json"])},
        "normalized_active_file_count":len(files),"normalized_active_total_bytes":sum(map(len,files.values())),"actual_draft_report":summary}
    rraw=n.compact(r)+b"\n";pin=n.git_blob(rraw)
    index=n.strict_json(input_index);index=copy.deepcopy(index);d=index["draft_coverage"]
    d.update(registry_authority="normalized-only",registry_legacy_pointer_only=True,expanded_registry_git_blob=n.git_blob(target),normalized_registry_receipt=v.RECEIPT,normalized_snapshot_receipt_git_blob=pin,
        expanded_compatibility_state=LEGACY_STATE,expanded_compatibility_snapshot=historical,normalized_snapshot_state="Current authoritative normalized snapshot; historical expanded compatibility pointer is not current. Known migrated readers only; read exact projected bytes from receipt/index.")
    iraw=n.render_expanded(index,n.identify_style(input_index,n.strict_json(input_index)))
    plan=n.changed_file_plan(prior_shards,ts)
    return rraw,iraw,plan
def prepare_handoff(target_normalized,receipt,receipt_blob,index,index_blob,actual_historical_legacy_blob,prior_normalized,root_verified_prior_commit):
    raw,summary=read_authoritative(receipt,receipt_blob,target_normalized,index,index_blob,actual_historical_legacy_blob)
    r=load_receipt(receipt,receipt_blob);n.require(r["previous_verified_normalized_publication"]["commit"]==root_verified_prior_commit,"actual root prior publication commit differs")
    prior=n.read_shards(pathlib.Path(prior_normalized));current=n.read_shards(pathlib.Path(target_normalized))
    n.require(n.git_blob(n.expand(prior))==r["previous_verified_normalized_publication"]["projected_expanded_git_blob"],"actual prior normalized path no longer exact")
    plan=n.changed_file_plan(prior,current)
    def record(p,d):
        p=pathlib.Path(p);b=p.read_bytes();return{"local_source":str(p),"repository_destination":d,**ident(b)}
    rows=[record(pathlib.Path(target_normalized)/x["path"],v.NORMALIZED+"/"+x["path"])for x in plan["changed_or_new"]]
    rows+=[record(receipt,v.RECEIPT),record(index,v.INDEX)]
    return {"scope":"Explicit normalized-authoritative root-only prospective publication. All changed shards+v2 receipt+current index coherent; retain historical expanded file unchanged. No Git/tool auto write or asset state changes.",
      "root_verified_prior_commit":root_verified_prior_commit,"actual_required_historical_expanded_git_blob":actual_historical_legacy_blob,"current_exact_projected_expanded_git_blob":n.git_blob(raw),"current_receipt_git_blob":receipt_blob,"current_index_git_blob":index_blob,
      "retired_paths_no_deletion":plan["retired_metadata_paths_only"],"actual_report_summary":summary,"file_count":len(rows),"total_bytes":sum(x["bytes"]for x in rows),"files":rows}
def main():
    a=argparse.ArgumentParser(description=__doc__);q=a.add_subparsers(dest="action",required=True)
    b=q.add_parser("read");b.add_argument("receipt",type=pathlib.Path);b.add_argument("receipt_blob");b.add_argument("normalized",type=pathlib.Path);b.add_argument("current_index",type=pathlib.Path);b.add_argument("current_index_blob");b.add_argument("actual_historical_legacy_blob");b.add_argument("--new-legacy-output",type=pathlib.Path);b.add_argument("--summary",action="store_true")
    b=q.add_parser("fetch-plan");b.add_argument("receipt",type=pathlib.Path);b.add_argument("receipt_blob");b.add_argument("manifest",type=pathlib.Path)
    b=q.add_parser("propose");b.add_argument("prior_normalized",type=pathlib.Path);b.add_argument("prior_receipt",type=pathlib.Path);b.add_argument("prior_receipt_blob");b.add_argument("prior_index",type=pathlib.Path);b.add_argument("prior_index_blob");b.add_argument("prior_commit");b.add_argument("historical_actual_git_blob");b.add_argument("target_normalized",type=pathlib.Path);b.add_argument("target_projected",type=pathlib.Path);b.add_argument("target_index_input",type=pathlib.Path);b.add_argument("source_evidence_commit");b.add_argument("new_output",type=pathlib.Path);b.add_argument("--explicit-root-election",action="store_true")
    b=q.add_parser("prepare-handoff");b.add_argument("target_normalized",type=pathlib.Path);b.add_argument("receipt",type=pathlib.Path);b.add_argument("receipt_blob");b.add_argument("current_index",type=pathlib.Path);b.add_argument("current_index_blob");b.add_argument("actual_historical_legacy_blob");b.add_argument("prior_normalized",type=pathlib.Path);b.add_argument("root_verified_prior_commit");b.add_argument("new_handoff",type=pathlib.Path)
    x=a.parse_args()
    if x.action=="fetch-plan":
        r,m,paths=active_fetch_plan(x.receipt,x.receipt_blob,x.manifest);print(json.dumps({"paths":[{"repository_path":v.NORMALIZED+"/"+p,"native_relative_path":p}for p in paths]},indent=2));return
    if x.action=="read":
        raw,summary=read_authoritative(x.receipt,x.receipt_blob,x.normalized,x.current_index,x.current_index_blob,x.actual_historical_legacy_blob)
        if x.new_legacy_output:materialize_legacy(raw,x.new_legacy_output)
        elif x.summary:print(json.dumps(summary,indent=2))
        else:sys.stdout.buffer.write(raw)
        return
    if x.action=="propose":
        r,i,p=propose(x.prior_normalized,x.prior_receipt,x.prior_receipt_blob,x.prior_index,x.prior_index_blob,x.prior_commit,x.historical_actual_git_blob,x.target_normalized,x.target_projected,x.target_index_input,x.source_evidence_commit,x.explicit_root_election)
        x.new_output.mkdir(parents=True,exist_ok=False);(x.new_output/"receipt.json").write_bytes(r);(x.new_output/"index.json").write_bytes(i);v.exclusive_json(x.new_output/"logical-delta-plan.json",p)
        print(json.dumps({"proposed_receipt_git_blob":n.git_blob(r),"proposed_index_git_blob":n.git_blob(i),"scope":"local proposed only; root no automatic switch"}));return
    d=prepare_handoff(x.target_normalized,x.receipt,x.receipt_blob,x.current_index,x.current_index_blob,x.actual_historical_legacy_blob,x.prior_normalized,x.root_verified_prior_commit)
    v.exclusive_json(x.new_handoff,d);print(json.dumps({"file_count":d["file_count"],"total_bytes":d["total_bytes"],"handoff_sha256":n.sha(x.new_handoff.read_bytes())}))
if __name__=="__main__":main()
