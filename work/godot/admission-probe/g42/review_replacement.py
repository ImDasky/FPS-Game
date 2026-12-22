#!/usr/bin/env python3
"""Independent G40/G42 vacant-seat oracle; only existing native records, no planner writes."""
from __future__ import annotations
import argparse,copy,hashlib,json
from pathlib import Path
PIN="f3cc22488c75b5eed192b7d820dc9305faaa42c19aeff61cc9cdbdf81bbcfd69"
G40="6b9f69cce72374391fd9805456d5630c1f5c5ffe497a61389e435d23c017839b"
FILES={"admission_ledger.gd":"24021458144ff07423349c6819b4d225f333b6fd9478c5d146b898a163bea1ba",
       "admission_probe.gd":"87cf983cc7cbad7fdb4d068fe3a21fd70845b85d44f0a8fd8140357b92929826",
       "admission_probe.tscn":"40d765e68439d95d38e967011136b715662b5318ed8fbee95643c68e6d71f457",
       "project.godot":"bdeca1303e88b6121fb9c8e5eca63eeeaaae624c65dd878777bec2d96e379464"}
class WrongEvidence(ValueError):pass
def need(x,why):
    if not x:raise WrongEvidence(why)
def m(log,event):return [x for x in log if x["event"]==event]
def o(log,event):z=m(log,event);need(len(z)==1,"not one "+event);return z[0]
def indexed(rows,k):
    x={q[k]:q for q in rows};need(len(x)==len(rows),"duplicate native ID");return x
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snap(row):
    d={q["peer_id"]:q["team"] for q in row["seats"]}
    need(row["size"]==len(d)==len(row["seats"]) and row["limit"]==2 and set(d.values())<={1,2} and
         row["teams"]==[sum(t==x for t in d.values()) for x in (1,2)],"invalid native snapshot counts")
    return d
def review(j,staged):
    need(j["task"]=="G40" and j["source_one_detector_sha256"]==PIN and j["pinned_unchanged_g38_sources"]==FILES and
         digest(staged/"run_admission.py")==PIN and digest(staged/"g40/run_replacement.py")==G40 and
         all(digest(staged/"game"/p)==sha for p,sha in FILES.items()),"source drifted from reviewed G38 controls")
    logs=j["native_logs"];actual=j["actual_binds"];b=j["resource_budget"]
    need(len(logs)==len(actual)==5 and j["exit_codes"]==[0]*5 and
         b["observed_peak_processes"]==b["g40_max_concurrent_engines"]==4 and
         b["observed_peak_summed_rss_mib"]<=b["g40_max_summed_rss_mib"]==800 and b["g40_wall_deadline_s"]==50,"bounded four-process result missing")
    ids=[];ports=set();pids=set()
    for i,bind in enumerate(actual):
        rows=logs[str(i)];local=o(rows,"bound");bye=o(rows,"exit")
        peer=1 if i==0 else o(rows,"connected")["id"]
        need(peer==bind["peer_id"] and bind["launch_index"]==i and local["role"]==("authority" if i==0 else "client") and
             bind["bindings"]==[["127.0.0.1",local["port"]]] and bye["status"]==0,"ordinary native process not properly bound or closed")
        if i>0:need(bye["reason"]=="ordinary client leave","not ordinary client closure")
        ids.append(peer);ports.add(local["port"]);pids.add(bind["os_pid"])
    need(len(ids)==len(set(ids))==len(ports)==len(pids)==5,"ghost, reused role process, or reused client identity")
    stable,old,refused,fresh=(j[n] for n in ("unchanged_survivor","ordinary_leaver","first_refused_peer","replacement_peer"))
    need(set(ids)=={1,stable,old,refused,fresh} and ids[1]==stable and ids[4]==fresh,"not a genuinely new fourth client")
    host=logs["0"];decisions=indexed(m(host,"decision"),"id");gone=indexed(m(host,"disconnected"),"id");acks=indexed(m(host,"reply_ack"),"id");req=indexed(m(host,"join_request"),"id")
    need(set(decisions)==set(acks)==set(gone)==set(req)=={stable,old,refused,fresh} and o(host,"exit")["reason"]=="empty lobby reached","authority join, ack or teardown identity unresolved")
    confirmed=[]
    for peer in (stable,old,refused,fresh):
        client=logs[str(ids.index(peer))]
        reply=o(client,"reply")
        need(o(client,"join_sent")["id"]==reply["id"]==peer and reply["result"]==decisions[peer]["result"] and
             acks[peer]["reason"]==reply["result"]["reason"] and acks[peer]["accepted"]==reply["result"]["accepted"],"ordinary client/authority replies differ")
        confirmed.append(peer)
    before=j["initial_full_roster"];vacant=j["after_ordinary_absence"];after=j["replacement_roster"]
    need(snap(before)=={stable:1,old:2} and snap(vacant)=={stable:1} and snap(after)=={stable:1,fresh:2},"vacant/refilled seat retained old ID or team shifted")
    need([before["revision"],vacant["revision"],after["revision"]]==[2,3,4] and
         decisions[refused]["after"]==gone[refused]["after"]==before and not gone[refused]["was_admitted"] and
         gone[old]["was_admitted"] and gone[old]["after"]==vacant and decisions[fresh]["after"]==after and
         decisions[fresh]["result"]["accepted"],"unexpected intermediate mutation or wrong leaver")
    ticks=req[fresh]["ms"]-gone[old]["ms"]
    need(ticks>=1250 and j["ordinary_vacancy_s"]>=1.25 and
         host.index(gone[old])<host.index(req[fresh])<host.index(decisions[fresh]),"no observed native vacant interval")
    during=[a["data"] for a in m(host,"roster") if gone[old]["ms"]<=a["ms"]<req[fresh]["ms"]]
    need(during==[vacant],"roster changed while old connection absent")
    fresh_client=logs[str(ids.index(fresh))];retained=logs[str(ids.index(stable))]
    survivors=[a["data"] for a in m(retained,"roster")]
    need(before in survivors and vacant in survivors and after in survivors and
         survivors.index(before)<survivors.index(vacant)<survivors.index(after) and
         any(a["data"]==after for a in m(fresh_client,"roster")) and not m(logs[str(ids.index(refused))],"roster"),"receiving clients failed to agree on actual replacement")
    need(gone[stable]["after"]["revision"]==6 and not gone[stable]["after"]["seats"] and gone[fresh]["after"]["revision"]==5,
         "empty lobby not reached after clean replacement disconnect")
    return {"loopback_native_total_processes":5,"peak_live":4,"peak_summed_RSS_MiB":b["observed_peak_summed_rss_mib"],
            "ordinary_left_id":old,"later_fresh_id":fresh,"same_survivor_id":stable,"refused_id_excluded":refused,
            "authority_vacancy_ms_before_fresh_join":ticks,"measured_live_vacancy_s":j["ordinary_vacancy_s"],
            "matched_revision_sequence":[2,3,4,5,6],"both_refilled_views_match":True,"ordinary_decision_ack_count":len(confirmed),
            "all_exits_zero_and_terminal_empty":True,"formal_n04":False}
def regression(j,staged):
    falsified=copy.deepcopy(j)
    fresh=falsified["replacement_peer"]
    p=next(r for r in falsified["replacement_roster"]["seats"] if r["peer_id"]==fresh)
    p["peer_id"]=falsified["ordinary_leaver"]
    try:review(falsified,staged)
    except WrongEvidence as e:
        need(str(e)=="vacant/refilled seat retained old ID or team shifted","unintended failure")
        return {"offline_planted_old_peer_in_new_roster":str(e)}
    raise AssertionError("accepted stale authority roster")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("native_report",type=Path);p.add_argument("--staged",type=Path,required=True);a=p.parse_args()
    r=json.loads(a.native_report.read_text())
    print(json.dumps({"native_review":review(r,a.staged),"independent_false_receipt_control":regression(r,a.staged),
                      "support_only":"Ordinary local leave/replacement, not network timeout, reconnect, integration, or formal N04."},indent=2,sort_keys=True))
