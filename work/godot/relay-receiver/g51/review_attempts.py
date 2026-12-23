#!/usr/bin/env python3
"""G51 offline mixed-outcome audit. It never starts a simulator or opens a socket."""
from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path

from run import (ACK_MAX, ARMS_MAX_SPREAD, CLOCK_ERROR_US, COMMIT, END_ROUND_MAX,
                 EXIT_MAX, MANIFEST, READY_MAX, TAP, at, audit_clock, bound_tick, frames,
                 g45_audit, get, measure, need, one, pins, put, rejected, sha, validate_budget, wall)


def partial_clock(path):
    """Keep an interrupted record byte-for-byte; discard only its incomplete final line."""
    rows = []
    lines = path.read_bytes().splitlines(keepends=True)
    chopped = bool(lines and not lines[-1].endswith(b"\n"))
    if chopped:
        lines.pop()
    for line in lines:
        rows.append(json.loads(line))
    need(rows and rows[0]["kind"] == "registered", "missing observer registration")
    prev, origin = rows[0], rows[0]
    phase0 = origin["unix_us"]-(origin["mono_before_us"]+origin["mono_after_us"])/2
    for row in rows:
        half = (row["mono_before_us"]+row["mono_after_us"])/2
        need(row["pid"]==origin["pid"] and row["unix_us"]>=prev["unix_us"] and
             row["engine_tick"]>=prev["engine_tick"] and
             0<=row["mono_after_us"]-row["mono_before_us"] and
             abs(row["unix_us"]-half-phase0)<=CLOCK_ERROR_US, "interrupted clock is invalid in observed interval")
        prev = row
    return rows, chopped


def measure_timeout(path):
    need(not (path/"native.json").exists(), "timeout unexpectedly has a clean success record")
    role_paths = [path/f"{r}-clock.jsonl" for r in ("authority","client1","client2")]
    decoded = [partial_clock(p) for p in role_paths]
    tapes = [d[0] for d in decoded]
    need(len({t[0]["pid"] for t in tapes})==3,"timeout trace not three real process clocks")
    pairs=[]
    for t in tapes:
        console = []
        for x in t:
            if x["kind"]=="console":
                tag, body=x["line"].split(" ",1)
                console.append((tag, dict(json.loads(body),_stamp=x)))
        pairs.append(console)
    h,*others = [[row for tag,row in tape if tag=="G25"] for tape in pairs]
    ids = sorted(one(c,"connected")["id"] for c in others)
    ready = at(h,"seat_ready",1)
    need(len(ready)==2 and [r["id"] for r in ready]==ids and all(r["actor_count"]==0 for r in ready),
         "ordinary lower-first Ready order not observed")
    admitted = at(h,"lobby_admitted",1)
    need([(q["id"],q["team"]) for q in admitted]==list(zip(ids,[1,2])), "ordinary native team roles lost")
    spawn = {q["id"]:q["pose"] for q in at(h,"spawn",1)}
    pos = at(h,"authority_poses",1)
    ground = next(p for p in pos if set(p["positions"])=={str(i) for i in ids} and
                  all(p["positions"][str(i)]["grounded"] and math.dist(spawn[i],p["positions"][str(i)]["feet"])<.002 for i in ids))
    cam=[]
    for c in others:
        owner=one(c,"connected")["id"]
        other=ids[1-ids.index(owner)]
        cam.append(next(p for p in at(c,"client_poses",1) if p["id"]==owner and p["remote_id"]==other and
                        p["camera_matches_root"] and p["remote_visible"] and math.dist(p["self"],spawn[owner])<.002 and
                        math.dist(p["other"],spawn[other])<.002 and
                        math.dist(p["eye"],[spawn[owner][0],spawn[owner][1]+1.55,spawn[owner][2]])<.002))
    clk=[r for r in tapes[0] if r["kind"]=="physics"]
    need(all(q["engine_tick"]==p["engine_tick"]+1 for p,q in zip(clk,clk[1:])), "host physics clock has missing or repeated ticks")
    def narrow(row):
        return row["mono_after_us"]-row["mono_before_us"]<=CLOCK_ERROR_US
    # A failed run may contain preempted native clock reads. Do not use those
    # for cross-process wall-time brackets or relax the strict passing oracle.
    need(all(narrow(e["_stamp"]) for e in [ground,*cam]), "readiness clock interval disturbed")
    first,last=bound_tick([q for q in clk if narrow(q)],max(wall(ground),*(wall(c) for c in cam)))
    team2=ids[-1]
    net_inputs=[r for r in at(h,"authority_axes",1) if r["id"]==team2]
    need([r["axes"] for r in net_inputs]==[[0,1],[0,0]], "ordinary held/released W route was not isolated")
    keys=[r for tag,r in pairs[1+next(i for i,c in enumerate(others) if one(c,"connected")["id"]==team2)]
          if tag=="G25QA" and r["event"]=="native_actions"]
    releases=[r for r in keys if any(a.get("key")=="W" and not a.get("down") for a in r["actions"])]
    need(len(releases)==1, "missing actual ordinary W-up observation")
    goal=at(h,"objective",1)
    transition=[(r["data"]["objective_phase"],r["data"]["server_tick"],r["data"]["winner"]) for r in goal]
    need(len(transition)==3 and [p[0] for p in transition]==["neutral","holding","neutral"] and all(not r[2] for r in transition)
         and not any(at(h,event) for event in ("award","score_receipt","reset_applied","reset_confirmed","removed","exit")),
         "record is not the observed stop-beyond-objective non-score")
    boundary=next(p for p in pos if p["positions"][str(team2)]["feet"][2]<-2.78)
    before=pos[pos.index(boundary)-1]
    held, left=goal[1:]
    lo,hi=frames(before),frames(boundary)
    in_window=[f for f in clk if lo<=f["engine_tick"]<=hi]
    need(len(in_window)>2, "missing host native samples across crossing frame gap")
    biggest_lo=max(b["mono_before_us"]-a["mono_after_us"] for a,b in zip(in_window,in_window[1:]))
    biggest_hi=max(b["mono_after_us"]-a["mono_before_us"] for a,b in zip(in_window,in_window[1:]))
    last_pose=pos[-1]["positions"][str(team2)]
    up=releases[0]; accept=net_inputs[-1]
    need(all(narrow(e["_stamp"]) for e in (before,boundary,up,accept)) and
         wall(before)<wall(boundary)<wall(up)<wall(accept) and transition[2][1]<accept["tick"] and
         last_pose["grounded"] and last_pose["velocity"]==[0,0,0] and last_pose["feet"][2]<-3.65,
         "measured authority did not physically overshoot before neutral")

    return {
        "status":"timeout; objective dwell correctly reset after scripted W overshoot, no award observed",
        "ready_order":"lower-first",
        "host_ready_ticks":[frames(q) for q in ready],
        "first_ready_to_joint_camera_grounded_ticks":[first-frames(ready[0]),last-frames(ready[0])],
        "first_both_grounded_host_native_tick":frames(ground),
        "client_owned_camera_pose_frames":[q["frame"] for q in cam],
        "candidate_pose_first_meets_external_release_threshold": {
            "z_m":boundary["positions"][str(team2)]["feet"][2], "game_tick":boundary["tick"],
            "host_native_tick":frames(boundary), "previous_logged_game_tick":before["tick"],
            "previous_logged_pose_z_m":before["positions"][str(team2)]["feet"][2],
            "elapsed_wall_ms_from_previous_logged_pose":round((wall(boundary)-wall(before))/1000, 3),
            "largest_host_native_physics_interval_in_that_window_mono_bounds_ms":[round(biggest_lo/1000,3),round(biggest_hi/1000,3)],
        },
        "physical_hold_began_game_tick":held["data"]["server_tick"],
        "physical_hold_reset_game_tick":left["data"]["server_tick"],
        "exclusive_hold_observed_ticks":left["data"]["server_tick"]-held["data"]["server_tick"],
        "required_exclusive_hold_ticks":60,
        "native_W_up_applied_after_test_threshold_readback_wall_ms":round((wall(up)-wall(boundary))/1000,3),
        "actual_host_neutral_accepted_after_native_W_up_wall_ms":round((wall(accept)-wall(up))/1000,3),
        "actual_host_neutral_accepted_after_threshold_wall_ms":round((wall(accept)-wall(boundary))/1000,3),
        "actual_host_neutral_accepted_after_threshold_physics_ticks":frames(accept)-frames(boundary),
        "actual_host_neutral_game_tick":accept["tick"],
        "final_observed_floor_stop_z_m":last_pose["feet"][2],
        "last_complete_authority_pose_game_tick":pos[-1]["tick"],
        "partial_final_clock_records_ignored":sum(int(chopped) for _,chopped in decoded),
        "physics_clock_samples_over_2ms_excluded_from_shared_clock_bracket":sum(not narrow(row) for row in clk),
        "notes":["Unchanged launcher timed out awaiting actual score and checkpoint; killed its private role children in cleanup. No natural terminal or tracked clean exit claimed.",
                 "The combined external poll/ordinary client input chain exceeded the stopping margin once; the trace cannot isolate process CPU, poll, client scheduling and transport shares.",
                 "This arm establishes imperfect scripted reproducibility on this observed host, not a defect in the actual 60-tick scoring rules, and not a lower-ID order defect."],
        "first_native_clock_unix_us":min(t[0]["unix_us"] for t in tapes),
        "last_native_clock_sample_unix_us":max(t[-1]["unix_us"] for t in tapes),
        "raw_clock_sha256":{p.name:sha(p) for p in role_paths},
    }


def outcome(root, source):
    low=measure_timeout(root/"lower-first")
    high=root/"higher-first"
    native=get(high/"native.json")
    g45=g45_audit(native,"higher-first")
    trace, sample=audit_clock(high,native)
    metrics=measure(trace,sample)
    timing_control=copy.deepcopy(metrics["rounds"][0])
    timing_control["award_to_score_receipts_ticks"][1]=ACK_MAX+1
    count_control=copy.deepcopy(trace)
    del count_control[0][next(i for i,e in enumerate(count_control[0]) if e["event"]=="score_receipt" and e["round_id"]==1)]
    negatives=[
        rejected(lambda: measure(count_control,sample),"wrong accepted score receipt count or sender"),
        rejected(lambda: validate_budget(timing_control),"score receipt outside local timing budget"),
    ]
    first_positive_sample_unix_us=min(json.loads((f.read_text().splitlines())[0])["unix_us"] for f in high.glob("*clock.jsonl"))
    gap=(first_positive_sample_unix_us-low["last_native_clock_sample_unix_us"])/1e6
    need(gap > 0, "recorded arms overlap")
    pristine=len(pins(source)["files"])
    threshold=low["first_ready_to_joint_camera_grounded_ticks"]
    control=metrics["rounds"][0]["first_ready_to_joint_camera_grounded_ticks"]
    ready_span=[min(threshold[0],control[0]),max(threshold[1],control[1])]
    need(ready_span[1] <= READY_MAX and ready_span[1]-ready_span[0] <= ARMS_MAX_SPREAD, "initial readiness spread is not within budget")
    return {
        "task":"G51", "status":"mixed; do not promote two-arm repeatability", "revision":COMMIT,
        "manifest_sha256":MANIFEST,"matched_runtime_launcher_git_blobs":pristine,"host_physics_hz":60,
        "clock_observer_sha256":sha(TAP),"launch_audit_sha256":sha(Path(__file__).with_name("run.py")),
        "timing_audit_sha256":sha(Path(__file__)),
        "native_process_arms":2,"max_simultaneous_native_role_processes":3,
        "earliest_observed_next_arm_minus_last_observed_prior_arm_seconds":round(gap,3),
        "first_round_ready_timing_cross_arm_union_native_host_ticks":ready_span,
        "lower_first_timeout":low,
        "higher_first_pass":dict(metrics,ready_order="higher-first",source_ready_team_slots=g45["teams_by_sorted_identity"],
                                 process_exit_codes=native["exit_codes"],raw_sha256={f.name:sha(f) for f in sorted(high.iterdir())}),
        "offline_planted_checks_rejected":negatives,
        "original_source_only_declarative_budgets_native_ticks":{
            "joint_ready_bound_upper":READY_MAX,"same_event_receipt_upper":ACK_MAX,
            "round_teardown_upper":END_ROUND_MAX,"last_round_to_scripted_exit_upper":EXIT_MAX,
            "two_arm_spread_upper":ARMS_MAX_SPREAD},
        "limits":"Private exact Godot source on one Linux host, ordinary two-client loopback, scripted input and an observational tap. Neither real WAN/ping, throughput, 20-player gameplay, screenshots/human play, packaged release nor any formal plan gate.",
    }


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evidence-root", type=Path, default=Path(__file__).resolve().parent.parent/"evidence/g51")
    p.add_argument("--source", type=Path, default=Path(__file__).resolve().parent.parent/"scratch/g44-pin")
    p.add_argument("--output", type=Path)
    a=p.parse_args()
    d=outcome(a.evidence_root,a.source)
    if a.output:
        put(a.output,d)
    print(json.dumps(d,indent=2))
