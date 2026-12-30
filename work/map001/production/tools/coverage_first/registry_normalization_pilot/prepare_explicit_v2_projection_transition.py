"""Root-elected exact normalized-only transition from independently verified remote prior.
Creates NEW local normalized target, v2 receipt/index and changed-only ordinary root handoff.
No Git, no canonical edit, no source/asset acceptance changes. Requires actual projected target JSON.
"""
import argparse,json,pathlib
import normalize_draft_registry as n
import verified_registry_snapshot as v
import verified_normalized_authority as a
import read_current_draft_registry as current

def prepare(prior_normalized,prior_receipt,prior_receipt_blob,prior_index,prior_index_blob,prior_verified_commit,
            physical_expanded_actual_git_blob,target_projected,target_projected_blob,target_index_input,source_evidence_commit,new_dir,explicit_root_election):
    require=n.require
    require(explicit_root_election is True,"explicit root election required")
    prior_raw,prior_report=current.read_current(prior_receipt,prior_receipt_blob,prior_normalized,prior_index,prior_index_blob,physical_expanded_actual_git_blob)
    raw=v.exact_identity(pathlib.Path(target_projected).read_bytes(),target_projected_blob)
    target_summary=v.report_summary(raw);v.check_index(pathlib.Path(target_index_input).read_bytes(),target_summary)
    old=n.read_shards(pathlib.Path(prior_normalized));patch=n.draft_patch(prior_raw,raw);new=n.apply_draft_patch_to_shards(old,patch)
    require(n.expand(new)==raw and n.shard_files(new)==n.shard_files(n.make_shards(raw,old["manifest"]["bucket_bits"])),"verified prior→target exact patch/direct-pack mismatch")
    dest=pathlib.Path(new_dir);dest.mkdir(exist_ok=False,parents=True);norm=dest/"normalized";n.write_shards(new,norm)
    v.exclusive_json(dest/"actual-metadata-transition-patch.json",patch)
    v.exclusive_json(dest/"actual-logical-change-plan.json",n.changed_file_plan(old,new))
    r,i,plan=a.propose(prior_normalized,prior_receipt,prior_receipt_blob,prior_index,prior_index_blob,prior_verified_commit,physical_expanded_actual_git_blob,
        norm,target_projected,target_index_input,source_evidence_commit,explicit_root_election)
    receipt=dest/"receipt.json";receipt.write_bytes(r)
    index=dest/"index.json";index.write_bytes(i)
    rpin=n.git_blob(r);ipin=n.git_blob(i)
    target_read,report=current.read_current(receipt,rpin,norm,index,ipin,physical_expanded_actual_git_blob)
    require(target_read==raw and report["current_registry_authority"]=="normalized-only" and report["physical_expanded_compatibility"]["state"]==a.LEGACY_STATE,"proposed authoritative projection readback mismatch")
    out=dest/"target-projected-expanded-readback.json";v.materialize_legacy(target_read,out);require(out.read_bytes()==raw,"target virtual compatibility projection readback")
    handoff=a.prepare_handoff(norm,receipt,rpin,index,ipin,physical_expanded_actual_git_blob,prior_normalized,prior_verified_commit)
    require(all(q["repository_destination"]!=v.EXPANDED for q in handoff["files"]),"normalized-authority handoff must not write historical physical expanded body")
    v.exclusive_json(dest/"root-changed-only-v2-publication-handoff.json",handoff)
    full=n.shard_files(new)
    summary={"scope":"Root explicitly elected actual next source projected normalized-only candidate. Source/evidence commit supplied by root; target projection and new index/receipt are local proposed only until root coherent publication and actual same-commit remote reader proof. No canonical or approval edits.",
        "actual_verified_prior_publication_commit":prior_verified_commit,"actual_prior_receipt_git_blob":prior_receipt_blob,"actual_prior_current_index_git_blob":prior_index_blob,"actual_prior_projection_git_blob":n.git_blob(prior_raw),"actual_prior_report":prior_report,
        "actual_root_source_evidence_commit":source_evidence_commit,"actual_target_local_projected_expanded_identity":v.source_identity(raw),"actual_target_proposed_v2_receipt_git_blob":rpin,"actual_target_proposed_current_index_git_blob":ipin,"actual_target_normalized_manifest_git_blob":n.git_blob((norm/"manifest.json").read_bytes()),"actual_proposed_current_report":report,
        "actual_unchanged_historical_physical_expanded_API_blob":physical_expanded_actual_git_blob,"actual_patch_new_or_updated_records":len(patch["exact_record_updates"]),"exact_patch_readback_and_fresh_pack_match":True,"actual_active_normalized_shards":len(full),"actual_active_normalized_total_bytes":sum(map(len,full.values())),"largest_actual_shard_bytes":max(map(len,full.values())),
        "actual_changed_only_shards":len(plan["changed_or_new"]),"actual_unchanged_shards":plan["unchanged_count"],"actual_retired_paths_no_deletion":plan["retired_metadata_paths_only"],"actual_changed_shards_logical_bytes":plan["logical_update_bytes"],"actual_changed_shards_plus_receipt_index_root_handoff_file_count":handoff["file_count"],"actual_changed_shards_plus_receipt_index_root_handoff_bytes":handoff["total_bytes"],"actual_new_root_handoff_sha256":n.sha((dest/"root-changed-only-v2-publication-handoff.json").read_bytes()),"physical_expanded_path_not_in_handoff":True,"no_current_remote_v2_report_until_root_publication_verified":True}
    v.exclusive_json(dest/"actual-v2-root-elected-transition-proof.json",summary)
    return summary
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("prior_normalized","prior_receipt"):p.add_argument(key,type=pathlib.Path)
    p.add_argument("prior_receipt_blob");p.add_argument("prior_index",type=pathlib.Path);p.add_argument("prior_index_blob");p.add_argument("prior_verified_commit");p.add_argument("physical_expanded_actual_git_blob")
    p.add_argument("target_projected",type=pathlib.Path);p.add_argument("target_projected_blob");p.add_argument("target_index_input",type=pathlib.Path);p.add_argument("source_evidence_commit");p.add_argument("new_dir",type=pathlib.Path);p.add_argument("--explicit-root-election",action="store_true")
    x=p.parse_args();print(json.dumps(prepare(**vars(x)),indent=2))
