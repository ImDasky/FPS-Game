"""Explicit opt-in compatibility reader; no repo writes, approvals, fallback or source changes."""
import argparse, collections, pathlib, re, sys
from normalize_draft_registry import expand, git_blob, read_shards, require, sha, strict_json

def exact_identity(raw, expected_git_blob):
    require(isinstance(expected_git_blob,str) and re.fullmatch(r"[0-9a-f]{40}",expected_git_blob), "expected pinned Git blob required")
    require(git_blob(raw)==expected_git_blob,"registry does not match independently pinned expected Git blob")
    return raw

def read_registry_bytes(*,expected_git_blob,expanded=None,normalized=None,mode):
    """Caller chooses explicit source mode. Both sources required for migration audit.
    Normalized-only callers must pin a separately trusted expected expanded blob (not the
    normalized manifest's self-asserted value); no fallback on corruption/absence."""
    require(mode in ("expanded","verify-both","normalized"),"explicit reader mode required")
    require((expanded is not None)==(mode in ("expanded","verify-both")),"expanded input/mode mismatch")
    require((normalized is not None)==(mode in ("normalized","verify-both")),"normalized input/mode mismatch")
    canonical=exact_identity(pathlib.Path(expanded).read_bytes(),expected_git_blob) if expanded is not None else None
    projected=exact_identity(expand(read_shards(pathlib.Path(normalized))),expected_git_blob) if normalized is not None else None
    if mode=="verify-both":require(canonical==projected,"canonical and projected compatibility bytes differ")
    raw=canonical if canonical is not None else projected
    obj=strict_json(raw)
    require(isinstance(obj,dict) and isinstance(obj.get("records"),list),"unsupported registry envelope")
    return raw

def read_registry(**kwargs):
    """Drop-in parsed JSON payload, preserving exact row order and unknown fields."""
    return strict_json(read_registry_bytes(**kwargs))

def report_consumer_view(obj):
    """Minimal audited consumer projection: not an asset validator or approval decision."""
    records=obj["records"]
    ids=[x["asset_id"] for x in records]
    require(len(ids)==len(set(ids)),"duplicate consumer row ID")
    status=dict(collections.Counter(r["canonical_status"] for r in records))
    require(obj["actual_distinct_new_drafts"]==len(records),"header/actual row count mismatch")
    require(obj["actual_drafts_with_revision_required"]==status.get("REVISION_REQUIRED",0),"revision-required count mismatch")
    require(all(type(r["integrated"]) is bool for r in records),"invalid integrated flag")
    require(obj["additional_integrated"]==sum(r["integrated"] for r in records),"integrated count mismatch")
    return {"asset_order":ids,"new_verified_editable_native_candidates":len(records),
            "actual_revision_required":status.get("REVISION_REQUIRED",0),
            "new_integrated":obj["additional_integrated"],"new_fully_accepted":obj["additional_fully_accepted"],
            "canonical_status_counts":status,"as_of":obj["as_of"]}
def materialize_legacy(raw,destination):
    """Exclusive creation for an isolated legacy consumer. Never replace existing file."""
    out=pathlib.Path(destination)
    with out.open("xb") as f:f.write(raw)
    require(out.read_bytes()==raw,"legacy file readback mismatch")
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--mode",required=True,choices=["expanded","verify-both","normalized"])
    a.add_argument("--expected-git-blob",required=True)
    a.add_argument("--expanded",type=pathlib.Path)
    a.add_argument("--normalized",type=pathlib.Path)
    a.add_argument("--legacy-output",type=pathlib.Path)
    x=a.parse_args()
    raw=read_registry_bytes(expected_git_blob=x.expected_git_blob,mode=x.mode,expanded=x.expanded,normalized=x.normalized)
    if x.legacy_output:materialize_legacy(raw,x.legacy_output)
    else:sys.stdout.buffer.write(raw)
if __name__=="__main__":main()
