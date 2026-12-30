"""Known root actual same-commit connector readback for either coherent dual or normalized-authority.
No source/canonical edits; raw target current projection compared against independently exact local root target.
Physical expanded API metadata must be fetched from SAME publication commit; historical bytes not treated current.
"""
import argparse,json,pathlib,re
import normalize_draft_registry as n
import verified_registry_snapshot as v
import read_current_draft_registry as c
from verified_registry_projection import materialize_legacy
def verify(batches,dest,repo_commit,expected_receipt_blob,expected_index_blob,actual_physical_expanded_api_blob,expected_target_blob,exact_target):
    n.require(re.fullmatch(r"[0-9a-f]{40}",repo_commit)!=None,"actual full remote publication commit required")
    rows={}
    for batch in batches:
        d=n.strict_json(pathlib.Path(batch).read_bytes());n.require(d["repository_commit"]==repo_commit,"mixed publication commits")
        for x in d["rows"]:
            path=x["path"];n.require(path not in rows,"duplicate actual returned path")
            raw=x["content"].encode("utf-8");n.require(n.git_blob(raw)==x["api_git_blob"],"actual returned raw Git body mismatch "+path)
            rows[path]=raw
    n.require(v.RECEIPT in rows and v.INDEX in rows and v.NORMALIZED+"/manifest.json" in rows,"receipt/index/manifest required")
    n.require(n.git_blob(rows[v.RECEIPT])==expected_receipt_blob and n.git_blob(rows[v.INDEX])==expected_index_blob,"actual current receipt/index Git identity mismatch")
    base=pathlib.Path(dest);base.mkdir(parents=True,exist_ok=False)
    receipt=base/"receipt.json";receipt.write_bytes(rows[v.RECEIPT]);index=base/"index.json";index.write_bytes(rows[v.INDEX])
    norm=base/"normalized";norm.mkdir();manifest=norm/"manifest.json";manifest.write_bytes(rows[v.NORMALIZED+"/manifest.json"])
    plan=c.plan_current(receipt,expected_receipt_blob,manifest,index,expected_index_blob,actual_physical_expanded_api_blob)
    active={x["repository_path"]:x["native_relative_path"]for x in plan["paths"]}
    n.require(set(rows)==set(active)|{v.RECEIPT,v.INDEX},"current remote active paths incomplete or additional")
    for p,rel in active.items():
        target=norm/rel
        if target==manifest:continue
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(rows[p])
    raw,report=c.read_current(receipt,expected_receipt_blob,norm,index,expected_index_blob,actual_physical_expanded_api_blob)
    exact=pathlib.Path(exact_target).read_bytes();n.require(n.git_blob(exact)==expected_target_blob and raw==exact,"actual remote current projection differs from exact independently authorized target")
    out=base/"projected-legacy-expanded.json";materialize_legacy(raw,out);n.require(out.read_bytes()==raw,"actual current local projection readback")
    return {"scope":"Actual independently fetched same-commit receipt/index/all active normalized metadata readback via migrated strict root current reader. Exact raw current projection; physical expanded availability/state separately reported. No source/approval edits or asset body duplication.",
        "actual_remote_publication_commit":repo_commit,"actual_remote_receipt_Git_blob":expected_receipt_blob,"actual_current_index_Git_blob":expected_index_blob,"actual_physical_expanded_API_Git_blob_at_publication_commit":actual_physical_expanded_api_blob,
        "actual_current_projection_Git_blob":expected_target_blob,"actual_current_projection_bytes":len(raw),"actual_exact_projection_equals_independently_authorized_target":True,"actual_known_root_current_reader_report":report,"actual_remote_active_shard_count":len(active),"actual_remote_active_normalized_total_bytes":sum(len(rows[k])for k in active),"actual_remote_raw_Git_identity_checked_for_all_returned_files":len(rows),
        "actual_remote_path_witnesses":[{"path":p,"api_git_blob":n.git_blob(raw),"sha256":n.sha(raw),"bytes":len(raw)}for p,raw in sorted(rows.items())],"unknown_external_readers_not_automatically_migrated":True}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("new_destination",type=pathlib.Path)
    for k in ("repository_commit","expected_receipt_blob","expected_index_blob","actual_physical_expanded_api_blob","expected_target_blob"):p.add_argument(k)
    p.add_argument("exact_target",type=pathlib.Path);p.add_argument("batches",nargs="+",type=pathlib.Path)
    x=p.parse_args();d=verify(x.batches,x.new_destination,x.repository_commit,x.expected_receipt_blob,x.expected_index_blob,x.actual_physical_expanded_api_blob,x.expected_target_blob,x.exact_target);print(json.dumps(d,ensure_ascii=False,separators=(",",":")))
