"""Independent, read-only audit of the default Relay receiver. Godot's native trace is the primary evidence."""
import argparse, copy, hashlib, json
from pathlib import Path
MAIN="res://receiving/relay_game.tscn"
def need(ok,why):
    if not ok: raise ValueError(why)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def many(rs,n): return [r for r in rs if r["event"]==n]
def only(rs,n):
    ss=many(rs,n);need(len(ss)==1,"event count for "+n);return ss[0]
def near(a,b,tol=.0002):
    return len(a)==len(b)==3 and max(abs(x-y) for x,y in zip(a,b))<=tol
def indexed(records,label):
    table={r[label]:r for r in records};need(len(table)==len(records),"duplicate "+label);return table
def check_source(files,manifest):
    j=json.loads(manifest.read_text())
    declared={x["path"]:x["sha256"] for x in j["files"]}
    need(len(declared)==len(j["files"])==18 and j["default_scene"]==MAIN,"manifest is not exact receiving project")
    for f,v in declared.items():
        p=(files/f).resolve()
        need(p.is_relative_to(files.resolve()) and p.is_file() and sha(p)==v,"source differs: "+f)
    return declared
def audit(r,project,manifest,arm="normal"):
    declared=check_source(project,manifest)
    need(sha(manifest)==r["manifest_sha256"],"evidence/manifest mismatch")
    need(r["exit_codes"]==[0,0,0] and len(r["actual_binds"])==3,"expected three clean source processes")
    host,*clients=r["records"]
    need(len(clients)==2 and len(r["invocations"])==3,"expected one authority and two clients")
    roles=["authority","client","client"]; ports=[]
    for i,(proc,ev,invoke) in enumerate(zip(r["actual_binds"],r["records"],r["invocations"],strict=True)):
        b=only(ev,"bound")
        need(proc["role"]==b["role"]==roles[i] and proc["bindings"]==[["127.0.0.1",b["port"]]],"wrong runtime socket bind")
        ports.append(b["port"])
        need(b["main"]==b["configured_main"]==MAIN and all(x["role"]==roles[i] for x in ev),"not the actual configured project main")
        sep=invoke.index("--")
        need("--headless" in invoke[1:sep] and not any(x in invoke[1:sep] for x in ("--script","-s","--main-pack","--editor")) and
             set(invoke[1:sep])=={"--path","<clean-stage>","--headless"},"not a default source launch")
    need(len(set(ports))==3 and len(set(p["pid"] for p in r["actual_binds"]))==3,"socket or process reused")
    participants=indexed([only(c,"connected") for c in clients],"id")
    ids=sorted(participants)
    need(len(ids)==2 and ids[0]>1,"distinct real peer IDs required")
    admitted=indexed(many(host,"lobby_admitted"),"team")
    need(sorted(admitted)==[1,2] and [admitted[1]["id"],admitted[2]["id"]]==ids,
         "blocked control did not exercise inverted accepted teams")
    left,right=admitted[2]["id"],admitted[1]["id"]
    spawn=indexed(many(host,"spawn"),"id")
    need(sorted(spawn)==ids and [spawn[k]["slot"] for k in ids]==[0,1] and
         [spawn[k]["team"] for k in ids]==[1,2] and near(spawn[left]["pose"],[-.6,0,9]) and near(spawn[right]["pose"],[.6,0,9]),
         "wrong admitted side, authority body or source marker")
    host_active=next(x for x in many(host,"session") if x["phase"]=="ACTIVE")
    need(all(next(x for x in many(c,"session") if x["phase"]=="ACTIVE")["seats"]==host_active["seats"] for c in clients),
         "clients disagreed with actual accepted roster")
    need(near(only(host,"ready")["objective"],[0,0,-3.1]),"wrong objective marker")
    need(all(e["phase"]=="ACTIVE" and e["ids"]==ids for ev in r["records"] for e in [next(x for x in many(ev,"session") if x["phase"]=="ACTIVE")]),"disjoint session")
    received={only(c,"connected")["id"]:(c,q) for c,q in zip(clients,r["diagnostic_inputs"],strict=True)}
    sight={}
    for me,(c,q) in received.items():
        other=ids[1-ids.index(me)]
        vb=only(c,"view_bound")
        need(vb["local_id"]==me and vb["remote_id"]==other and vb["eye_m"]==1.55 and
             vb["camera"].endswith(f"/PeerView_{me}/LocalView/FirstPersonCamera"),"wrong camera owner")
        need(vb["remote_style"]==("coral" if other==left else "teal") and vb["remote_meshes"]==(7 if other==left else 8),"nonunique remote")
        ps=many(c,"client_poses")
        need(len(ps)>8 and all(x["camera_matches_root"] and x["remote_visible"] and x["id"]==me and x["remote_id"]==other and
              near(x["eye"],[x["self"][0],x["self"][1]+1.55,x["self"][2]]) for x in ps),"wrong native view hierarchy")
        need(any(x["remote_in_view"] and x["mouse_events"]>=1 for x in ps),"no native observation of other avatar")
        key=[a for v in many(q,"native_actions") for a in v["actions"] if a["type"]=="key"]
        expected="W" if me==left else "D"
        need([(x["key"],x["down"]) for x in key]==[(expected,True),(expected,False)],"normal native input did not arrive")
        need(max(x["key_events"] for x in ps)>=2,"missing native input handler receipt")
        sight[str(me)]={"own_eye":True,"remote":other,"native_mouse_and_keys":True,"hud_messages":[a["text"] for a in many(c,"hud")]}
    axes=many(host,"authority_axes")
    need(len(axes)==4 and [a["id"] for a in axes]==[right,right,left,left] and
         [a["axes"] for a in axes]==[[1,0],[0,0],[0,1],[0,0]] and all(a["tick"]<b["tick"] for a,b in zip(axes,axes[1:])),"sender-axis ownership")
    bodies=many(host,"authority_poses")
    need(len(bodies)>24 and all(sorted(int(k) for k in b["positions"])==ids for b in bodies),"authority pose trace missing")
    mid=[b for b in bodies if axes[1]["tick"]+8<=b["tick"]<=axes[2]["tick"]]
    need(mid and abs(mid[-1]["positions"][str(right)]["feet"][0]-.6)>.5 and
         all(near(b["positions"][str(left)]["feet"],spawn[left]["pose"]) for b in bodies if b["tick"]<=axes[2]["tick"]),"D moved wrong owner")
    after_w=[b for b in bodies if axes[2]["tick"]<b["tick"]<=axes[3]["tick"]]
    need(len(after_w)>12 and all(near(b["positions"][str(right)]["feet"],mid[-1]["positions"][str(right)]["feet"]) and
          b["positions"][str(left)]["grounded"] for b in after_w),"W moved idle peer or left the authored floor")
    zz=[b["positions"][str(left)]["feet"][2] for b in after_w]
    need(zz[-1]<8 and all(b<=a+.0002 for a,b in zip(zz,zz[1:])),"not an actual continuous forward walk")
    end=[x["data"] for x in many(host,"objective") if x["data"]["session_phase"]=="ended"]
    need(len(end)==1 and end[0]["teams"]==[] and end[0]["team1_present"]==end[0]["team2_present"]==0,"terminal roster/occupancy still active")
    need(sorted(x["id"] for x in many(host,"removed"))==ids and only(host,"exit")["code"]==0,"terminal bodies or host not released")
    report={"default_scene":MAIN,"manifest_file_count":len(declared),"binding_audit":ports,
            "matching_native_views":len(sight),"move_owner_sequence":["right:D","left:W"],"route_start_end_z_m":[zz[0],zz[-1]],
            "normal_terminal_authority_ids":end[0]["teams"]}
    if arm=="blocked":
        need(not many(host,"award") and not many(host,"score_receipt") and not many(host,"reset_applied") and not many(host,"reset_confirmed"),"blocked path still scores/checkpoints")
        contacts=many(r["block_contacts"],"contact")
        need(len(contacts)>=4 and contacts[-1]["count"]>=120 and all(x["grounded"] and x["id"]==left and 1.68<x["feet"][2]<1.73 for x in contacts),"missing authoritative native contact with control")
        need(1.68<=zz[-1]<=1.73 and min(zz)>1.68 and [x["data"]["objective_phase"] for x in many(host,"objective")]==["neutral","neutral"],"blocked body entered/held the actual objective")
        for c,q in received.values():
            packets=[x["data"] for x in many(c,"objective")]
            need(packets and all(x["hold_ticks"]==x["winner"]==x["score_team1"]==x["score_team2"]==0 for x in packets) and not many(c,"reset_visible"),"one client saw blocked capture/reset")
            need(any("Score 0 : 0" in x["text"] for x in many(c,"hud")) and not any("captured" in x["text"] or "holding the zone" in x["text"] for x in many(c,"hud")),"blocked HUD claimed capture")
        need(any(any(x["phase"]=="ENDED" and not x["ids"] for x in many(c,"session")) for c in clients),"remaining client did not receive real teardown")
        report.update({"contact_count_at_least":contacts[-1]["count"],"authority_stopped_z_m":zz[-1],"scoring_notifications":0,
                       "left_quit_after_observation":True,"remaining_peer_terminal_empty":True})
        return report
    award=only(host,"award")
    obj=[x["data"] for x in many(host,"objective")]
    need(len(obj)==4 and [x["objective_phase"] for x in obj]==["neutral","holding","captured","captured"],"unexpected objective phases")
    score=award["data"]; opening=obj[1]
    need(zz[-1]<-2.70 and score==obj[2] and score["server_tick"]-opening["server_tick"]==59 and score["hold_ticks"]==60,"not 60 native exclusive ticks on the correct route")
    need(score["teams"]==[{"peer_id":right,"team":1},{"peer_id":left,"team":2}] and
         score["winner"]==score["holding_team"]==2 and score["score_team1"]==0 and score["score_team2"]==1,"wrong captured team")
    scored_pose=award["positions"][str(left)]
    need(scored_pose["grounded"] and all(abs(p-t)<=a+.0001 for p,t,a in zip(scored_pose["feet"],award["zone"],(.65,.25,.55))),"awarded without grounded authoritative body in zone")
    echo=indexed(many(host,"score_receipt"),"id")
    need(sorted(echo)==ids and all(e["data"]==score for e in echo.values()),"client changed or failed to acknowledge result")
    a=only(host,"reset_applied");b=only(host,"reset_confirmed");reset=b["data"]
    need(all(a["data"][k]==reset[k] for k in ("round_id","reset_id","frame","previous_epochs","epochs","poses","ids","normal_movement_steps")) and
         reset["ids"]==reset["receipt_ids"]==ids and reset["normal_movement_steps"]==0 and
         score["server_tick"]<a["tick"]<=b["tick"],"reset receipts not identical or occurred too early")
    need(all(a["data"]["previous_epochs"][str(i)]<reset["epochs"][str(i)] for i in ids),"epochs did not advance")
    for rid in ids:
        k=str(rid);p=spawn[rid]["pose"]
        need(near(reset["poses"][k],p) and all(near(x["positions"][k]["feet"],p) and near(x["positions"][k]["velocity"],[0,0,0]) for x in (a,b)),"reset teleport/velocity mismatch")
    stale=only(host,"old_epoch_discarded")
    need(stale["id"]==left and stale["previous"]==reset["previous_epochs"][str(left)] and stale["current"]==reset["epochs"][str(left)] and
         host.index(a)<host.index(stale)<host.index(b),"old input not rejected between reset and acknowledgement")
    for rid,(c,q) in received.items():
        x=only(c,"reset_visible")
        need(x["id"]==rid and x["camera_owned"] and x["held_inputs"]==0 and x["data"]["poses"]==reset["poses"] and
             x["data"]["frame"]==reset["frame"] and x["data"]["reset_id"]==reset["reset_id"] and
             near(x["camera"],[reset["poses"][str(rid)][0],1.55,9]),"one client missed or misapplied exact checkpoint")
        need([z["data"] for z in many(c,"objective")]==obj and [z["ids"] for z in many(c,"session") if z["phase"]=="ENDED"]==[[]],"client terminal result/roster differs")
        need(any("Score 0 : 1" in l and "Team 2 captured Relay" in l for l in sight[str(rid)]["hud_messages"]),"missing actual winner HUD text")
        if rid==left:
            before=only(q,"hold_one_sample");rel=only(q,"old_intent_released")
            need(before["epoch"]==rel["old"]==stale["previous"] and rel["new"]==stale["current"] and rel["status"]==0,"stale diagnostic did not use genuine old held intent")
    report.update({"one_award":True,"exclusive_holding_ticks":60,"authority_zone_award_position":scored_pose["feet"],"score_echo_count":2,
                   "checkpoint_echo_count":2,"both_hud_winner_agree":True,"both_terminal_empty":True,"old_epoch_rejected":True})
    return report
def offline_control(r,root,manifest):
    fake=copy.deepcopy(r)
    q=next(x for x in fake["records"][0] if x["event"]=="reset_confirmed")
    q["data"]["frame"]+=1
    try:audit(fake,root,manifest)
    except ValueError as e:
        if str(e)!="reset receipts not identical or occurred too early":raise
        return str(e)
    raise AssertionError("wrong reset-frame receipt incorrectly accepted")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--report",type=Path,required=True);p.add_argument("--project",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True);p.add_argument("--arm",choices=["normal","blocked"],default="normal")
    a=p.parse_args();r=json.loads(a.report.read_text());out={"native_audit":audit(r,a.project,a.manifest,a.arm)}
    if a.arm=="normal":out["deliberately_wrong_reset_frame"]=offline_control(r,a.project,a.manifest)
    print(json.dumps(out,sort_keys=True,indent=2))
