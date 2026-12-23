#!/usr/bin/env python3
"""Run a dedicated two-client symbolic-tag-to-availability Godot source fixture."""
import argparse
import hashlib
import json
from pathlib import Path
import support_g64 as live


BASE_FIXTURE = {
    "g64_live_availability.gd": "ebae8a8c995c18ccf781a3ca5c60c9d83a5556e2d5066339ee2d6f31f9f37aaa",
    "g64_live_availability.tscn": "c24a96e064ef8376fdb67ac5024f05f51c04fa992480bd04ec792e040edf4cbe",
}
SCRIPT = "g65_virtual_tag.gd"
SCENE_FILE = "g65_virtual_tag.tscn"
TAG_FENCES = [1,29,30,100,101,116]

base_check = live.check_source
base_verify = live.verify
live.SCENE = "res://tests/" + SCENE_FILE


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pins(root):
    original=base_check(root)
    live.require(original==BASE_FIXTURE,"G64 lifecycle fixture drift")
    support=root/"support_g64.py"
    live.require(sha(support)=="9dc3fdc357576736cee4dbe6e10996bd70f3d4bb33fcc8c854d430f748cd1346",
                 "G64 original loopback runner drift")
    return {**original, **{n:sha(root/"game/tests"/n) for n in (SCRIPT,SCENE_FILE)}, "support_g64.py":sha(support)}


def verify(procs, binds, logs):
    # Preserve all original native G64 lifecycle checks and add the distinct,
    # symbolic score receipts, exact event history and duplicate controls.
    result=base_verify(procs,binds,logs)
    host,*clients=[live.entries(log,"G65 ") for log in logs]
    everyone=[e["peer_id"] for e in result["clients"]]
    ids=sorted(everyone)
    event=live.one(host,"committed")
    old_round=live.one(host,"old_round_ignored")
    duplicate=live.one(host,"duplicate_ignored")
    stale=live.one(host,"old_life_ignored_after_return")
    live.require(event["tick"]==30 and event["tag"]["round_id"]==result["round_id"] and event["tag"]["serial"]==1 and
                 event["tag"]["source_peer"]==ids[1] and event["tag"]["target_peer"]==ids[0] and
                 event["tag"]["source_team"]==2 and event["tag"]["target_team"]==1 and event["tags"]==[0,1],
                 "the tested native virtual-tag event did not commit exactly once with the accepted identities")
    live.require(old_round["reason"]=="stale_round" and old_round["tags"]==[0,0] and duplicate["reason"]=="duplicate_event" and
                 duplicate["tick"]==30 and duplicate["target_absent"] and duplicate["tags"]==[0,1],
                 "prior-round or repeated event changed the outcome")
    live.require(stale["tick"]==101 and stale["reason"]=="stale_actor_epoch" and stale["tags"]==[0,1] and
                 not stale["target_absent"] and [stale["old_epoch"],stale["current_epoch"]]==result["target_epoch"],
                 "retired-life event affected the returned actor or score")
    fences={e["tick"]:e["body"] for e in live.all_events(host,"score_fence_sent")}
    echoes=live.all_events(host,"score_echo_matched")
    live.require(sorted(fences)==TAG_FENCES and len(echoes)==2*len(TAG_FENCES),"native tag-score fence count differs")
    for tick in TAG_FENCES:
        expected=fences[tick]
        respondents=[row for row in echoes if row["tick"]==tick]
        should=[0,0] if tick<30 else [0,1]
        live.require(expected["tags"]==should and expected["event"]==(event["tag"] if tick>=30 else {}) and
                     sorted(r["id"] for r in respondents)==ids and sorted(r["count"] for r in respondents)==[1,2] and
                     all(r["tags"]==should for r in respondents),"different tally or not two real score echoes")
    for client in clients:
        receipts=live.all_events(client,"native_tag_view")
        live.require([r["seen"]["packet"]["tick"] for r in receipts]==TAG_FENCES and
                     len({r["id"] for r in receipts})==1 and receipts[0]["id"] in ids,"client did not observe exact tag frames")
        me=receipts[0]["id"]
        seen={r["seen"]["packet"]["tick"]:r["seen"] for r in receipts}
        live.require(all(r["seen"]["packet"]==fences[r["seen"]["packet"]["tick"]] and
                         r["seen"]["label_visible"] and r["seen"]["team"]==(1 if me==ids[0] else 2) and
                         r["seen"]["tag_label"]==("Tags 0 : 0" if r["seen"]["packet"]["tick"]<30 else "Tags 0 : 1") and
                         r["seen"]["objective_score"]==[0,0] for r in receipts),
                     "actual client badge disagreed with tag/accepted team or changed objective scoring")
        live.require(all(not seen[t]["target_visible"] and seen[t]["target_pose"] is None for t in (30,100)) and
                     seen[101]["target_visible"] and seen[101]["target_pose"]==result["return_position"] and
                     seen[101]["target_epoch"]==result["target_epoch"][1],"score receipt not correlated with actual availability and return")
    result["virtual_tag"]={
        "only_event":event["tag"],"authority_tag_commits":1,"final_teams_tag_count":[0,1],
        "score_receipt_ticks":TAG_FENCES,"score_echoes":len(echoes),"intact_objective_score":[0,0],
        "ordinary_duplicate_discarded":True,"old_round_discarded":True,
        "nonduplicate_old_life_event_discarded":True,
        "both_visible_client_tag_labels":True,
    }
    result["virtual_tag_native_trace"]={"authority":host,"clients":clients}
    return result


live.check_source=pins
live.verify=verify

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument("--godot",default="godot")
    parser.add_argument("--report",type=Path,required=True)
    args=parser.parse_args()
    if args.report.exists():parser.error("choose a new report path")
    proof=live.launch(args.godot,args.root)
    proof["task"]="G65"
    proof["scope"]="symbolic game-only virtual-tag credit driving G64 fixture state with two actual loopback Godot clients; no weapon, aiming, damage, human play, default or package change"
    proof["virtual_tag_native_trace"]=proof["summary"].pop("virtual_tag_native_trace")
    args.report.parent.mkdir(parents=True,exist_ok=True)
    with args.report.open("x",encoding="utf-8") as out:
        json.dump(proof,out,indent=2,sort_keys=True)
        out.write("\n")
    print(json.dumps(proof["summary"],sort_keys=True))
