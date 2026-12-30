"""General exact historical-to-current root reader proof. All inputs are actual pinned local metadata
snapshots in scratch. Requires normalized old/target shards and exact actual patch; creates no repo writes.
"""
import argparse,json,os,pathlib
import normalize_draft_registry as n
import verified_registry_snapshot as v
from verified_registry_projection import materialize_legacy

def test(s,old_count,target_count,source_ref,old_git_blob,target_git_blob,target_index_blob,receipt_blob):
    oldbase=s/f"latest{old_count}.json";current=s/f"latest{target_count}.json"
    old_index=s/f"latest{old_count}-index.json";current_index=s/f"latest{target_count}-index.json"
    old=s/f"latest{old_count}-shards64";cur=s/f"latest{target_count}-shards64"
    receipt=s/f"latest{target_count}-snapshot-receipt.json"
    patch_path=s/f"actual-{old_count}-to-{target_count}-patch.json"
    plan_path=s/f"actual-{old_count}-to-{target_count}-plan.json"
    b0,b1,idx0,idx1=map(pathlib.Path.read_bytes,(oldbase,current,old_index,current_index))
    assert n.git_blob(b0)==old_git_blob and n.git_blob(b1)==target_git_blob and n.git_blob(idx1)==target_index_blob and n.git_blob(receipt.read_bytes())==receipt_blob
    assert len(n.strict_json(b0)["records"])==old_count and len(n.strict_json(b1)["records"])==target_count
    assert n.strict_json(receipt.read_bytes())==v.new_receipt(current,cur,current_index,source_ref,target_git_blob,target_index_blob)
    fetched_plan=v.fetch_plan(receipt,receipt_blob,cur/"manifest.json")
    both,view0=v.read_pinned(receipt,receipt_blob,cur,"verify-both",expanded=current,index=current_index,expected_index_blob=target_index_blob)
    norm,view1=v.read_pinned(receipt,receipt_blob,cur,"normalized",index=current_index,expected_index_blob=target_index_blob)
    assert b1==both==norm and view0==view1
    output=s/f"latest{target_count}-root-legacy-projection.json"
    materialize_legacy(norm,output);assert output.read_bytes()==b1
    prev=n.read_shards(old);now=n.read_shards(cur);patch=patch_path.read_bytes()
    assert n.shard_files(n.apply_draft_patch_to_shards(prev,n.strict_json(patch)))==n.shard_files(now)==n.shard_files(n.make_shards(b1,6))
    plan=n.changed_file_plan(prev,now);assert plan==n.strict_json(plan_path.read_bytes())
    files=n.shard_files(now);assert set(files)=={x["native_relative_path"]for x in fetched_plan["paths"]} and all((cur/k).read_bytes()==b for k,b in files.items())
    # Disk negatives use read-only links for all unchanged metadata and separate replacement body for planted extra field.
    missing=s/f"latest{target_count}-negative-missing-active";tamper=s/f"latest{target_count}-negative-noncanonical-active"
    for dest in (missing,tamper):dest.mkdir()
    one=next(x for x in files if x.startswith("assets/"))
    for path,raw in files.items():
        for base in (missing,tamper):
            if base==missing and path==one:continue
            dest=base/path;dest.parent.mkdir(parents=True,exist_ok=True)
            if base==tamper and path==one:
                d=n.strict_json(raw);d["planted_ignored_field"]="must not pass exact canonical repack"
                dest.write_bytes(n.compact(d)+b"\n")
            else:os.link(cur/path,dest)
    neg=[]
    def bad(label,fn):
        try:fn()
        except (ValueError,FileNotFoundError,FileExistsError,KeyError) as e:neg.append({"control":label,"rejected":True,"observed":str(e)})
        else:raise AssertionError("accepted negative "+label)
    bad("wrong receipt Git identity",lambda:v.read_pinned(receipt,"0"*40,cur,"normalized"))
    bad("old normalized manifest under new receipt",lambda:v.fetch_plan(receipt,receipt_blob,old/"manifest.json"))
    bad("old normalized shard set under new receipt",lambda:v.read_pinned(receipt,receipt_blob,old,"normalized"))
    bad("old legacy compatibility body no fallback",lambda:v.read_pinned(receipt,receipt_blob,cur,"verify-both",expanded=oldbase))
    bad("old index with own valid prior Git pin",lambda:v.read_pinned(receipt,receipt_blob,cur,"normalized",index=old_index,expected_index_blob=n.git_blob(idx0)))
    bad("missing active shard",lambda:v.read_pinned(receipt,receipt_blob,missing,"normalized"))
    bad("noncanonical extra ignored field in actual active shard",lambda:v.read_pinned(receipt,receipt_blob,tamper,"normalized"))
    bad("legacy output refuses overwrite",lambda:materialize_legacy(norm,output))
    bad("normalized mode cannot mix expanded",lambda:v.read_pinned(receipt,receipt_blob,cur,"normalized",expanded=current))
    assert oldbase.read_bytes()==b0 and current.read_bytes()==b1 and all((cur/k).read_bytes()==b for k,b in files.items())
    largest=max((len(b),p)for p,b in files.items())
    return {"scope":"Metadata-only pinned snapshot transition and explicit root reader local trial. No canonical or asset state change.",
        "source_commit":source_ref,"target_expanded_git_blob":target_git_blob,"target_source_index_git_blob":target_index_blob,"target_snapshot_receipt_git_blob":receipt_blob,"target_normalized_manifest_git_blob":n.git_blob((cur/"manifest.json").read_bytes()),
        "actual_verify_both_and_normalized_only_identical_raw_bytes":len(b1),"actual_current_legacy_materialization_exact":True,"actual_report_summary":view0,"actual_index_fields_match":True,"all_original_inputs_untouched":True,
        "actual_target_full_snapshot":{"active_files":len(files),"total_bytes":sum(map(len,files.values())),"largest_shard":largest,"receipt_bytes":receipt.stat().st_size,"expanded_bytes":len(b1),"counts":now["manifest"]["counts"]},
        "actual_historical_changed_only_trial":{"old_snapshot_count":old_count,"old_expanded_git_blob":old_git_blob,"target_snapshot_count":target_count,"patch_bytes":len(patch),"exact_new_or_updated_record_count":len(n.strict_json(patch)["exact_record_updates"]),"logical_changed_or_new_shards":len(plan["changed_or_new"]),"logical_unchanged_shards":plan["unchanged_count"],"logical_retired_metadata_paths":plan["retired_metadata_paths_only"],"logical_changed_or_new_bytes":plan["logical_update_bytes"],"logical_incremental_reduction_fraction_if_prior_actually_published_and_only_shards_written":1-plan["logical_update_bytes"]/len(b1),"actual_patch_equals_exact_fresh_direct_pack":True,"first_publication_must_publish_every_active_target_shard_if_old_not_published":True,"no_net_saving_claim_if_expanded_also_written":True},
        "negative_controls":neg,"known_root_reader_contract_only":"Inherited canonical expanded pointer retained. Existing category manifests and validators unchanged; actual coherent remote publication and readback root-managed."}
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("scratch",type=pathlib.Path);a.add_argument("old_count",type=int);a.add_argument("target_count",type=int)
    for k in ("source_ref","old_git_blob","target_git_blob","target_index_blob","receipt_blob"):a.add_argument(k)
    x=a.parse_args();print(json.dumps(test(x.scratch,x.old_count,x.target_count,x.source_ref,x.old_git_blob,x.target_git_blob,x.target_index_blob,x.receipt_blob),indent=2))
