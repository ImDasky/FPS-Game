"""Create ordinary root-only coherent normalized full or exact changed-only metadata handoff.
No Git calls, deletion, state edits or source asset bodies. Changed-only assumes root has independently
confirmed the prior coherent receipt/shard readback at the named actual repo commit.
"""
import argparse,json,pathlib,re
import normalize_draft_registry as n
import verified_registry_snapshot as v

def record(path,destination):
    raw=path.read_bytes()
    return {"local_source":str(path),"repository_destination":destination,"sha256":n.sha(raw),"git_blob":n.git_blob(raw),"bytes":len(raw)}
def prepare(target,receipt,receipt_blob,mode,prior=None,prior_receipt=None,prior_receipt_blob=None,prior_verified_commit=None):
    target=pathlib.Path(target);receipt=pathlib.Path(receipt)
    require=n.require
    raw,summary=v.read_pinned(receipt,receipt_blob,target,"normalized")
    r=v.pinned_receipt(receipt,receipt_blob);t=n.read_shards(target);files=n.shard_files(t)
    require(mode in ("full","changed-only"),"explicit publication mode")
    names=sorted(files);retired=[];prior_note=None
    if mode=="changed-only":
        require(all(x is not None for x in (prior,prior_receipt,prior_receipt_blob,prior_verified_commit)),"prior exact verified publication inputs required")
        require(re.fullmatch(r"[0-9a-f]{40}",prior_verified_commit)!=None,"full root verified prior publication commit required")
        p=pathlib.Path(prior)
        p_raw,p_view=v.read_pinned(prior_receipt,prior_receipt_blob,p,"normalized")
        plan=n.changed_file_plan(n.read_shards(p),t);names=[x["path"]for x in plan["changed_or_new"]];retired=plan["retired_metadata_paths_only"]
        # No silent deletion: a target manifest declares active set; non-active prior metadata paths only listed.
        require(v.pinned_receipt(prior_receipt,prior_receipt_blob)["expanded_snapshot"]["git_blob"]==n.git_blob(p_raw),"prior exact expanded identity")
        prior_note={"root_supplied_verified_prior_publication_commit":prior_verified_commit,"prior_receipt_git_blob":prior_receipt_blob,"prior_expanded_git_blob":n.git_blob(p_raw),"prior_report_summary":p_view,"actual_unchanged_count":plan["unchanged_count"],"prior_remote_validation_is_root_responsibility":True}
    else:require(all(x is None for x in (prior,prior_receipt,prior_receipt_blob,prior_verified_commit)),"first full mode must not imply prior publication")
    rows=[record(target/name,v.NORMALIZED+"/"+name)for name in names]
    rows.append(record(receipt,v.RECEIPT))
    return {"scope":"Root-owned coherent normalized metadata publication only; exact current expanded snapshot identity, all active or changed-only shard bodies plus receipt. Publish atomically with corresponding source and compatibility state; no automatic deletion or approval. No direct Git writes.",
            "publication_mode":mode,"source_snapshot_commit":r["source_snapshot_commit"],"required_corresponding_expanded_git_blob":n.git_blob(raw),"target_receipt_git_blob":receipt_blob,"actual_target_report_summary":summary,
            "prior_coherent_verified_publication":prior_note,"retired_metadata_paths_only_no_deletion":retired,"file_count":len(rows),"total_bytes":sum(x["bytes"]for x in rows),"files":rows}
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("target",type=pathlib.Path);a.add_argument("receipt",type=pathlib.Path);a.add_argument("receipt_blob");a.add_argument("new_handoff",type=pathlib.Path);a.add_argument("--mode",required=True,choices=["full","changed-only"])
    a.add_argument("--prior",type=pathlib.Path);a.add_argument("--prior-receipt",type=pathlib.Path);a.add_argument("--prior-receipt-blob");a.add_argument("--prior-verified-commit")
    x=a.parse_args();d=prepare(x.target,x.receipt,x.receipt_blob,x.mode,x.prior,x.prior_receipt,x.prior_receipt_blob,x.prior_verified_commit);v.exclusive_json(x.new_handoff,d);print(json.dumps({"file_count":d["file_count"],"total_bytes":d["total_bytes"],"handoff_sha256":n.sha(x.new_handoff.read_bytes())}))
