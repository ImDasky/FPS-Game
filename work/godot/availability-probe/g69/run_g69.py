#!/usr/bin/env python3
"""Two native loopback peers read a detached owner-only respawn HUD."""
import argparse
import hashlib
import json
from pathlib import Path
import support_g65 as tag

live=tag.live
baseline_pins=tag.pins
baseline_verify=tag.verify
live.SCENE="res://tests/g69_availability_hud.tscn"
OLD_SCRIPTS={
    "g65_virtual_tag.gd":"f32fd90bebeecffc4d4d0882ba12bbb40afb5f9c748bb565209ce010246e09cf",
    "g65_virtual_tag.tscn":"f7ebfe9203987e5a406e8ff95e658424438fd6ef9e2bf451ef94ac14416dd1d6",
}
NEW_SCRIPTS=("g69_availability_hud.gd","g69_availability_hud.tscn","g69_respawn_hud.gd")
HUD_FENCES=[1,29,30,40,41,100,101,102,116]
REJECTED={
    "stale_clock":"stale_or_gap_clock",
    "elapsed_clock_cannot_render_negative":"elapsed_or_invalid_return_tick",
    "wrong_team_cannot_replace_label":"team_mismatch",
    "retired_absence_cannot_revive_timer":"stale_or_gap_clock",
    "retimestamped_old_expiry_cannot_revive_timer":"elapsed_or_invalid_return_tick",
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pins(root):
    prior=baseline_pins(root)
    live.require({key:prior[key] for key in OLD_SCRIPTS}==OLD_SCRIPTS,"G65 exact approved test baseline differs")
    check=root/"support_g65.py"
    live.require(sha(check)=="5574486a810ca9f736c74236df1a4194e332f6cd9a82f9b777e83b38d0215afd","G65 original launcher changed")
    return {**prior,**{file:sha(root/"game/tests"/file) for file in NEW_SCRIPTS},"support_g65.py":sha(check)}


def verify(procs, binds, logs):
    result=baseline_verify(procs,binds,logs)
    authority,*clients=[live.entries(log,"G69 ") for log in logs]
    roster=result["clients"]
    ids=sorted(x["peer_id"] for x in roster)
    readbacks={}
    echoes=live.all_events(authority,"authority_hud_echo")
    live.require(len(echoes)==2*len(HUD_FENCES),"wrong number of actual native HUD receipts")
    for tick in HUD_FENCES:
        at=[r for r in echoes if r["native_tick"]==tick]
        live.require(sorted(r["id"] for r in at)==ids and sorted(r["echo_count"] for r in at)==[1,2],
                     "authority HUD did not receive both matched native Label replies")
    for rows in clients:
        captures=live.all_events(rows,"native_hud_readback")
        live.require([r["clock"]["tick"] for r in captures]==HUD_FENCES,"unexpected native HUD capture clock")
        me=captures[0]["owner"]
        team=next(x["team"] for x in roster if x["peer_id"]==me)
        by_tick={rec["clock"]["tick"]:rec for rec in captures}
        active_camera=by_tick[1]["camera_id"]
        live.require(active_camera>0 and len({r["normal_label_id"] for r in captures})==1 and len({r["tag_label_id"] for r in captures})==1 and
                     len({r["overlay"]["label_id"] for r in captures})==1,"actor availability replaced the normal HUD/label")
        for frame in captures:
            tick=frame["clock"]["tick"]
            ticking=team==1 and 30<=tick<101
            delta=101-tick if ticking else 0
            seconds=(delta+59)//60
            expected=f"Team {team} · Respawn in {seconds}s" if ticking else ""
            overlay=frame["overlay"]
            live.require(frame["owner"]==me and frame["clock"]["tick_hz"]==60 and frame["samples"]==tick and
                         overlay["team"]==team and overlay["logical_tick"]==tick and overlay["label"]==expected and
                         overlay["label_visible"]==ticking and overlay["ticks_remaining"]==delta and overlay["seconds"]==seconds and
                         overlay["mode"]==("unavailable" if ticking else "active") and
                         frame["camera_current"]==(not ticking) and frame["camera_id"]==(0 if ticking else active_camera),
                         "owner-only logical countdown, native label or camera changed unexpectedly")
            live.require(frame["objective_score"]==[0,0] and frame["normal_hud"].startswith(f"Team {team}  |  Score 0 : 0") and
                         frame["tag_label"]==("Tags 0 : 0" if tick<30 else "Tags 0 : 1"),
                         "countdown changed the existing objective/tag HUD channels")
        negative=live.all_events(rows,"negative_local_timer")
        if team==1:
            live.require(by_tick[30]["overlay"]["seconds"]==by_tick[40]["overlay"]["seconds"]==2 and
                         by_tick[41]["overlay"]["seconds"]==by_tick[100]["overlay"]["seconds"]==1 and
                         by_tick[101]["overlay"]["label"]==by_tick[102]["overlay"]["label"]=="" and
                         by_tick[101]["rendered_fixture_phase"]=="returned" and by_tick[116]["visible_ticks"]==71,
                         "countdown transition or reset was not observed")
            live.require(len(negative)==5 and {r["test"]:r["result"] for r in negative}==REJECTED and all(r["unchanged"] for r in negative),
                         "stale/invalid timer controlled samples changed native label")
            live.require(all(r["previous"]["label"]=="" and not r["previous"]["label_visible"]
                             for r in negative if "revive_timer" in r["test"]),
                         "late stale timer control did not leave the already returned HUD clear")
        else:
            live.require(not negative and by_tick[116]["visible_ticks"]==0 and
                         all(r["camera_current"] and r["camera_id"]==active_camera for r in captures),
                         "unaffected player saw timer or changed camera")
        readbacks[str(team)]={
            "peer_id":me,"team":team,"visible_timer_ticks":by_tick[116]["visible_ticks"],
            "same_normal_hud_object":True,"same_owned_camera_object_when_active":True,
            "native_samples":[{"tick":t,"timer":by_tick[t]["overlay"]["label"],"timer_visible":by_tick[t]["overlay"]["label_visible"],
                               "seconds":by_tick[t]["overlay"]["seconds"],"camera_current":by_tick[t]["camera_current"]}
                              for t in HUD_FENCES],
        }
    live.require(sorted(readbacks)==["1","2"],"both actual accepted teams required")
    result["hud"]={"authority_tick_hz":60,"hud_echoes":len(echoes),"measured_ticks_each":116,"atomic_stale_controls":5,
                   "original_objective_and_tag_labels_retained":True,"real_client_native_label_readbacks":readbacks}
    result["hud_native_trace"]={"authority":authority,"clients":clients}
    return result


live.check_source=pins
live.verify=verify

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--godot",default="godot")
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    p.add_argument("--report",type=Path,required=True)
    args=p.parse_args()
    if args.report.exists():p.error("choose a new report path")
    result=live.launch(args.godot,args.root)
    result["task"]="G69"
    result["scope"]="detached native HUD Label readback on two real loopback Godot clients with one abstract tag; no render, default, package, human, public or weapon behavior"
    for name in ("virtual_tag_native_trace","hud_native_trace"):
        result[name]=result["summary"].pop(name)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    with args.report.open("x",encoding="utf-8") as dest:
        json.dump(result,dest,indent=2,sort_keys=True)
        dest.write("\n")
    print(json.dumps(result["summary"]["hud"],sort_keys=True))
