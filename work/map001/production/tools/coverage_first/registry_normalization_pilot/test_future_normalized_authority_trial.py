"""Future authority semantics trial with actual 106 prior and actual 115 target.
All v2 index/receipt outputs are explicitly synthetic proposal, never current remote state.
"""
import argparse,json,pathlib
import normalize_draft_registry as n
import verified_registry_snapshot as v
import verified_normalized_authority as a
def run(s):
    prior=s/"remote106-verified-reconstruction";target=s/"latest115-shards64"
    prior_receipt=prior/"receipt.json";prior_index=prior/"index.json"
    prior_commit="f92ddbeab1a2fb1545008a9ff7285a2973e5467c";prior_blob="4e7d21d4efbace73b2f9f5b3cf8caa8cdf893d24";prior_index_blob="69da5deaa162e9fbade4d38190b7e7424b2a5839";legacy_blob="4f1d793be92a2f476bed072bf78a2375fdc1d7d2";target_blob="982f66a257e9762dc5b88dc484a2a5dec65eec9b";source="6f11d3e2b6bcde3a19edd5f709aa4c0f71c8abae"
    target_raw=(s/"latest115.json").read_bytes();actual_source_index=(s/"latest115-index.json").read_bytes()
    assert n.git_blob(target_raw)==target_blob
    args=(prior/"normalized",prior_receipt,prior_blob,prior_index,prior_index_blob,prior_commit,legacy_blob,target,s/"latest115.json",s/"latest115-index.json",source)
    # Explicitly simulated root mode choice for testing only, NOT actual root authority election or publication.
    r,i,delta=a.propose(*args,True)
    p=s/"future-v2-synthetic-106-to115-proposal";p.mkdir()
    receipt=p/"receipt.json";receipt.write_bytes(r);index=p/"index.json";index.write_bytes(i)
    rpin=n.git_blob(r);ipin=n.git_blob(i)
    raw,view=a.read_authoritative(receipt,rpin,target,index,ipin,legacy_blob);assert raw==target_raw
    d=n.strict_json(r);assert d["current_expanded_projection"]["physical_git_file_current"]is False and d["historical_expanded_compatibility"]["git_blob"]==legacy_blob
    assert d["historical_expanded_compatibility"]["last_verified_current_commit"]==prior_commit and d["historical_expanded_compatibility"]["draft_count"]==106
    assert d["actual_draft_report"]["new_verified_editable_native_candidates"]==115
    assert n.strict_json(i)["draft_coverage"]["registry_legacy_pointer_only"]is True
    assert n.strict_json(i)["draft_coverage"]["expanded_compatibility_state"]==a.LEGACY_STATE
    proposal=a.prepare_handoff(target,receipt,rpin,index,ipin,legacy_blob,prior/"normalized",prior_commit)
    assert all(x["repository_destination"]!=v.EXPANDED for x in proposal["files"])
    assert proposal["file_count"]==131 and not proposal["retired_paths_no_deletion"]
    # No actual publication manifest persisted for this synthetic mode; keep only proof.
    neg=[]
    def bad(label,fn):
        try:fn()
        except (ValueError,KeyError)as e:neg.append({"control":label,"rejected":True,"observed":str(e)})
        else:raise AssertionError("accepted unsafe authority "+label)
    bad("no explicit authority election",lambda:a.propose(*args,False))
    bad("historical actual Git blob not retained",lambda:a.read_authoritative(receipt,rpin,target,index,ipin,target_blob))
    bad("v1 dual reader cannot silently accept v2",lambda:v.read_pinned(receipt,rpin,target,"normalized",index=index,expected_index_blob=ipin))
    wrong=p/"wrong-legacy-state.json";d2=n.strict_json(i);d2["draft_coverage"]["expanded_compatibility_state"]="CURRENT";v.exclusive_json(wrong,d2)
    bad("legacy expanded incorrectly marked current",lambda:a.read_authoritative(receipt,rpin,target,wrong,n.git_blob(wrong.read_bytes()),legacy_blob))
    wrong2=p/"wrong-current-projection.json";d3=n.strict_json(i);d3["draft_coverage"]["expanded_registry_git_blob"]=legacy_blob;v.exclusive_json(wrong2,d3)
    bad("current projected pin incorrectly equals retained historical body",lambda:a.read_authoritative(receipt,rpin,target,wrong2,n.git_blob(wrong2.read_bytes()),legacy_blob))
    bad("old actual index lacks new explicit authority",lambda:a.read_authoritative(receipt,rpin,target,prior_index,prior_index_blob,legacy_blob))
    assert (s/"latest115.json").read_bytes()==target_raw and (s/"latest115-index.json").read_bytes()==actual_source_index
    return {"scope":"Synthetic future authority election trial on actual remote verified 106 and actual pinned 115 exact source metadata ONLY. Current actual115 stays dual, no canonical edit or published v2 receipt. No actual connector limit assumed.",
        "actual_previous_remote_commit":prior_commit,"actual_source_target_commit":source,"actual_historical_retained_legacy_git_blob":legacy_blob,"actual_target_projected_git_blob":target_blob,"actual_target_exact_raw_bytes":len(raw),
        "synthetic_v2_proposed_receipt_git_blob":rpin,"synthetic_v2_proposed_index_git_blob":ipin,"actual_v2_reader_exact_target_projection":True,"historical_legacy_count":106,"current_projection_count":115,"actual_target_report_summary":view,
        "synthetic_authority_plan":{"changed_shards":len(delta["changed_or_new"]),"unchanged_shards":delta["unchanged_count"],"no_retired_path_deletion":not delta["retired_metadata_paths_only"],"proposed_changed_shards_plus_receipt_index_files":proposal["file_count"],"proposed_total_logical_bytes":proposal["total_bytes"],"no_physical_expanded_current_write":True,"no_root_handoff_or_canonical_changes":True},
        "all_original_actual_metadata_untouched":True,"negative_controls":neg,"future_limit":"Real v2 authority requires explicit root election, actual authorized source evidence, prior coherent remote readback, actual historical compatibility Git pin, actual current index+receipt and all active shards fetched from same new commit."}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("scratch",type=pathlib.Path);x=p.parse_args();print(json.dumps(run(x.scratch),indent=2))
