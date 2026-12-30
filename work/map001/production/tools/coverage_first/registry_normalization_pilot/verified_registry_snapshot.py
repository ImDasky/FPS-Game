"""Coherent dual-snapshot receipt, pinned normalized reader/fetch plan for known root reporters.
No Git/network writes, asset bodies, approval changes, implicit fallback, or scheduler state edits.
"""
import argparse,json,pathlib,re,sys
from normalize_draft_registry import (FORMAT, ID_RE, compact, expand, git_blob, make_shards, read_shards,
    require, sha, shard_files, strict_json)
from verified_registry_projection import exact_identity, materialize_legacy, report_consumer_view

RECEIPT_SCHEMA="map001-draft-normalized-snapshot-receipt-v1"
EXPANDED="work/map001/production/manifest/draft-coverage-registry.json"
NORMALIZED="work/map001/production/manifest/draft-coverage-normalized"
RECEIPT="work/map001/production/manifest/draft-coverage-normalized-receipt.json"
INDEX="work/map001/production/manifest/index.json"
KEYS=("new_verified_editable_native_candidates","actual_revision_required","new_integrated","new_fully_accepted","as_of")
def source_identity(raw):
    return {"git_blob":git_blob(raw),"sha256":sha(raw),"bytes":len(raw)}
def matches_source(raw,identity):
    require(source_identity(raw)==identity,"snapshot body identity mismatch")
def full_repack_check(base,raw,manifest):
    expected=shard_files(make_shards(raw,manifest["bucket_bits"]))
    # Manifest is authoritative list; no stale disk file accepted as active. Unlisted retired files have no effect.
    for p,b in expected.items():
        require((pathlib.Path(base)/p).read_bytes()==b,"noncanonical active normalized shard "+p)
    return expected
def report_summary(raw):
    v=report_consumer_view(strict_json(raw));v.pop("asset_order");return v
def check_index(idx,summary):
    d=strict_json(idx)["draft_coverage"]
    require(d["registry"]==EXPANDED,"current expanded registry pointer changed; deliberate migration required")
    for k in KEYS:require(d[k]==summary[k],"index/actual draft report mismatch "+k)
    return d
def new_receipt(expanded,normalized,index,source_ref,expected_expanded_blob,expected_index_blob):
    require(isinstance(source_ref,str) and re.fullmatch(r"[0-9a-f]{40}",source_ref),"full independently pinned source commit required")
    raw=exact_identity(pathlib.Path(expanded).read_bytes(),expected_expanded_blob)
    idx=exact_identity(pathlib.Path(index).read_bytes(),expected_index_blob)
    shards=read_shards(pathlib.Path(normalized));projected=expand(shards)
    require(projected==raw,"expanded and normalized candidate snapshot differ")
    m=shards["manifest"];files=full_repack_check(normalized,raw,m)
    summary=report_summary(raw);check_index(idx,summary)
    return {"schema":RECEIPT_SCHEMA,"scope":"Verified coherent dual snapshot at pinned source. Root publication must save all active shards/receipt atomically with corresponding compatibility state. No approval or source asset changes.",
        "source_snapshot_commit":source_ref,"source_index":{"path":INDEX,**source_identity(idx)},
        "expanded_snapshot":{"path":EXPANDED,**source_identity(raw)},
        "normalized_manifest":{"path":NORMALIZED+"/manifest.json",**source_identity(files["manifest.json"])},
        "normalized_active_file_count":len(files),"normalized_active_total_bytes":sum(map(len,files.values())),
        "actual_draft_report":summary,
        "compatibility_policy":"dual-snapshot: existing expanded pointer retained. Known reader opt-in migration only; no automatic retirement."}
def pinned_receipt(receipt,expected_receipt_git_blob):
    raw=exact_identity(pathlib.Path(receipt).read_bytes(),expected_receipt_git_blob);r=strict_json(raw)
    require(r["schema"]==RECEIPT_SCHEMA and r["expanded_snapshot"]["path"]==EXPANDED and r["normalized_manifest"]["path"]==NORMALIZED+"/manifest.json","unsupported root reader path/schema")
    return r
def pinned_manifest(receipt,manifest_path):
    raw=pathlib.Path(manifest_path).read_bytes();m=strict_json(raw)
    matches_source(raw,{k:receipt["normalized_manifest"][k]for k in ("git_blob","sha256","bytes")})
    require(m["format"]==FORMAT and m["bucket_bits"] in (4,6,8),"unsupported shard format/buckets")
    require(all(m["source"][k]==receipt["expanded_snapshot"][k] for k in ("git_blob","sha256","bytes")),"normalized manifest expanded snapshot mismatch")
    require(len(m["asset_order"])==receipt["actual_draft_report"]["new_verified_editable_native_candidates"],"manifest/receipt asset count mismatch")
    return m
def fetch_plan(receipt_path,expected_receipt_git_blob,manifest_path):
    r=pinned_receipt(receipt_path,expected_receipt_git_blob);m=pinned_manifest(r,manifest_path)
    paths=["manifest.json"]
    for grp,keys in (("paths",m["path_buckets"]),("receipts",m["receipt_buckets"]),("families",m["family_ids"]),("assets",m["asset_order"])):
        require(len(keys)==len(set(keys)),"duplicate shard ID")
        for id in keys:
            require(isinstance(id,str)and ID_RE.fullmatch(id),"unsafe shard identifier")
            paths.append(grp+"/"+id+".json")
    require(len(paths)==r["normalized_active_file_count"],"receipt active file count mismatch")
    return {"scope":"Fetch every active listed shard at the SAME independently pinned repository commit containing the coherent receipt. Verify complete reconstructed body before use. No fallback; don't infer current state from assigned work.",
            "receipt_path":RECEIPT,"expected_receipt_git_blob":expected_receipt_git_blob,"source_snapshot_commit":r["source_snapshot_commit"],
            "original_expected_expanded_blob":r["expanded_snapshot"]["git_blob"],"normalized_manifest_expected_blob":r["normalized_manifest"]["git_blob"],
            "paths":[{"repository_path":NORMALIZED+"/"+p,"native_relative_path":p}for p in paths]}
def check_current_index_snapshot_pins(idx,summary,receipt,receipt_blob,strict=False):
    d=check_index(idx,summary)
    if "expanded_registry_git_blob" in d:
        require(d["expanded_registry_git_blob"]==receipt["expanded_snapshot"]["git_blob"],"current authoritative expanded index pin differs from normalized receipt")
    if "normalized_registry_receipt" in d:
        require(d["normalized_registry_receipt"]==RECEIPT,"current normalized registry receipt path differs")
    if "normalized_snapshot_receipt_git_blob" in d:
        require(d["normalized_snapshot_receipt_git_blob"]==receipt_blob,"current authoritative normalized receipt index pin differs")
    if strict:
        require("expanded_registry_git_blob" in d,"current authoritative expanded index pin required for migrated reader")
    return d
def read_pinned(receipt_path,expected_receipt_git_blob,normalized,mode,expanded=None,index=None,expected_index_blob=None,require_current_index_snapshot_pin=False):
    require(mode in ("verify-both","normalized"),"deliberately select root reader mode; no fallback")
    require((expanded is not None)==(mode=="verify-both"),"expanded input must exist only for verify-both")
    require((index is None)==(expected_index_blob is None),"index path and independent Git pin must be paired")
    require(not require_current_index_snapshot_pin or index is not None,"migrated reader requires same-commit authoritative pinned index")
    r=pinned_receipt(receipt_path,expected_receipt_git_blob);base=pathlib.Path(normalized)
    m=pinned_manifest(r,base/"manifest.json")
    plan=fetch_plan(receipt_path,expected_receipt_git_blob,base/"manifest.json")
    raw=expand(read_shards(base))
    matches_source(raw,{k:r["expanded_snapshot"][k]for k in ("git_blob","sha256","bytes")})
    files=full_repack_check(base,raw,m)
    require(len(files)==r["normalized_active_file_count"] and sum(map(len,files.values()))==r["normalized_active_total_bytes"],"normalized active byte count mismatch")
    summary=report_summary(raw);require(summary==r["actual_draft_report"],"actual reconstructed report counts differ from root receipt")
    if mode=="verify-both":
        can=pathlib.Path(expanded).read_bytes();require(can==raw,"compatibility snapshot stale/different")
    if index is not None:
        current=exact_identity(pathlib.Path(index).read_bytes(),expected_index_blob);check_current_index_snapshot_pins(current,summary,r,expected_receipt_git_blob,require_current_index_snapshot_pin)
    return raw,summary
def exclusive_json(path,obj):
    path=pathlib.Path(path);raw=compact(obj)+b"\n"
    with path.open("xb")as f:f.write(raw)
    require(path.read_bytes()==raw,"exclusive receipt readback mismatch")
def main():
    a=argparse.ArgumentParser(description=__doc__);q=a.add_subparsers(dest="mode",required=True)
    b=q.add_parser("create");b.add_argument("expanded",type=pathlib.Path);b.add_argument("normalized",type=pathlib.Path);b.add_argument("index",type=pathlib.Path);b.add_argument("source_ref");b.add_argument("expected_expanded_blob");b.add_argument("expected_index_blob");b.add_argument("new_receipt",type=pathlib.Path)
    b=q.add_parser("fetch-plan");b.add_argument("receipt",type=pathlib.Path);b.add_argument("expected_receipt_git_blob");b.add_argument("manifest",type=pathlib.Path)
    b=q.add_parser("read");b.add_argument("receipt",type=pathlib.Path);b.add_argument("expected_receipt_git_blob");b.add_argument("normalized",type=pathlib.Path);b.add_argument("--reader-mode",required=True,choices=["verify-both","normalized"]);b.add_argument("--expanded",type=pathlib.Path);b.add_argument("--index",type=pathlib.Path);b.add_argument("--expected-index-blob");b.add_argument("--require-current-index-snapshot-pin",action="store_true");b.add_argument("--summary",action="store_true");b.add_argument("--new-legacy-output",type=pathlib.Path)
    x=a.parse_args()
    if x.mode=="create":
        r=new_receipt(x.expanded,x.normalized,x.index,x.source_ref,x.expected_expanded_blob,x.expected_index_blob);exclusive_json(x.new_receipt,r);print(git_blob(x.new_receipt.read_bytes()));return
    if x.mode=="fetch-plan":print(json.dumps(fetch_plan(x.receipt,x.expected_receipt_git_blob,x.manifest),indent=2));return
    raw,summary=read_pinned(x.receipt,x.expected_receipt_git_blob,x.normalized,x.reader_mode,x.expanded,x.index,x.expected_index_blob,x.require_current_index_snapshot_pin)
    if x.new_legacy_output:materialize_legacy(raw,x.new_legacy_output)
    elif x.summary:print(json.dumps(summary,indent=2))
    else:sys.stdout.buffer.write(raw)
if __name__=="__main__":main()
