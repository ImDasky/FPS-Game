#!/usr/bin/env python3
"""Native G58 observer proof over unchanged G50 authority and G44 game sources."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

G44 = "4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0"
G50 = {
    "g50_respawn.gd": "26aba3a90195907932615d00e96471f5426b7485a60d7c59412bdec7d2384a4a",
    "g50_eligibility_projection.gd": "b40f7cd8718999b936c389e9599344e68de4050ced9fb92687088f59ee689d18",
    "g50_local_motion.gd": "d94b5f0f3816758bb7a6e315ac07704c6ae5b55817cb23489f8eef0859e738ca",
}
FILES = ("g58_availability_view.gd","g58_projection.gd","g58_projection.tscn")
CASE_REASONS = {
    "unsupported_version": "unsupported_schema",
    "one_pose_is_not_a_valid_roster": "incomplete_roster",
    "absent_actor_must_have_no_pose": "absent_pose",
    "old_score_cannot_attach_to_current_tick": "score_route_changed",
    "unavailable_occupant_cannot_appear_on_current_score": "unavailable_occupancy",
    "retimestamped_unavailable_capture_cannot_display": "bad_score_occupancy",
    "old_actor_epoch_does_not_restore_body": "stale_epoch",
    "higher_epoch_pose_alone_does_not_restore_body": "explicit_return_required",
    "explicit_return_before_declared_tick_rejected": "return_not_due",
    "moving_agreed_return_tick_rejected": "return_tick_changed",
    "publication_gap_cannot_advance_clock": "unexpected_tick",
    "earlier_complete_report_is_stale": "unexpected_tick",
    "return_claim_to_other_teams_marker_rejected": "wrong_return_marker",
    "old_epoch_after_valid_return_ignored": "stale_epoch",
    "new_team_claim_cannot_rewrite_roster": "wrong_seat_or_team",
    "wrong_round_score_not_rendered": "score_route_changed",
}


def require(check, detail):
    if not check:
        raise RuntimeError(detail)


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def pins(root):
    manifest=root/"source_manifest.json"
    require(sha(manifest)==G44,"wrong G44 candidate")
    rows=json.loads(manifest.read_text())["files"]
    require(len(rows)==18 and all(sha(root/"game"/x["path"])==x["sha256"] for x in rows),
            "G44 runtime files changed or missing")
    require(all(sha(root/"game/tests"/n)==h for n,h in G50.items()),"G50 native authority fixture drifted")
    return {n:sha(root/"game/tests"/n) for n in FILES}


def extract(lines, prefix):
    rows=[json.loads(line[len(prefix):]) for line in lines if line.startswith(prefix)]
    require(len(rows)==1, f"expected exactly one {prefix} native trace")
    return rows[0]


def replay(root, godot):
    input_pins=pins(root)
    with tempfile.TemporaryDirectory(prefix="relay-g58-") as name:
        cache=Path(name)
        env=os.environ.copy()
        for key, relative in (("XDG_DATA_HOME","data"),("XDG_CONFIG_HOME","config"),
                              ("XDG_CACHE_HOME","cache"),("XDG_RUNTIME_DIR","runtime")):
            path=cache/relative
            path.mkdir(mode=0o700)
            env[key]=str(path)
        run=subprocess.run([godot,"--headless","--path",str(root/"game"),"--fixed-fps","60",
                            "res://tests/g58_projection.tscn"],env=env,capture_output=True,text=True,timeout=15)
    lines=(run.stdout+"\n"+run.stderr).splitlines()
    require(run.returncode==0 and not any(x.startswith(("ERROR:","SCRIPT ERROR:","WARNING:")) for x in lines),
            f"native engine failed: {lines[:12]}")
    view=extract(lines,"G58_VIEW ")
    authority=extract(lines,"G50_RESPAWN ")
    require(view["status"]=="PASS" and len(view["checks"])==23 and all(view["checks"].values()),"native projection checks failed")
    require(authority["status"]=="PASS" and len(authority["checks"])==23 and all(authority["checks"].values()) and not authority["awards"],
            "authority G50 no longer passed unchanged beneath the view")
    require(view["scoring_frames_per_view"]==[116,116] and view["ticks"]==116 and view["absent_ticks"]==71,
            "wrong number of published/present/unavailable native ticks")
    require(view["cases"]=={name:{"codes":[reason,reason],"atomic_rejection":True} for name,reason in CASE_REASONS.items()},
            "a negative frame mutated a view, clock or scoreboard")
    ticks={s["tick"]:s for s in view["samples"]}
    require(sorted(ticks)==[1,29,30,100,101,102,105,116],"expected native checkpoints did not run")
    require(all(x["roster_count"]==2 and x["target_team"]==1 and x["other_team"]==2 and x["both_views_match"] for x in ticks.values()),
            "availability was confused with a lost/changed seat")
    require(ticks[29]["hold"]>0 and ticks[29]["occupancy"]==1 and ticks[29]["actor_epoch"]==1,
            "pre-absence real holding signal was not present")
    require(all(ticks[k]["actor_pose"] is None and ticks[k]["actor_state"]=="unavailable" and ticks[k]["hold"]==ticks[k]["occupancy"]==0 for k in (30,100)),
            "absent actor leaked native pose or score")
    require(ticks[101]["actor_epoch"]==3 and ticks[101]["actor_state"]=="returned" and
            abs(view["return_pose"][0]-.6)<.002 and view["return_pose"][1:]==[0,9] and
            ticks[101]["actor_pose"]==view["return_pose"],
            "view did not return at tick 101 to the admitted right marker")
    require(pins(root)==input_pins, "exact native test inputs changed")
    return {
        "task":"G58","g44_manifest_sha256":G44,"g50_inputs":G50,"observer_source_sha256":input_pins,
        "view":view,"authority_checks":len(authority["checks"]),"authority_epoch_facts":authority["metrics"],
        "limit":"native offline projections over actual G50 authority; no game default, real RPC client, package or human/visual test",
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument("--godot",default="godot")
    parser.add_argument("--report",type=Path,required=True)
    user=parser.parse_args()
    if user.report.exists():parser.error("choose a new report path")
    result=replay(user.root,user.godot)
    user.report.parent.mkdir(parents=True,exist_ok=True)
    with user.report.open("x",encoding="utf-8") as dest:
        json.dump(result,dest,indent=2,sort_keys=True)
        dest.write("\n")
    print("G58 PASS: 23 native projection checks, 16 atomic negatives per view, 116 matching score routes.")
