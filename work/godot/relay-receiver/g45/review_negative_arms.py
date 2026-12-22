#!/usr/bin/env python3
"""Independent observations for the exact G44 intermission and collision controls."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from review_live_seats import PIN, MAIN, audit, need, of, one, ready_rows

def roles(d):
    need(d["manifest_sha256"]==PIN and d["exit_codes"]==[0,0,0] and len(d["records"])==len(d["actual_binds"])==3,"wrong runtime/clean exit")
    h,*cp=d["records"]
    for p,e in zip(d["actual_binds"],d["records"],strict=True):
        b=one(e,"bound")
        need(b["main"]==b["configured_main"]==MAIN and p["bindings"]==[["127.0.0.1",b["port"]]],"not the actual default role on private socket")
    players={one(c,"connected")["id"]:c for c in cp}
    keys=sorted(players)
    known=of(h,"lobby_admitted")
    need(len(keys)==2 and [a["id"] for a in known]==keys and [a["team"] for a in known]==[1,2],"not lower-first opposite slot mapping reenacted")
    right,left=keys
    need(ready_rows(known[-1]["ledger"])=={right:1,left:2},"wrong real ledger")
    need(not any(r["new_round_id"]!=1 for z in d["records"] for r in of(z,"round_open")),"unexpected rematch")
    need(sorted(p["id"] for p in of(h,"lobby_released"))==keys and not ready_rows(of(h,"lobby_released")[-1]["ledger"]),"terminal player ledger not empty")
    return h,players,right,left

def review_leave(d):
    h,players,right,left=roles(d)
    a=one(h,"intermission_cancelled")
    b=one(players[right],"intermission_cancelled")
    native=d["summary"]["survivor_hud_samples_after_terminal"]
    expected="Round 1  |  Team 1  |  Score 0 : 1\nTeam 2 captured Relay.  Next round canceled because the other player left."
    need(a["departed_id"]==left and a["surviving_id"]==right and a["ended_round_id"]==b["ended_round_id"]==1 and
         not of(players[left],"intermission_cancelled") and d["summary"]["seconds_surviving_after_departure"]>2.5 and len(native)>10 and
         all(x["visible_in_tree"] and x["label"]==expected for x in native[-10:]),"no actual surviving cancellation label or wrong team")
    need(len(of(h,"award"))==1 and len(of(h,"score_receipt"))==2 and len(one(h,"reset_confirmed")["data"]["receipt_ids"])==2 and
         of(h,"lobby_released")[0]["ledger"]["seats"]==[{"peer_id":right,"team":1}],"valid round-one result or original surviving team changed")
    return {"no_round_two_after_ordinary_leave":True,"same_HUD_history":expected,"real_hold_observed_seconds":d["summary"]["seconds_surviving_after_departure"]}

def review_block(d):
    h,players,right,left=roles(d)
    contacts=[x for x in d["block_contacts"] if x["event"]=="contact"]
    need(len(contacts)>4 and contacts[-1]["count"]>=150 and all(x["id"]==left and 1.68<x["feet"][2]<1.73 and x["grounded"] for x in contacts),
         "no actual planted collision response from proper team's moving body")
    need(not any(of(h,event) for event in ["award","score_receipt","reset_applied","reset_confirmed","intermission_cancelled"]),"physically blocked hold still scored or reset")
    moves=of(h,"authority_axes")
    need([(x["id"],x["axes"]) for x in moves]==[(right,[1,0]),(right,[0,0]),(left,[0,1]),(left,[0,0])],"wrong role sent ordinary blocked-route input")
    trace=of(h,"authority_poses")
    terminal=[x["data"] for x in of(h,"objective") if x["data"]["session_phase"]=="ended"]
    # Pose reports are sampled on a 6-tick cadence; classify by actual terminal clock.
    held_after=terminal[0]["server_tick"]-moves[-1]["tick"] if len(terminal)==1 else -1
    need(held_after>=54 and all(v["positions"][str(left)]["feet"][2]>=1.68 for v in trace),
         "blocked actor entered zone or no post-release evidence window")
    for key,cp in players.items():
        objs=of(cp,"objective");hud=[q["text"] for q in of(cp,"hud")]
        need(objs and all(s["data"]["winner"]==s["data"]["hold_ticks"]==s["data"]["score_team1"]==s["data"]["score_team2"]==0 for s in objs) and
             not of(cp,"reset_visible") and any("Score 0 : 0" in s for s in hud) and not any("captured" in s for s in hud),"client saw fabricated capture/reset")
    need(any(s["phase"]=="ENDED" and not s["ids"] for s in of(players[right],"session")),"remaining client did not receive terminal roster")
    return {"left_encounter_grounded_contact_ticks_at_least":contacts[-1]["count"],"last_contact_z_m":contacts[-1]["feet"][2],
            "server_ticks_after_actual_release_before_teardown":held_after,"both_clients_zero_score_and_no_reset":True,"only_remaining_client_received_normal_terminal_after_peer_left":True}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--leave",type=Path,required=True);p.add_argument("--blocked",type=Path,required=True);a=p.parse_args()
    r={k:json.loads(f.read_text()) for k,f in (("leave",a.leave),("blocked",a.blocked))}
    print(json.dumps({"intermission":review_leave(r["leave"]),"collision_control":review_block(r["blocked"]),
                      "native_report_hashes":{k:hashlib.sha256(f.read_bytes()).hexdigest() for k,f in (("leave",a.leave),("blocked",a.blocked))},
                      "limits":"Same source factory and default scene; no packaged, human, rendered-pixels, 20-seat, WAN or planner claim."},indent=2,sort_keys=True))
