#!/usr/bin/env python3
"""Independently compare actual native G29 two-round evidence from one persistent localhost session."""
import argparse,copy,hashlib,json,math
from pathlib import Path
DEFAULT="res://receiving/relay_game.tscn"
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def need(condition,label):
    if not condition:raise ValueError(label)
def records(rows,event):
    return [x for x in rows if x["event"]==event]
def one(rows,event):
    ss=records(rows,event);need(len(ss)==1,"unique "+event);return ss[0]
def meters(a,b):
    need(len(a)==len(b)==3,"position dimension")
    return math.dist(a,b)
def source(game,manifest):
    j=json.loads(manifest.read_text())
    listed={f["path"]:f["sha256"] for f in j["files"]}
    need(j["task"]=="G29" and j["default_scene"]==DEFAULT and len(listed)==len(j["files"]) and
         "authority_prep/relay_round_link.gd" in listed and "authority/relay_round_objective_wire.gd" in listed,"invalid two-round manifest")
    for f,d in listed.items():
        q=(game/f).resolve()
        need(q.is_relative_to(game.resolve()) and q.is_file() and sha(q)==d,"unexpected candidate file "+f)
    return listed
def phase(ev,n):return [q for q in ev if q.get("round_id")==n]
def objective(row):return [x["data"] for x in records(row,"objective")]
def audit(j,game,manifest):
    files=source(game,manifest)
    need(j["manifest_sha256"]==sha(manifest),"runtime manifest differs")
    need(j["exit_codes"]==[0,0,0] and len(j["records"])==len(j["actual_binds"])==len(j["invocations"])==3,"not a three-process session")
    h,*clients=j["records"]
    ports=[];pids=[]
    for role,r,b,cmd in zip(("authority","client","client"),j["records"],j["actual_binds"],j["invocations"]):
        bound=one(r,"bound")
        need(bound["role"]==b["role"]==role and bound["main"]==bound["configured_main"]==DEFAULT and bound["host"]=="127.0.0.1","wrong launcher or network role")
        ix=cmd.index("--")
        need(set(cmd[1:ix])=={"--path","<clean-stage>","--headless"},"scene/script override")
        need(b["bindings"]==[["127.0.0.1",bound["port"]]],"kernel binds do not match claimed loopback")
        ports.append(bound["port"]);pids.append(b["pid"])
    need(len(set(ports))==len(set(pids))==3,"not distinct kernel sockets/processes")
    id2client={one(c,"connected")["id"]:c for c in clients};ids=sorted(id2client)
    need(len(ids)==2 and ids[0]>1,"wrong distinct IDs")
    need(all([x["new_round_id"] for x in records(r,"round_open")]==[1,2] for r in j["records"]),"must be exactly two rounds on each unchanged connection")
    freshly=[(a["next_round_id"],a["fresh_session"],a["fresh_scorer"]) for a in records(h,"round_prepared")]
    need(freshly==[(1,"RelaySession1","RelayObjectiveAuthority1"),(2,"RelaySession2","RelayObjectiveAuthority2")],"not newly mounted per-round authority")
    start_at={str(ids[0]):[-.6,0,9],str(ids[1]):[.6,0,9]}
    contexts={}
    for round_id in (1,2):
        hp=phase(h,round_id);a=objective(hp)
        need([o["objective_phase"] for o in a]==["neutral","holding","captured","captured"] and
             [o["session_phase"] for o in a]==["active","active","active","ended"] and
             all(o["round_id"]==round_id for o in a),"wrong local objective timeline")
        neutral,hold,score,end=a
        slot=round_id-1; scorer=ids[slot]; idle=ids[1-slot];skey=str(scorer);ikey=str(idle); wins=3-round_id
        need([neutral[k] for k in ("winner","score_team1","score_team2","hold_ticks","team1_present","team2_present")]==[0]*6,"stale objective state")
        need(hold["hold_ticks"]==1 and hold["holding_team"]==score["winner"]==wins and score["hold_ticks"]==60 and
             score["server_tick"]-hold["server_tick"]==59 and score["teams"]==[{"peer_id":ids[0],"team":2},{"peer_id":ids[1],"team":1}],
             "misattributed winner or incomplete hold")
        need(score["score_team1"]==int(wins==1) and score["score_team2"]==int(wins==2),"score count mismatch")
        need(end["winner"]==wins and end["server_tick"]==score["server_tick"] and end["teams"]==[] and
             end["team1_present"]==end["team2_present"]==0,"stale terminal roster")
        start=records(hp,"spawn")
        need([s["id"] for s in start]==ids and all(s["slot"]==ids.index(s["id"]) and meters(s["pose"],start_at[str(s["id"])])<.0002 for s in start),"fresh seat assignment moved")
        need(sorted(z["id"] for z in records(hp,"removed"))==ids,"body ghost at terminal")
        award=one(hp,"award");af=award["positions"][skey];goal=award["zone"]
        need(award["data"]==score and meters(goal,[0,0,-3.1])<.0002 and af["grounded"] and all(abs(p-g)<=cap+.0001 for p,g,cap in zip(af["feet"],goal,(.65,.25,.55))),"scored without owning grounded body in zone")
        axes=records(hp,"authority_axes")
        route=[q for q in records(hp,"authority_poses") if q["tick"]<=score["server_tick"]]
        expected=[(ids[1],[1,0]),(ids[1],[0,0]),(ids[0],[0,1]),(ids[0],[0,0])] if round_id==1 else [(ids[1],[-1,0]),(ids[1],[0,0]),(ids[1],[0,1]),(ids[1],[0,0])]
        need([(q["id"],q["axes"]) for q in axes]==expected and all(x["tick"]<y["tick"] for x,y in zip(axes,axes[1:])),"real owner input crossed rounds")
        need(route and all(meters(route[0]["positions"][k]["feet"],p)<.0002 for k,p in start_at.items()),"round did not start at both spawn markers")
        pre=[q["positions"][skey]["feet"] for q in route if q["tick"]<=axes[2]["tick"]]
        need(len(pre)>=2 and max(abs(v[2]-9) for v in pre)<=.0002,"W moved before accepted input")
        if round_id==2:
            need(pre[-1][0]<.45 and start_at[skey][0]-pre[-1][0]>.15,"second winner did not use right-seat detour")
        after=[q["positions"] for q in route if axes[2]["tick"]<=q["tick"]<score["server_tick"]]
        need(len(after)>=20 and all(p[skey]["grounded"] and meters(p[ikey]["feet"],after[0][ikey]["feet"])<.0002 for p in after),"real walkthrough left ground or moved idle owner")
        zs=[p[skey]["feet"][2] for p in after]
        need(zs[0]>8.5 and zs[-1]<-2.65 and all(b<=a+.0002 for a,b in zip(zs,zs[1:])) and
             all(abs(a-b)<.45 for a,b in zip(zs,zs[1:])),"movement trace not continuous into objective")
        if round_id==2:
            need(meters(after[-1][ikey]["feet"],start_at[ikey])<.0002,"W from prior owner nudged second-round other player")
        echoes=sorted(records(hp,"score_receipt"),key=lambda q:q["id"])
        need([q["id"] for q in echoes]==ids and all(q["data"]==score for q in echoes),"client score receipt old or changed")
        applied=one(hp,"reset_applied"); confirmed=one(hp,"reset_confirmed")
        origin=applied["data"]; commit=confirmed["data"]
        need(origin["round_id"]==commit["round_id"]==round_id and origin["normal_movement_steps"]==commit["normal_movement_steps"]==0 and
             commit["ids"]==commit["receipt_ids"]==ids and all(commit[k]==v for k,v in origin.items()),"pose reset/ack identity changed")
        need(score["server_tick"]<applied["tick"]<=confirmed["tick"],"checkpoint before real award")
        for key,p in start_at.items():
            need(origin["epochs"][key]>origin["previous_epochs"][key] and meters(commit["poses"][key],p)<.0002 and
                 all(meters(q["positions"][key]["feet"],p)<.0002 and meters(q["positions"][key]["velocity"],[0,0,0])<.0001 for q in (applied,confirmed)),
                 "stale velocity/position or epoch")
        old_epoch=[x for x in records(hp,"old_epoch_discarded") if hp.index(applied)<hp.index(x)<hp.index(confirmed)]
        need(len(old_epoch)==1 and old_epoch[0]["id"]==scorer and old_epoch[0]["previous"]==origin["previous_epochs"][skey] and
             old_epoch[0]["current"]==origin["epochs"][skey],"per-round actual delayed held intent not observed")
        for peer,client in id2client.items():
            cs=phase(client,round_id)
            vb=one(cs,"view_bound")
            other=ids[1-ids.index(peer)]
            need(vb["local_id"]==peer and vb["remote_id"]==other and vb["camera"].endswith(f"/PeerView_{peer}/LocalView/FirstPersonCamera") and
                 vb["remote_style"]==("coral" if other==ids[0] else "teal") and vb["remote_meshes"]==(7 if other==ids[0] else 8),"remote presentation ownership")
            cameras=records(cs,"client_poses")
            need(len(cameras)>15 and all(c["camera_matches_root"] and c["remote_visible"] and
                  meters(c["eye"],[c["self"][0],c["self"][1]+1.55,c["self"][2]])<.0002 for c in cameras) and
                 any(c["remote_in_view"] and c["mouse_events"]>0 for c in cameras),"actual first-person eye did not track")
            cr=one(cs,"reset_visible")
            need(cr["data"]["frame"]==commit["frame"] and cr["data"]["reset_id"]==commit["reset_id"] and
                 cr["data"]["local_epoch"]==commit["epochs"][str(peer)] and cr["data"]["poses"]==commit["poses"] and
                 cr["id"]==peer and cr["camera_owned"] and cr["held_inputs"]==0,"client saw wrong reset epoch or ownership")
            need(objective(cs)==a and [q["ids"] for q in records(cs,"session") if q["phase"]=="ENDED"]==[[]],"client has a different objective/terminal roster")
            hud=[q["text"] for q in records(cs,"hud")]
            need(any(v.startswith(f"Round {round_id} ") and "Score 0 : 0" in v for v in hud) and
                 any(v.startswith(f"Round {round_id} ") and f"Team {wins} captured Relay." in v and
                     ("Score 1 : 0" if wins==1 else "Score 0 : 1") in v for v in hud),"round HUD did not show fresh actual readback")
        contexts[round_id]={
          "capture_tick":score["server_tick"],"score":score,"score_team":wins,"round_owner":scorer,"settled_feet_m":af["feet"],
          "body_route_samples":len(after),"reset_confirmed_tick":confirmed["tick"],"frame":commit["frame"],"reset_id":commit["reset_id"],
          "pre_reset_epochs":origin["previous_epochs"],"post_reset_epochs":commit["epochs"],"round_open_tick":one(hp,"round_open")["server_tick"],
          "fresh_roster_removed":True,"matching_cameras":2,"result_receipts":len(echoes),"reset_receipts":len(commit["receipt_ids"])}
    before=contexts[1];after=contexts[2]
    need(before["capture_tick"]<after["capture_tick"] and before["reset_id"]<after["reset_id"] and before["frame"]<after["frame"] and
         before["reset_confirmed_tick"]<=after["round_open_tick"] and
         all(before["post_reset_epochs"][k]<v for k,v in after["pre_reset_epochs"].items()),"round generation clocks reset backwards")
    second=phase(h,2)
    epochs=[p for p in records(second,"old_epoch_discarded") if second.index(p)<second.index(records(second,"authority_axes")[0])]
    need(len(epochs)==1 and epochs[0]["id"]==ids[0] and epochs[0]["previous"]==before["pre_reset_epochs"][str(ids[0])] and
         epochs[0]["current"]==after["pre_reset_epochs"][str(ids[0])],"old input did not hit new-round boundary")
    old_score=one(second,"old_round_result_ignored")
    need(old_score["id"]==ids[0] and old_score["submitted_round"]==1 and old_score["expected_round"]==2 and old_score["live_capture_waiting"] and
         second.index(old_score)<second.index(next(e for e in records(second,"score_receipt") if e["id"]==ids[0])),"old result did not get fenced before current receipt")
    diag={one(q,"connected")["id"]:i for q,i in zip(clients,j["diagnostic_inputs"])}
    w1=one(diag[ids[0]],"round1_intent_delivered_in_round2")
    s1=one(diag[ids[0]],"round1_result_delivered_in_round2")
    need(w1["epoch"]==epochs[0]["previous"] and w1["status"]==s1["status"]==0 and s1["old_round"]==1 and s1["current_round"]==2,"delayed intended-control evidence missing")
    need(sorted(x["id"] for x in records(h,"peer_left"))==ids and one(h,"exit")["code"]==0,"client/server did not close normally")
    return {"production_manifest_files":len(files),"rounds":contexts,"same_two_loopback_peers_both_rounds":True,"round_one_intent_rejected_while_round_two_active":True,
            "round_one_result_rejected_before_actual_round_two_receipt":True,"no_third_round":True,"actual_render_export_human_or_20_seat_proof":False}
def negative(r,proj,mani):
    results={}
    for name in ("old_round_two_result","fake_camera_owner"):
        mutate=copy.deepcopy(r)
        if name=="old_round_two_result":
            host=mutate["records"][0]
            p=records(phase(host,2),"score_receipt")[0]
            p["data"]=one(phase(host,1),"award")["data"]
            err="client score receipt old or changed"
        else:
            c=phase(mutate["records"][2],2)
            rec=one(c,"view_bound")
            rec["local_id"],rec["remote_id"]=rec["remote_id"],rec["local_id"]
            err="remote presentation ownership"
        try:audit(mutate,proj,mani)
        except ValueError as e:
            need(str(e)==err,"unexpected diagnosis for "+name)
            results[name]=str(e)
        else:raise AssertionError("accepted "+name)
    return results
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--report",type=Path,required=True);p.add_argument("--project",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True)
    a=p.parse_args();r=json.loads(a.report.read_text())
    print(json.dumps({"independent":audit(r,a.project,a.manifest),"offline_invalid_evidence_controls":negative(r,a.project,a.manifest)},indent=2,sort_keys=True))
