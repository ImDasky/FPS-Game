#!/usr/bin/env python3
"""Independent record comparisons for the already-exported G35 productive and diagnostic packs."""
import argparse,hashlib,json,math
from pathlib import Path
def need(p,message):
    if not p:raise ValueError(message)
def many(rs,event):return [r for r in rs if r["event"]==event]
def one(rs,event):
    q=many(rs,event);need(len(q)==1,"expected one "+event);return q[0]
def round_only(q,i):return [e for e in q if e["round_id"]==i]
MAIN="res://receiving/relay_game.tscn"
def audit(r):
    f=r["missing_sidecar_control"]
    need(f["detected"] and f["exit_status"]!=0,"bare ELF masqueraded as app")
    neg=r["debug_pack_rejected_by_production_inventory"]
    need(neg["code"]==1 and neg["driver_present"] and neg["autoload_keys"]==["autoload/RelayNativeDriver"],"inventory accepts diagnostics")
    summary={}
    for mode in ("production","diagnostic"):
        case=r["cases"][mode]
        v=case["native_inventory"]; rt=case["runtime"]
        need(v["code"]==0 and v["main_scene_present"] and v["world_scene_present"] and v["authority_motion_present"] and v["default_main_setting_present"] and not v["override_present"],"missing runtime or unexpected override")
        expected_diag=mode=="diagnostic"
        need(v["driver_present"]==expected_diag and v["autoload_keys"]==(["autoload/RelayNativeDriver"] if expected_diag else []),"diagnostic in wrong build")
        ident=case["process_identity"]
        host,*c=rt["events"]
        ports=[]
        for proc,udp,command,ev in zip(ident,rt["udp"],rt["commands"],rt["events"],strict=True):
            b=one(ev,"bound")
            need(proc["pid"]==udp["pid"] and proc["observed_proc_exe"]==command[0] and
                 proc["observed_cmdline"]==command and command[1:3]==["--headless","--"],"not actual independent release processes")
            need(b["main"]==b["configured_main"]==MAIN and udp["bindings"]==[["127.0.0.1",b["port"]]],"changed source scene or kernel bind")
            ports.append(b["port"])
        need(len(set(ports))==3,"loopback aliases")
        ids=sorted(one(q,"connected")["id"] for q in c)
        need(len(set(ids))==2 and ids[0]>1,"not two independently connected roles")
        for q in c:
            me=one(q,"connected")["id"]
            o=ids[1-ids.index(me)]
            for p in many(q,"view_bound"):
                need(p["local_id"]==me and p["remote_id"]==o and p["camera"].endswith(f"/PeerView_{me}/LocalView/FirstPersonCamera"),"actual owner swapped")
            need(all(p["id"]==me and p["remote_id"]==o and p["camera_matches_root"] and p["remote_visible"] and
                 math.dist(p["eye"],[p["self"][0],p["self"][1]+1.55,p["self"][2]])<.001 for p in many(q,"client_poses")),"own release camera did not track")
        digest={item["name"]:item["sha256"] for item in rt["artifacts"]}
        if mode=="production":
            need(rt["clean_application_exits"] is None and not many(host,"award") and not many(host,"authority_axes") and
                 "test_native_inputs" not in rt,"normal idle bootstrap conflated with gameplay or natural shutdown")
            need(all([a["new_round_id"] for a in many(q,"round_open")]==[1] and len(many(q,"view_bound"))==1 and
                     any(s["phase"]=="ACTIVE" and s["ids"]==ids for s in many(q,"session")) and many(q,"client_poses") for q in c),
                "both normal clients missing actual default view")
            body=many(host,"authority_poses")
            need(len(body)>=1 and all(p["grounded"] for p in body[0]["positions"].values()) and [x["id"] for x in many(host,"spawn")]==ids,"normal authority not grounded")
            summary[mode]={"artifacts":digest,"headless_active_roles":3,"host_grounded_distinct_starts":2,"normal_camera_ownership":True,
                           "test_autoload_count":0,"natural_exit_not_claimed":True,"round_play_unverified_in_production_pack":True}
        else:
            need(rt["clean_application_exits"]==[0,0,0] and len(many(host,"award"))==2,"test export did not complete actual rounds")
            scores=[]
            for i in [1,2]:
                h=round_only(host,i);views=[round_only(q,i) for q in c]
                a=one(h,"award");score=a["data"];uid=ids[i-1];w=3-i
                o=[q["data"] for q in many(h,"objective")]
                need([f["objective_phase"] for f in o]==["neutral","holding","captured","captured"] and
                     o[0]["hold_ticks"]==o[0]["score_team1"]==o[0]["score_team2"]==0 and o[1]["hold_ticks"]==1 and
                     score==o[2] and score["winner"]==w and score["hold_ticks"]==60 and score["server_tick"]-o[1]["server_tick"]==59 and
                     o[-1]["session_phase"]=="ended" and o[-1]["teams"]==[],"fresh scoring or teardown invalid")
                actor=a["positions"][str(uid)]
                need(actor["grounded"] and abs(actor["feet"][0])<.651 and abs(actor["feet"][2]+3.1)<.551,"winner lacks grounded body in actual zone")
                movements=[v["positions"][str(uid)]["feet"][2] for v in many(h,"authority_poses") if v["tick"]<score["server_tick"]]
                need(len(movements)>20 and movements[0]>=8.9 and min(movements)<-2.6 and all(abs(a-b)<=.45 for a,b in zip(movements,movements[1:])),"missing continuous packaged approach")
                echo=many(h,"score_receipt")
                need(sorted(q["id"] for q in echo)==ids and all(q["data"]==score for q in echo),"score not matched by both client receipts")
                before=one(h,"reset_applied")["data"];after=one(h,"reset_confirmed")["data"]
                need(all(after[k]==v for k,v in before.items()) and after["receipt_ids"]==ids and after["normal_movement_steps"]==0,"active reset synchronization invalid")
                for q in views:
                    need([s["data"] for s in many(q,"objective")]==o and one(q,"reset_visible")["data"]["frame"]==after["frame"] and
                         one(q,"reset_visible")["camera_owned"] and one(q,"reset_visible")["held_inputs"]==0 and
                         [x["ids"] for x in many(q,"session") if x["phase"]=="ENDED"]==[[]],"packaged client results not synchronized")
                scores.append({"round_id":i,"winner":w,"win_tick":score["server_tick"],"reset_frame":after["frame"],
                               "result_and_reset_receipts":[len(echo),len(after["receipt_ids"])]})
            h2=round_only(host,2)
            delayed=one(h2,"old_round_result_ignored")
            need(len(many(h2,"old_epoch_discarded"))==2 and delayed["submitted_round"]==1 and delayed["expected_round"]==2 and
                 delayed["live_capture_waiting"] and not many(host,"intermission_cancelled"),"old input/result or normal both-stay regression")
            need(all([x["new_round_id"] for x in many(q,"round_open")]==[1,2] for q in rt["events"]),"unexpected third round/reconnect")
            summary[mode]={"artifacts":digest,"separate_pack_with_test_driver":True,"loopback_only":True,
                           "both_clean_scored_rounds":scores,"old_round_input_and_result_rejected":True,"all_native_exits":[0,0,0]}
    return {"manifest_sha256":r["source_manifest_sha256"],"exact_approved_g33_report_sha256":r["g33_approved_evidence_sha256"],
            "independent_same_export_byte_replay":True,"independent_clean_rebuild":False,"metrics":summary,
            "no_sidecar_control_expected_failure":True,"driver_exclusion_mechanically_verified":True,
            "actual_display_human_gameplay_or_20_player_claim":False}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("report",type=Path);a=ap.parse_args();r=json.loads(a.report.read_text())
    print(json.dumps(audit(r),indent=2,sort_keys=True))
