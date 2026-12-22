#!/usr/bin/env python3
"""Independent G44 normal rounds audit: compare opposite ENet ready orders on exact source pins."""
from __future__ import annotations
import argparse,copy,hashlib,json,math
from pathlib import Path
PIN="4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0"
BASE="f26b6b9681a9996dcc53e6bdb320de08df7e03d5"
MAIN="res://receiving/relay_game.tscn"
LEDGER="24021458144ff07423349c6819b4d225f333b6fd9478c5d146b898a163bea1ba"

class Fails(ValueError):pass
def need(p,why):
    if not p:raise Fails(why)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def of(xs,k):return [q for q in xs if q["event"]==k]
def one(xs,k):n=of(xs,k);need(len(n)==1,"missing or duplicate "+k);return n[0]
def near(x,y):return len(x)==len(y)==3 and math.dist(x,y)<.002
def phase(ls,r):return [d for d in ls if d.get("round_id")==r]
def index(ls,k):
    out={x[k]:x for x in ls};need(len(out)==len(ls),"duplicate "+k);return out
def ready_rows(ledger):
    rs=ledger["seats"];teams={x["peer_id"]:x["team"] for x in rs}
    need(ledger["size"]==len(rs)==len(teams) and ledger["limit"]==2 and ledger["teams"]==[sum(t==i for t in teams.values()) for i in (1,2)],"malformed two-seat ledger")
    return teams
def prod_delta(baseline,stage):
    orig={q.relative_to(baseline).as_posix():sha(q) for q in baseline.rglob("*") if q.is_file()}
    cand={q.relative_to(stage).as_posix():sha(q) for q in stage.rglob("*") if q.is_file()}
    add=set(cand)-set(orig);changes={k for k in orig if cand.get(k)!=orig[k]}
    need(len(orig)==16 and len(cand)==18 and add=={"lobby/admission_ledger.gd","authority_prep/relay_seat_handoff.gd"} and
         changes=={"authority_prep/relay_round_link.gd","receiving/relay_game.gd"},"unexpected production change beyond lobby wiring")
    need(cand["lobby/admission_ledger.gd"]==LEDGER,"G38 ledger changed")
    return {"baseline_count":len(orig),"candidate_count":len(cand),"added":sorted(add),"changed":sorted(changes),"unchanged_on_baseline":[k for k in sorted(orig) if k not in changes]}
def sources(stage,manifest):
    d=json.loads(manifest.read_text());files={q["path"]:q["sha256"] for q in d["files"]}
    need(sha(manifest)==PIN and len(files)==len(d["files"])==18 and d["default_scene"]==MAIN and
         all(sha(stage/q)==v for q,v in files.items()),"unstable source manifest")
    return files
def audit(r,expected_order):
    need(r["manifest_sha256"]==PIN and r["exit_codes"]==[0,0,0],"native role crash or wrong game")
    host,*clients=r["records"];binds=r["actual_binds"]
    ports=set()
    need(len(binds)==len(r["invocations"])==len(r["records"])==3,"require two separate local clients")
    for role,tr,b,c in zip(("authority","client","client"),r["records"],binds,r["invocations"]):
        p=one(tr,"bound");args=c[1:c.index("--")]
        need(p["role"]==b["role"]==role and p["main"]==p["configured_main"]==MAIN and
             set(args)=={"--headless","--path","<clean-stage>"} and b["bindings"]==[["127.0.0.1",p["port"]]],"source default or private socket changed")
        ports.add(p["port"])
    need(len(ports)==3 and len({b["pid"] for b in binds})==3,"not distinct ENet sockets/clients")
    client_lookup={one(q,"connected")["id"]:q for q in clients}
    ids=sorted(client_lookup)
    admissions=of(host,"lobby_admitted")
    chosen=ids if expected_order=="lower-first" else ids[::-1]
    need(len(ids)==2 and [q["id"] for q in admissions]==chosen and [q["team"] for q in admissions]==[1,2] and
         [q["ledger"]["revision"] for q in admissions]==[1,2] and ready_rows(admissions[0]["ledger"])=={chosen[0]:1},
         "actual native Ready order did not drive admission")
    accepted={chosen[0]:1,chosen[1]:2};ledger=admissions[-1]["ledger"];need(ready_rows(ledger)==accepted,"malformed initial acceptance")
    need(all([z["new_round_id"] for z in of(q,"round_open")]==[1,2] for q in [host,*clients]),"real sessions did not both survive two rounds")
    result=[]
    for rid in (1,2):
        h=phase(host,rid)
        preps=one(h,"round_prepared")
        guards=of(h,"seat_ready");need(sorted(t["id"] for t in guards)==ids and all(t["actor_count"]==0 for t in guards) and
                                      preps["lobby_revision"]==2 and preps["teams_by_slot"]==[accepted[i] for i in ids],"wrong ready-before-spawn or objective side mapping")
        spawns=of(h,"spawn")
        view=[x for x in of(h,"session") if x["phase"]=="ACTIVE"]
        need(len(view)==1 and [x["id"] for x in spawns]==ids and view[0]["ids"]==ids and view[0]["lobby"]==ledger,"actual play roster differs from ledger")
        sa=view[0]["seats"]
        need(len(sa)==2 and all(h.index(p)>max(h.index(k) for k in guards) for p in spawns),"spawn before both ordinary Ready receipts")
        feet={}
        for slot,(p,q) in enumerate(zip(spawns,sa,strict=True)):
            i=ids[slot];t=accepted[i];pos=[.6 if t==1 else -.6,0,9]
            need(p["slot"]==q["slot"]==slot and p["team"]==q["team"]==t and p["id"]==q["peer_id"]==i and near(p["pose"],pos) and
                 near(q["spawn"],pos),"numeric slot replaced accepted physical side")
            feet[str(i)]=p["pose"]
        a=one(h,"award");score=a["data"];objs=[r["data"] for r in of(h,"objective")]
        want=3-rid
        who=next(q for q in ids if accepted[q]==want)
        other=ids[1-ids.index(who)]
        own=a["positions"][str(who)]
        need(len(objs)==4 and objs[2]==score and score["winner"]==want and score["hold_ticks"]==60 and
             score["server_tick"]-objs[1]["server_tick"]==59 and accepted=={x["peer_id"]:x["team"] for x in score["teams"]} and
             own["grounded"] and all(abs(x-y)<=t+.0001 for x,y,t in zip(own["feet"],a["zone"],(.65,.25,.55))),
             "real objective not driven by admitted owner/team")
        positions=[x for x in of(h,"authority_poses") if x["tick"]<score["server_tick"]]
        zs=[q["positions"][str(who)]["feet"][2] for q in positions]
        need(len(zs)>25 and zs[0]==9 and min(zs)<-2.60 and all(0<=x-y+.0002 and abs(x-y)<.45 for x,y in zip(zs,zs[1:])),
             "physical continuous movement through actual receiving route missing")
        score_acks=index(of(h,"score_receipt"),"id")
        need(sorted(score_acks)==ids and all(x["data"]==score for x in score_acks.values()),"substituted scoring ACK")
        initial=one(h,"reset_applied")["data"];acked=one(h,"reset_confirmed")["data"]
        need(acked["receipt_ids"]==ids and all(acked[k]==v for k,v in initial.items()) and acked["poses"]==feet and acked["normal_movement_steps"]==0,
             "checkpoint uses numeric slot or unaccepted order")
        for i,c in client_lookup.items():
            q=phase(c,rid);rep=one(q,"view_bound");o_id=ids[1-ids.index(i)]
            active=[z for z in of(q,"session") if z["phase"]=="ACTIVE"]
            need(len(active)==1 and active[0]["seats"]==sa and active[0]["lobby"]==ledger,"replicas read different authority roster")
            need(rep["local_id"]==i and rep["remote_id"]==o_id and rep["local_team"]==accepted[i] and rep["remote_team"]==accepted[o_id] and
                 rep["camera"].endswith(f"/PeerView_{i}/LocalView/FirstPersonCamera") and rep["replica_feet"]==feet and
                 (rep["remote_style"],rep["remote_meshes"])==(("teal",8) if accepted[o_id]==1 else ("coral",7)),"admitted ownership/style lost in replica")
            need(any(qo["remote_in_view"] and qo["mouse_events"]>0 for qo in of(q,"client_poses")),"native camera did not frame remote geometry")
            history=[x["text"] for x in of(q,"hud")]
            label=f"Round {rid}  |  Team {accepted[i]}  |  Score "
            need(any(z.startswith(label+"0 : 0") for z in history) and
                 any(z.startswith(label+("0 : 1" if want==2 else "1 : 0")) and f"Team {want} captured Relay." in z for z in history),
                 "actual participant HUD did not follow admission and winner")
            p=one(q,"reset_visible")
            need([x["data"] for x in of(q,"objective")]==objs and p["id"]==i and p["camera_owned"] and p["held_inputs"]==0 and
                 p["data"]["poses"]==feet and p["data"]["frame"]==acked["frame"] and p["data"]["local_epoch"]==acked["epochs"][str(i)] and
                 [s["seats"] for s in of(q,"session") if s["phase"]=="ENDED"]==[[]],"receiving objective/reset or terminal roster stale")
        need(sorted(s["id"] for s in of(h,"removed"))==ids,"old owning body still in round")
        result.append({"round_id":rid,"physical_owner_team":want,"peer_id":who,"capture_tick":score["server_tick"],"round_end_restore_frame":acked["frame"],
                       "native_hud_owner_matches":2,"accepted_score_receipts":len(score_acks),"accepted_checkpoint_receipts":len(acked["receipt_ids"])})
    leaves=of(host,"lobby_released")
    need(len(leaves)==2 and sorted(q["id"] for q in leaves)==ids and [q["ledger"]["revision"] for q in leaves]==[3,4] and
         ready_rows(leaves[0]["ledger"])=={leaves[1]["id"]:accepted[leaves[1]["id"]]} and not ready_rows(leaves[1]["ledger"]),
         "true retained lobby was not emptied")
    need(len(of(host,"old_epoch_discarded"))==3 and one(host,"old_round_result_ignored")["id"]==chosen[1] and not of(host,"intermission_cancelled"),
         "normal two-round lifecycle regression")
    return {"forced_native_ready_order":expected_order,"teams_by_sorted_identity":[accepted[i] for i in ids],"original_ready_ids":chosen,
            "lobby_revisions":[1,2,3,4],"full_rounds":result,"actual_ready_guard_both_rounds":True,"lobby_teardown":True}
def guard(r,order):
    fake=copy.deepcopy(r);client=fake["records"][1]
    b=of(client,"view_bound")[0];b["remote_team"]=3-b["remote_team"]
    try:audit(fake,order)
    except Fails as e:
        need(str(e)=="admitted ownership/style lost in replica","unexpected independent negative")
        return str(e)
    raise AssertionError("wrong perspective team accepted")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--lower",type=Path,required=True);p.add_argument("--higher",type=Path,required=True)
    p.add_argument("--project",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--baseline",type=Path,required=True)
    a=p.parse_args();sources(a.project,a.manifest)
    lower=json.loads(a.lower.read_text());higher=json.loads(a.higher.read_text())
    lr=audit(lower,"lower-first");hr=audit(higher,"higher-first")
    report={"manifest":PIN,"base_branch_revision":BASE,"production_delta":prod_delta(a.baseline,a.project),"lower_ready":lr,"higher_ready":hr,
            "offline_wrong_replica_team":guard(lower,"lower-first"),"native_record_hashes":[sha(a.lower),sha(a.higher)],
            "coverage":"Headless same Godot source scene with ordinary ENet ready, 2 clients. No package, external networking, 20-player, actual pixels/human or planner acceptance."}
    print(json.dumps(report,indent=2,sort_keys=True))
