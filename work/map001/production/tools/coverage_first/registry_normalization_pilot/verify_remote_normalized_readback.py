"""Reconstruct actual fetched pinned Git metadata in a new isolated directory; verify normalized
root-reader contract and dual compatibility. Caller supplies connector-returned raw bodies,
Git blob identities and exact common repository commit. No network/Git/write to canonical.
"""
import argparse,json,pathlib,re
import normalize_draft_registry as n
import verified_registry_snapshot as v
from verified_registry_projection import materialize_legacy
def verify(batches,dest,repo_commit,expected_receipt_blob,expected_expanded_blob,expected_index_blob,old_exact_expanded):
    require=n.require;require(re.fullmatch(r"[0-9a-f]{40}",repo_commit)!=None,"actual full remote publication commit required")
    rows={}
    for batch in batches:
        doc=n.strict_json(pathlib.Path(batch).read_bytes())
        require(doc["repository_commit"]==repo_commit,"mixed publication commits")
        for x in doc["rows"]:
            path=x["path"];require(path not in rows,"duplicate actual returned path")
            raw=x["content"].encode("utf-8")
            require(n.git_blob(raw)==x["api_git_blob"],"actual connector raw body and Git blob mismatch "+path)
            rows[path]=raw
    require(v.RECEIPT in rows and v.NORMALIZED+"/manifest.json" in rows and v.INDEX in rows,"fetch receipt, normalized manifest and current index")
    require(n.git_blob(rows[v.RECEIPT])==expected_receipt_blob,"root expected exact receipt body not current at publication")
    require(n.git_blob(rows[v.INDEX])==expected_index_blob,"current exact index pin mismatch")
    base=pathlib.Path(dest);base.mkdir(exist_ok=False,parents=True)
    receipt=base/"receipt.json";receipt.write_bytes(rows[v.RECEIPT])
    index=base/"index.json";index.write_bytes(rows[v.INDEX])
    normalized=base/"normalized";normalized.mkdir()
    manifest=normalized/"manifest.json";manifest.write_bytes(rows[v.NORMALIZED+"/manifest.json"])
    plan=v.fetch_plan(receipt,expected_receipt_blob,manifest)
    active={x["repository_path"]:x["native_relative_path"]for x in plan["paths"]}
    require(set(rows)==set(active)|{v.RECEIPT,v.INDEX},"actual remote active path set incomplete or additional")
    for p,rel in active.items():
        target=normalized/rel
        if target==manifest:continue
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(rows[p])
    raw,summary=v.read_pinned(receipt,expected_receipt_blob,normalized,"normalized",index=index,expected_index_blob=expected_index_blob)
    prior_exact=pathlib.Path(old_exact_expanded).read_bytes()
    require(n.git_blob(prior_exact)==expected_expanded_blob and raw==prior_exact,"remote projection differs from independently verified current expanded")
    projected=base/"projected-legacy-expanded.json";materialize_legacy(raw,projected)
    raw2,s2=v.read_pinned(receipt,expected_receipt_blob,normalized,"verify-both",expanded=old_exact_expanded,index=index,expected_index_blob=expected_index_blob)
    require(raw2==raw and s2==summary,"remote normalized and verified corresponding canonical raw differ")
    return {"scope":"Actual from-connector returned raw bodies at one root-pinned coherent remote commit; exact source projection and current index compatibility. No canonical edit, approval change or asset source duplication.",
        "remote_publication_commit":repo_commit,"actual_remote_active_normalized_shard_count":len(active),"actual_remote_normalized_total_bytes":sum(len(rows[p])for p in active),"actual_remote_receipt_blob":expected_receipt_blob,"actual_current_index_blob":expected_index_blob,"actual_projected_expanded_blob":expected_expanded_blob,"actual_projected_expanded_bytes":len(raw),"source_projection_equals_independently_pinned_current_expanded":True,"verify_both_and_normalized_only_identical":True,"current_index_fields_match":True,"actual_current_report_summary":summary,"actual_remote_raw_Git_identity_checked_for_all_returned_files":len(rows),
        "actual_remote_path_witnesses":[{"path":p,"api_git_blob":n.git_blob(raw),"sha256":n.sha(raw),"bytes":len(raw)}for p,raw in sorted(rows.items())],"no_approval_or_source_changes":True}
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("new_destination",type=pathlib.Path);a.add_argument("repository_commit");a.add_argument("expected_receipt_blob");a.add_argument("expected_expanded_blob");a.add_argument("expected_index_blob");a.add_argument("old_exact_expanded",type=pathlib.Path);a.add_argument("batches",nargs="+",type=pathlib.Path)
    x=a.parse_args();d=verify(x.batches,x.new_destination,x.repository_commit,x.expected_receipt_blob,x.expected_expanded_blob,x.expected_index_blob,x.old_exact_expanded);print(json.dumps(d,ensure_ascii=False,separators=(",",":")))
