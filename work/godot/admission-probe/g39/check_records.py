#!/usr/bin/env python3
"""Offline independent membership oracle for one G38 20-seat normal-traffic loopback wave."""
from __future__ import annotations
import argparse, copy, json
from pathlib import Path

CAP=20
class ProofFailure(ValueError):pass
def need(claim, reason):
    if not claim:raise ProofFailure(reason)
def many(rs,event):return [p for p in rs if p["event"]==event]
def only(rs,event):
    v=many(rs,event);need(len(v)==1,"wrong count of "+event);return v[0]
def peer_sets(seats):
    ids=[r["peer_id"] for r in seats]
    need(len(set(ids))==len(ids) and ids==sorted(ids),"bad roster ordering/uniqueness")
    need(all(i>1 and x["team"] in (1,2) for i,x in zip(ids,seats)),"invalid role ID or team")
    return {r["peer_id"]:r["team"] for r in seats}
def demand_snapshot(data, truth, revision):
    need(data["limit"]==CAP and data["size"]==len(truth) and data["revision"]==revision,"count/revision mismatch")
    need(peer_sets(data["seats"])==truth,"ghost seat or assigned team changed")
    computed=[list(truth.values()).count(i) for i in (1,2)]
    need(data["teams"]==computed,"team counts do not equal distinct roster")
    return computed
def do_audit(host,clients):
    need(len(clients)==CAP+1,"not twenty-one independent client traces")
    need(all(q["role"]=="authority" for q in host) and all(all(e["role"]=="client" for e in rs) for rs in clients),"roles do not match actual log class")
    ready=only(host,"ready")
    need(ready["authority_id"]==1 and ready["ledger_capacity"]==20 and ready["transport_capacity"]==21 and ready["fixture_boundary"]==19,"not the exact gate under test")
    ids={only(c,"connected")["id"]:c for c in clients}
    need(len(ids)==21 and min(ids)>1,"duplicate clients or authority counted as client")
    replies={}
    for key,c in ids.items():
        b=only(c,"bound");x=only(c,"reply");e=only(c,"exit")
        need(b["address"]=="127.0.0.1" and b["scene"]=="res://admission_probe.tscn","not private native Godot fixture")
        need(only(c,"join_sent")["id"]==x["id"]==key and e["status"]==0,"not one ordinary client join and exit")
        replies[key]=x["result"]
    batch=only(host,"boundary_batch")
    pending=batch["pending"]
    need(len(pending)==len(set(pending))==2 and set(pending)<=ids.keys(),"both independent joins not in the boundary batch")
    need(batch["before"]["size"]==CAP-1 and sum(batch["before"]["teams"])==CAP-1 and
         sorted(batch["before"]["teams"])==[9,10],"opportunity not at actual last seat")
    jr=[z for z in many(host,"join_request") if z["id"] in pending]
    need([z["id"] for z in jr]==pending and [z["queued_count"] for z in jr]==[1,2] and
         all(z["occupied_before"]==19 for z in jr),"both requests did not arrive while 19 seats occupied")
    decision=many(host,"decision")
    need(len(decision)==21 and set(q["id"] for q in decision)==ids.keys(),"decision did not correspond to one real request per client")
    accepted=[z for z in decision if z["result"]["accepted"]]
    rejected=[z for z in decision if not z["result"]["accepted"]]
    need(len(accepted)==20 and len(rejected)==1,"last seat cardinality incorrect")
    a,b=decision[-2:]
    need([a["id"],b["id"]]==pending and a["result"]["accepted"] and not b["result"]["accepted"],
         "two same-batch claims did not produce one grant and one full")
    need(max(host.index(z) for z in jr)<host.index(batch)<host.index(a)<host.index(b) and
         batch["physics_frame"]==a["physics_frame"]==b["physics_frame"],"not serialized in the same actual owner tick after both joins")
    denied=b["id"]
    need(replies[denied]=={"accepted":False,"message":"Match full. 20 of 20 seats are occupied.","reason":"full","team":0},"no explanatory ordinary match-full client reply")
    need(a["after"]==b["after"] and a["after"]["size"]==20 and a["after"]["teams"]==[10,10],"denied attempt changed legitimate full roster")
    d={};rev=0;max_size=0
    for r in host:
        kind=r["event"]
        if kind=="decision":
            pid=r["id"];result=r["result"]
            need(pid not in d and result==replies[pid],"client got a different final decision")
            if result["accepted"]:
                d[pid]=result["team"];rev+=1
            counts=demand_snapshot(r["after"],d,rev);max_size=max(max_size,len(d))
            need(abs(counts[0]-counts[1])<=1 and denied not in d,"unbalanced lobby or denied admission")
        if kind=="boundary_batch":
            demand_snapshot(r["before"],d,rev)
        if kind=="roster":
            demand_snapshot(r["data"],d,rev)
        if kind=="disconnected":
            pid=r["id"]
            need(r["was_admitted"]==(pid in d),"wrong disconnect admission identity")
            if pid in d:del d[pid];rev+=1
            demand_snapshot(r["after"],d,rev)
    need(max_size==20 and not d and rev==40 and only(host,"exit")["status"]==0,"no empty terminal roster or revision lifecycle mismatch")
    dropped=many(host,"disconnected")
    need(len(dropped)==21 and {q["id"] for q in dropped}==set(ids) and not next(q for q in dropped if q["id"]==denied)["was_admitted"],"denied/accepted processes not fully torn down")
    all_ack=many(host,"reply_ack")
    need(len(all_ack)==21 and {r["id"] for r in all_ack}==set(ids) and
         all(q["accepted"]==replies[q["id"]]["accepted"] and q["reason"]==replies[q["id"]]["reason"] for q in all_ack),"ordinary decision receipts missing")
    final=only(host,"exit");need(final["reason"]=="empty lobby reached","test did not run actual empty transport+ledger guard")
    full=a["after"]
    for key,c in ids.items():
        views=many(c,"roster")
        if key==denied:
            need(not views,"full peer got an admitted roster")
        else:
            need(any(x["data"]==full for x in views),"admitted peer never had matching 20-seat view")
            need(all(r["id"]==key and denied not in peer_sets(r["data"]["seats"]) for r in views),"admitted replica ghosted rejected peer")
    return {"ordinary_clients":21,"admitted_lobby_seats":20,"balance_at_full":[10,10],"actual_both_queued_when_occupied":19,
            "same_physics_tick":batch["physics_frame"],"decision_order":[a["id"],b["id"]],
            "capacity_reason_delivered":replies[denied]["message"],"active_clients_received_exact_20_seat_roster":20,
            "complete_ordinary_reply_receipts":21,"all_transport_ids_disconnected":21,
            "final_ledger_revision":rev,"roster_empty_and_no_ghost":True}
def controls(h,c):
    mutations={"fake_separated_scheduler":lambda s:many(s,"decision")[-1].__setitem__("physics_frame",many(s,"decision")[-1]["physics_frame"]+1),
               "phantom_second_pending":lambda s:only(s,"boundary_batch")["pending"].__setitem__(1,only(s,"boundary_batch")["pending"][0]),
               "ghost_on_full_snapshot":lambda s:next(r for r in many(s,"roster") if r["data"]["size"]==20)["data"]["seats"][0].__setitem__("peer_id",0)}
    out={}
    for name,inject in mutations.items():
        s=copy.deepcopy(h);inject(s)
        try:do_audit(s,c)
        except ProofFailure as error:out[name]=str(error)
        else:raise AssertionError("accepted invalid offline record "+name)
    return out
def verify_processes(arm, expected):
    logs=arm["native_logs"]
    binds=arm["actual_process_udp_peers"]
    need(len(logs)==len(binds)==expected and all(int(k) in range(expected) for k in logs) and
         arm["exit_codes"]=={str(i):0 for i in range(expected)},"native process cardinality/exit mismatch")
    ports=set();procs=set()
    for i,h in enumerate(binds):
        rec=logs[str(i)];bound=only(rec,"bound")
        need(h["launch_index"]==i and h["role"]==bound["role"]==("authority" if i==0 else "client") and
             h["peer_id"]==(1 if i==0 else only(rec,"connected")["id"]) and h["bindings"]==[["127.0.0.1",bound["port"]]],
             "kernel bind and native process/role do not resolve")
        ports.add(bound["port"]);procs.add(h["os_pid"])
    need(len(ports)==len(procs)==expected,"reused local port/PID")
    b=arm["budget"]
    need(b["observed_peak_processes"]==b["max_engine_processes"]==expected and
         b["warmup"]["conservative_full_projection_mib"]<=b["hard_sum_rss_mib"]==3200 and
         b["observed_peak_summed_rss_mib"]<=3200 and b["headless_cap_fps"]==25 and b["worker_pool_max_threads"]==1 and
         b["hard_available_floor_mib"]==1536 and arm["elapsed_seconds"]<b["hard_elapsed_seconds"]==85 and
         b["performance_gate_claim"] is False,"budget exceeded or capacity overclaim")
    if expected==22:need(b["initial_available_mib"]>=4800,"full run lacks preflight floor")
    return logs["0"],[logs[str(i)] for i in range(1,expected)]
def verify_control(arm):
    h,c=verify_processes(arm,4)
    b=only(h,"boundary_batch");ds=many(h,"decision")
    need(len(ds)==3 and b["before"]["size"]==1 and b["before"]["limit"]==3,"wrong planted permissive small comparison")
    need(len(set(b["pending"]))==2 and [x["id"] for x in ds[1:]]==b["pending"] and
         all(x["result"]["accepted"] and x["physics_frame"]==b["physics_frame"] for x in ds[1:]) and ds[-1]["after"]["size"]==3,
         "plant did not admit both legit final peers under permissive rule")
    need(all(only(x,"reply")["result"]["accepted"] for x in c) and
         len(many(h,"reply_ack"))==3 and len(many(h,"disconnected"))==3 and
         only(h,"exit")["reason"]=="empty lobby reached" and not many(h,"disconnected")[-1]["after"]["seats"],
         "permissive control not real native ordinary traffic and clean cleanup")
    return {"native_control_processes":4,"target_for_disagreement":2,"planted_limit":3,"ordinary_peers_unexpectedly_admitted":3,"expected_two_seat_oracle_would_fail":True}
def assess(r):
    need(r["task"]=="G38" and not r["formal_plan_entries_accepted"],"not unapproved detached G38 evidence")
    arms={a["arm"]:a for a in r["arms"]}
    need(set(arms)=={"candidate","control"} and [a["arm"] for a in r["arms"]]==["control","candidate"] and
         arms["candidate"]["sources"]==arms["control"]["sources"],"control/wave order or native source differs")
    m=arms["candidate"];h,c=verify_processes(m,22)
    yes=do_audit(h,c)
    trace=many(h,"disconnected")
    full=trace[0]["after"];odd=trace[1]["after"];equal=trace[2]["after"]
    need(not trace[0]["was_admitted"] and full["teams"]==[10,10] and odd["teams"]==[10,9] and equal["teams"]==[9,9] and
         peer_sets(odd["seats"])=={q:t for q,t in peer_sets(full["seats"]).items() if q!=trace[1]["id"]} and
         peer_sets(equal["seats"])=={q:t for q,t in peer_sets(odd["seats"]).items() if q!=trace[2]["id"]},"dropout team accounting reassigned a remaining member")
    yes["ordinary_after_leaves"]=[[10,10],[10,9],[9,9]]
    yes["budget_observed"]={k:m["budget"][k] for k in ["observed_peak_summed_rss_mib","observed_peak_live_threads","observed_peak_processes","initial_available_mib"]}
    yes["observed_runtime_seconds"]=m["elapsed_seconds"]
    return {"independent_capacity_checks":yes,"native_permissive_control":verify_control(arms["control"]),
            "offline_perturbation_checks":controls(h,c),"source_file_hashes":m["sources"],
            "scope":"Detached Godot headless loopback admission only, no map/match, 20-player gameplay, visual frame, WAN/perf or planner acceptance."}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("raw",type=Path);a=p.parse_args()
    print(json.dumps(assess(json.loads(a.raw.read_text())),indent=2,sort_keys=True))
