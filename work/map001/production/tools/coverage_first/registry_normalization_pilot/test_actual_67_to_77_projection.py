"""Reproduce actual pinned 67-to-77 compatible-reader migration trial, isolated paths only."""
import argparse,json,pathlib,time,collections
import normalize_draft_registry as n
import verified_registry_projection as p
def trial(base77,shards77,base67,shards67,index77,legacy_out,patch_path):
    b77=base77.read_bytes(); b67=base67.read_bytes(); i77=index77.read_bytes()
    pin77="72f78b82b418e93507463d95da3d13eadc19cf8e";pin67="3819757908fc73276d4f47ae55c391454cba0316"
    index_pin="d1075c37a7f5a7238190eb2fa86d6ffc94f3d888"
    assert n.git_blob(b77)==pin77 and n.git_blob(b67)==pin67 and n.git_blob(i77)==index_pin
    projected={}
    for mode,extra in [("expanded",dict(expanded=base77)),("verify-both",dict(expanded=base77,normalized=shards77)),("normalized",dict(normalized=shards77))]:
        raw=p.read_registry_bytes(expected_git_blob=pin77,mode=mode,**extra)
        assert raw==b77
        obj=p.read_registry(expected_git_blob=pin77,mode=mode,**extra)
        assert obj==n.strict_json(b77)
        view=p.report_consumer_view(obj)
        projected[mode]={"exact_bytes":len(raw),"sha256":n.sha(raw),"git_blob":n.git_blob(raw),"report_consumer_view":view}
    assert len(set(n.compact(v) for v in projected.values()))==1
    p.materialize_legacy(p.read_registry_bytes(expected_git_blob=pin77,mode="normalized",normalized=shards77),legacy_out)
    assert legacy_out.read_bytes()==b77
    view=dict(projected["verify-both"]["report_consumer_view"])
    index=n.strict_json(i77)["draft_coverage"]
    for k in ("new_verified_editable_native_candidates","actual_revision_required","new_integrated","new_fully_accepted","as_of"):
        assert view[k]==index[k],k
    old=n.read_shards(shards67); got=n.read_shards(shards77)
    patch=n.strict_json(patch_path.read_bytes())
    assert n.shard_files(n.apply_draft_patch_to_shards(old,patch))==n.shard_files(n.make_shards(b77,6))==n.shard_files(got)
    plan=n.changed_file_plan(old,got)
    negatives=[]
    def bad(label,fn):
        try:fn()
        except (ValueError,FileNotFoundError,FileExistsError) as error:
            negatives.append({"control":label,"rejected":True,"observed":str(error)})
        else:raise AssertionError("accepted bad control "+label)
    bad("stale 67 normalized with exact 77 current pin",lambda:p.read_registry_bytes(expected_git_blob=pin77,mode="normalized",normalized=shards67))
    bad("stale 67 expanded with exact 77 current pin",lambda:p.read_registry_bytes(expected_git_blob=pin77,mode="expanded",expanded=base67))
    bad("fresh expanded plus stale normalized; no fallback",lambda:p.read_registry_bytes(expected_git_blob=pin77,mode="verify-both",expanded=base77,normalized=shards67))
    bad("stale expanded plus fresh normalized; no fallback",lambda:p.read_registry_bytes(expected_git_blob=pin77,mode="verify-both",expanded=base67,normalized=shards77))
    bad("no normalized source in verify-both",lambda:p.read_registry_bytes(expected_git_blob=pin77,mode="verify-both",expanded=base77))
    bad("unexpected self-selected source mode",lambda:p.read_registry_bytes(expected_git_blob=pin77,mode="expanded",expanded=base77,normalized=shards77))
    bad("invalid expected Git blob",lambda:p.read_registry_bytes(expected_git_blob="",mode="normalized",normalized=shards77))
    bad("legacy projection refuses overwrite",lambda:p.materialize_legacy(b77,legacy_out))
    assert base77.read_bytes()==b77 and base67.read_bytes()==b67 and legacy_out.read_bytes()==b77
    changed=plan["changed_or_new"]
    newfiles=n.shard_files(got)
    summary={k:v for k,v in view.items() if k!="asset_order"}
    return {"scope":"Actual metadata-only independent source identity, opt-in legacy compatibility and exact patch test. No final approvals, state edits, asset bodies, production writes or exhaustive consumer migration.",
      "pinned":{"prior67_commit":"913c071bc844ad63f3fe7d2e2c51d882f379bfe3","target77_commit":"09e2a1cff6663ee5f1e6813c7f480127b36d6056","prior67_blob":pin67,"target77_blob":pin77,"actual_index_blob":index_pin},
      "modes":[{"mode":k,"exact_bytes":v["exact_bytes"],"sha256":v["sha256"],"git_blob":v["git_blob"],"full_parsed_payload_equal":True}for k,v in projected.items()],
      "legacy_projection":{"exclusive_new_materialization":True,"byte_exact_readback":True,"canonical_untouched":True},
      "actual_report_consumer":summary,"actual_current_index_fields_match":True,"current_index_expanded_pointer":index["registry"],"source_only_index_field_outside_scope":index["source_only_registry"],
      "patch":{"exact_actual_patch_bytes":len(patch_path.read_bytes()),"fresh_direct_pack_equals_applied_disk_shards":True,"prior_expanded_bytes":len(b67),"target_expanded_bytes":len(b77),"normalized_full_files":len(newfiles),"normalized_full_bytes":sum(map(len,newfiles.values())),"changed_new_shards":len(changed),"changed_new_logical_bytes":sum(r["bytes"]for r in changed),"unchanged_shards":len(newfiles)-len(changed),"retired_shards":plan["retired_metadata_paths_only"],"logical_reduction_fraction":1-sum(r["bytes"]for r in changed)/len(b77),"first_publication_requires_full_snapshot":True,"simultaneous_expanded_full_writes_no_net_saving":True},
      "negative_controls":negatives,"known_limit":"Pinned index still points at expanded; reader is opt-in only. No claim all actual external or production consumers migrated."}
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    for k in ("base77","shards77","base67","shards67","index77","legacy_out","patch_path"):a.add_argument(k,type=pathlib.Path)
    x=a.parse_args();print(json.dumps(trial(**vars(x)),ensure_ascii=False,indent=2))
