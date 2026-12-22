#!/usr/bin/env python3
"""Check the F02 draft packet for integrity and internal consistency; never approve a planner node."""
import argparse
import hashlib
import json
from pathlib import Path


PARTS = ("baseline", "candidate", "counterexample", "receiving_test", "runner", "provenance", "planner-readonly")
SLOTS = ["baseline","candidate","counterexample","receiving_test"]


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify(root):
    dirname = root / "evidence"
    all_hashes = json.loads((root/"SHA256SUMS.json").read_text())
    need(set(all_hashes)=={name+".json" for name in PARTS}, "Wrong evidence manifest.")
    evidence = {}
    for name in PARTS:
        p = dirname/(name+".json")
        raw = p.read_bytes()
        need(hashlib.sha256(raw).hexdigest()==all_hashes[name+".json"], "Evidence digest changed: "+name)
        evidence[name] = json.loads(raw)
    need(len(set(all_hashes.values()))==len(PARTS),"Duplicate evidence digests.")
    base,candidate,negative,receiver,runner,prov,planner=(evidence[name] for name in PARTS)
    need(planner["inspected_stage"]["files"]==SLOTS and not planner["inspected_stage"]["human"],"Unexpected F02 contract.")
    need(planner["inspected_stage"]["regressions"]==[] and planner["readiness"]["accepted"]==0 and planner["readiness"]["ready"]==["F01","F02"],"Wrong starting planner checkpoint.")
    need(not planner["submitted_or_written_state"] and planner["provisional_pin_is_not_a_receipt_input"] and not runner["version_or_review_decision_assigned"],"Draft cannot contain a state change or signoff.")
    need(prov["read_commit"]==planner["base_commit"]==runner["checkout"]["base_review_commit"] and
         len(prov["v7_isolated_planner_blobs"])==runner["checkout"]["v7_blob_verified_input_count"]==41,
         "Planner and checkout provenance differ.")
    digest = runner["source_probe_native_sha256"]
    need(len({digest,base["provenance"]["native_source_report_sha256"],candidate["native_report_sha256"],
              candidate["independent_QA_native_report_sha256"],candidate["fresh_assembly_labeled_native_report_sha256"],
              negative["g02_source_report_sha256"],receiver["g02_fresh_receiver"]["source_report_sha256"]})==1,
         "Native baseline, candidate and review digests disagree.")
    need(base["measured_actual"]["verdict"]==candidate["measured_actual"]["verdict"]=="accept" and
         base["measured_actual"]["triangles"]==candidate["measured_actual"]["triangles"]==59760 and
         abs(candidate["chip_front_depth_mm"]-4.0)<=0.03 and
         abs(candidate["chip_volume_loss_mm3"]-530.3008)<=1.0,
         "Bench control or candidate exceeds the import measurement guard.")
    units,orient=negative["g02_wrong_units"],negative["g02_reversed_jamb"]
    need(units["verdict"]==orient["verdict"]=="reject" and not units["gates"]["world_bounds"] and
         orient["gates"]["world_bounds"] and orient["gates"]["volume"] and not orient["gates"]["chip_on_correct_edge"],
         "Expected native negative not preserved.")
    need(negative["fake_editor_control"]["harness_exit"]==1 and not negative["fake_editor_control"]["produced_report"],
         "False-success editor control did not fail.")
    need(runner["export_preflight_native_sha256"]==negative["g11_source_report_sha256"] and
         set(negative["g11_missing_templates_control"])=={"debug","release"} and
         all(n["missing_template_confirmed"] and n["exit"]!=0 and not n["files"] for n in negative["g11_missing_templates_control"].values()) and
         all(x["status"]=="blocked" and not x["booted"] for x in runner["capabilities"]["native_standalone_release_debug_launch"].values()),
         "Known export blocker was lost or treated as a pass.")
    stock=receiver["g14_relay_stock_actual_receiver"]
    check=receiver["g17_independent_proof"]
    need(stock["visual_glb_sha256"]==check["same_glb_sha256"] and
         stock["matched_meshes"]==check["matched_meshes"]==52 and
         stock["matched_triangles"]==39172 and stock["orientation_negative_rejected_meshes"]==52 and
         stock["physics_signature_unchanged"] and not check["visual_collision_nodes"] and
         check["mirror_with_same_aggregate_bounds_and_triangles_rejected"] and
         check["foreign_physics_injected_with_unchanged_visuals_rejected"],
         "Technical receiving evidence mismatched or confused with art collision.")
    need(runner["capabilities"]["target_gpu"] is None and
         "unverified" in runner["capabilities"]["godot_native_frame_capture"] and
         "complete same-session G22 result" in receiver["not_supplied_or_approved"],
         "Undemonstrated hardware/capture/session capability cannot be filled from these tests.")
    return {"checked_evidence_files":len(evidence),"planner_slots_present":SLOTS,
            "scope":"Checksums and consistency only, not review/approval or rerun of Godot.",
            "official_state_written":False}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--packet",type=Path,default=Path(__file__).resolve().parent)
    cfg=p.parse_args()
    print(json.dumps(verify(cfg.packet),indent=2))
