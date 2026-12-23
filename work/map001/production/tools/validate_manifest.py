#!/usr/bin/env python3
"""Audit Map 001's manifest. No approval is inferred from file count or render presence."""
from pathlib import Path
import argparse, json, re
from collections import Counter
STATES={"BACKLOG","READY","ASSIGNED","IN_PROGRESS","VALIDATING","REVIEW_PENDING","REVISION_REQUIRED","APPROVED","INTEGRATED","BLOCKED"}
KEYS=("id","asset_name","category","subcategory","assigned_agent","priority","dependencies","technical_specifications","visual_acceptance_criteria","current_status","expected_deliverables","repository_destination","screenshot_destination","validation_requirements","retry_count","review_history")
def validate(root):
 errors=[]
 index=json.loads((root/"manifest/index.json").read_text())
 rows=[]
 for cat,count in index["category_actual_counts"].items():
  d=json.loads((root/"manifest"/(cat+".json")).read_text())
  if len(d)!=count:errors.append(f"{cat}: actual {len(d)} != {count}")
  rows.extend(d)
 counts=Counter(r.get("current_status") for r in rows)
 ids=[r.get("id") for r in rows]
 if len(rows)!=1067 or len(set(ids))!=1067:errors.append("baseline cardinality/duplicate IDs")
 for r in rows:
  i=r.get("id")
  if any(k not in r for k in KEYS): errors.append(f"{i}: missing mandatory task field")
  if r.get("current_status") not in STATES:errors.append(f"{i}: invalid state")
  if not re.match(r"^(0[1-6])$",str(r.get("assigned_agent",""))):errors.append(f"{i}: bad owner")
  if r.get("current_status") in {"APPROVED","INTEGRATED"}:
   if r.get("validation_status")!="PASS":errors.append(f"{i}: approved without validation PASS")
   if not isinstance(r.get("visual_quality_score"),(int,float)) or r["visual_quality_score"]<90:errors.append(f"{i}: missing review threshold")
   if not r.get("reviewing_agent") or r.get("reviewing_agent")==r.get("producing_agent"):errors.append(f"{i}: independent reviewer absent")
   for key in ("source_paths","production_paths","preview_paths","licensing_provenance","git_commit"):
    if not r.get(key):errors.append(f"{i}: approved lacks {key}")
   if r.get("critical_failures"):errors.append(f"{i}: critical failures")
   if r.get("current_status")=="INTEGRATED" and not r.get("integration_receipt"):
    errors.append(f"{i}: integrated without receiving/runtime evidence")
 for n,key in [(87,"assemblies"),(7,"demonstrations")]:
  a=json.loads((root/"manifest"/(key+".json")).read_text())
  if len(a)!=n or any(x.get("baseline") for x in a):errors.append(f"{key}: support count or baseline collision")
 # Registry is an index only. It cannot grant production acceptance.
 if (root/"registry.json").exists():
  registry=json.loads((root/"registry.json").read_text())
  if set(registry)!=set(ids):errors.append("registry/manifest id mismatch")
  for r in rows:
   if r["id"] in registry and registry[r["id"]].get("status")!=r["current_status"]:
    errors.append(f"{r['id']}: registry status mismatch")
 return {"pass":not errors,"count":len(rows),"unique_ids":len(set(ids)),"states":dict(counts),"errors":errors}
def main():
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path(__file__).resolve().parent.parent);a=p.parse_args()
 result=validate(a.root);print(json.dumps(result,indent=2));raise SystemExit(not result["pass"])
if __name__=="__main__":main()
