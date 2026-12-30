#!/usr/bin/env python3
"""Compile a coverage-first dispatch overlay; never mutate the canonical manifest.
Draft breadth is not asset acceptance. A reservation requires exact source/interface
verification by the worker. Symbolic dependencies are not automatically satisfied.
Canonical category A–S manifests remain the queue/task-state inputs. This compiler does
not read draft-coverage-registry.json (retained historical under normalized-only); current
actual draft record readers must use registry_normalization_pilot/read_current_draft_registry.py.
"""
import argparse, collections, hashlib, json
from pathlib import Path

LETTERS = "ABCDEFGHIJKLMNOPQRS"
FINAL = {"APPROVED", "INTEGRATED"}
EXISTING = {"ASSIGNED","IN_PROGRESS","VALIDATING","REVIEW_PENDING","REVISION_REQUIRED"}
VALID = FINAL | EXISTING | {"BACKLOG","READY","BLOCKED"}

def load_manifest(directory):
    return [row for c in LETTERS for row in json.loads((directory/f"{c}.json").read_text())]

def signature(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def stage(row):
    s=row["current_status"]
    if s in FINAL: return "PRESERVE_ACCEPTED"
    if s == "BLOCKED": return "RESOLVE_ACTUAL_BLOCKER"
    if s in EXISTING: return "REUSE_EXISTING_CANDIDATE_OR_RECONCILE"
    if s in {"BACKLOG","READY"}: return "SOURCE_INTERFACE_PREFLIGHT"
    raise ValueError(f"unknown status {s}")

def compile_plan(rows, revision, expected=1067):
    ids=[r["id"] for r in rows]
    if len(rows)!=expected or len(set(ids))!=len(ids): raise ValueError("inventory count/uniqueness")
    if any(r.get("baseline") is not True or r.get("current_status") not in VALID for r in rows):
        raise ValueError("non-baseline or invalid state")
    groups=collections.defaultdict(list)
    for r in rows:
        lane=r["assigned_agent"]
        if lane not in tuple(f"{i:02d}" for i in range(1,7)):raise ValueError("unknown lane")
        # Subcategory forms only an initial grouping, NOT proof of material compatibility.
        groups[(lane,r["category"],r["subcategory"])].append(r)
    families=[]
    for (lane,cat,sub), rs in sorted(groups.items()):
        members=[]
        for r in sorted(rs,key=lambda r:(r.get("priority",99),r["id"])):
            members.append({"id":r["id"],"canonical_status":r["current_status"],"action":stage(r),
                            "priority":r.get("priority"),"dependency_markers":r.get("dependencies",[]),
                            "registered_source_paths":len(r.get("source_paths") or []),
                            "registered_production_paths":len(r.get("production_paths") or []),
                            "dispatch_verified":False})
        families.append({"lane":lane,"category":cat,"provisional_family":sub,"members":members})
    return {"schema_version":1,"canonical_manifest_revision":revision,
            "baseline_distinct":len(ids),"canonical_state_counts":dict(sorted(collections.Counter(r["current_status"] for r in rows).items())),
            "coverage_actions":dict(sorted(collections.Counter(stage(r) for r in rows).items())),
            "provisional_family_count":len(families),"actual_new_candidates_created":0,
            "verified_ready_reservations":0,"quality_approval_changes":0,
            "inventory_identity_sha256":signature(sorted(ids)),
            "families":families}

def affected_gates(records, changed):
    # Affected evidence must name every source, dependency, engine, config, fixture,
    # test and visual setting on which it relies. Missing inputs are not reusable.
    # Input values are content identity tokens from a separately verified ledger.
    # Returns gate IDs only, never updates acceptance status.
    result=[]
    for rec in records:
        pins=rec.get("inputs") or {}
        if not pins or not set(rec.get("required_inputs", [])).issubset(pins) or any(k in pins and pins[k]!=value for k,value in changed.items()):
            result.append(rec["gate_id"])
    return sorted(result)

def main():
    p=argparse.ArgumentParser();p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--revision",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    plan=compile_plan(load_manifest(a.manifest),a.revision)
    a.output.write_text(json.dumps(plan,ensure_ascii=False,separators=(",",":"))+"\n")
    print(json.dumps({k:v for k,v in plan.items() if k!="families"},indent=2))
if __name__=="__main__": main()
