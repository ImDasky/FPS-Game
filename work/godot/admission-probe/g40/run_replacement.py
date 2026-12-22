#!/usr/bin/env python3
"""G40: ordinary leave, one stable vacant seat, then a distinct normal local replacement."""
from __future__ import annotations
import argparse
from contextlib import ExitStack
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import time

HOME=Path(__file__).resolve().parent
HELPER=HOME.parent/"run_admission.py"
HELPER_SHA="f3cc22488c75b5eed192b7d820dc9305faaa42c19aeff61cc9cdbdf81bbcfd69"
PINNED={"admission_ledger.gd":"24021458144ff07423349c6819b4d225f333b6fd9478c5d146b898a163bea1ba",
        "admission_probe.gd":"87cf983cc7cbad7fdb4d068fe3a21fd70845b85d44f0a8fd8140357b92929826",
        "admission_probe.tscn":"40d765e68439d95d38e967011136b715662b5318ed8fbee95643c68e6d71f457",
        "project.godot":"bdeca1303e88b6121fb9c8e5eca63eeeaaae624c65dd878777bec2d96e379464"}
MAX_RSS=800
MAX_LIVE=4
WALL=50
VACANCY_S=1.25


def require(ok,label):
    if not ok:raise RuntimeError(label)


def hasher(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load():
    require(hasher(HELPER)==HELPER_SHA,"not the G39-reviewed G38 runner")
    spec=importlib.util.spec_from_file_location("g38_exact_replacement_helper",HELPER)
    g=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    require(g.hashes(HOME.parent/"game")==PINNED,"G38 policy, transport scene or config source drift")
    return g


def vacancy_proof(before, vacant, refill, staying, left, declined, arriving):
    """Independent snapshot check applies to native readings or deliberately corrupted offline evidence."""
    group=lambda s:{row["peer_id"]:row["team"] for row in s["seats"]}
    initial=group(before);open_seat=group(vacant);new=group(refill)
    require(before["size"]==2 and len(initial)==2 and set(initial)=={staying,left},"initial two-owner roster missing")
    require(vacant["size"]==1 and len(open_seat)==1 and open_seat=={staying:initial[staying]},"vacancy kept an old seat or changed survivor")
    require(refill["size"]==2 and len(new)==2 and set(new)=={staying,arriving} and left not in new and declined not in new,
            "replacement roster retained a stale/ghost seat")
    require(new[staying]==initial[staying] and new[arriving]==initial[left] and refill["teams"]==[1,1],"normal refill changed retained team or did not fill open side")
    require(vacant["revision"]==before["revision"]+1 and refill["revision"]==vacant["revision"]+1,"unexpected roster mutations between leaves and replacement")
    return True


def run(godot):
    g=load()
    class Small(g.BoundedFixture):
        def telemetry(self):
            values=super().telemetry()
            live=sum(p.poll() is None for p in self.ps.values())
            require(live<=MAX_LIVE and values[0]<=MAX_RSS*1024,"small N04 resource bounds reached")
            return values
    with tempfile.TemporaryDirectory(prefix="g40-local-seat-replacement-") as work,ExitStack() as scope:
        f=Small(Path(work),scope,godot,1,2,4)
        f.deadline=time.monotonic()+WALL
        try:
            f.start(0);f.start(1);f.ready(1)
            f.start(2);f.start(3)
            f.capture_init_budget()
            barrier=f.tmp/"both-final-join"
            barrier.touch()
            f.wait(lambda rows:len(g.many(rows[0],"decision"))==3 and len(g.many(rows[0],"reply_ack"))==3,"two normal small-cap contention results")
            first=f.records()
            view=next(x["data"] for x in g.many(first[0],"roster") if x["data"]["size"]==2)
            stable=f.binds[1]["peer_id"]
            entered=next(x["peer_id"] for x in view["seats"] if x["peer_id"]!=stable)
            missed=next(x["id"] for x in g.many(first[0],"decision") if not x["result"]["accepted"])
            require(len({stable,entered,missed})==3,"three actual independent initial identities")
            idx={x["peer_id"]:i for i,x in f.binds.items() if i}
            f.wait(lambda rows:all(any(x["data"]==view for x in g.many(rows[i],"roster")) for i in (1,idx[entered])),"original accepted peers agree on ordinary full roster")
            f.close(idx[missed])
            baseline=g.cap_oracle(3,2,f.records(),f.binds)
            require(baseline["rejected"]==missed and baseline["rejected_disconnect_left_all_seats_intact"],"initial refusal did not preserve roster")
            barrier.unlink() # Our own temporary gate; goal is a later normal ready, not an auto-ready.
            vacated=f.close(idx[entered])
            vacancy=vacated["after"]
            require(vacated["was_admitted"] and vacancy["seats"]==[{"peer_id":stable,"team":1}],"ordinary leave didn't free the right seat")
            f.wait(lambda rows:bool(g.many(rows[1],"roster")) and g.many(rows[1],"roster")[-1]["data"]==vacancy,"real staying peer observes exact one-seat vacancy")
            t0=time.monotonic()
            while time.monotonic()-t0<VACANCY_S:
                f.telemetry()
                require(f.ps[0].poll() is None and f.ps[1].poll() is None,"lost authority or survivor during absent-peer interval")
                require(g.many(f.records()[0],"roster")[-1]["data"]==vacancy,"seat changed during regular absence")
                time.sleep(.025)
            held=time.monotonic()-t0
            f.start(4)
            arriving=f.binds[4]["peer_id"]
            require(arriving not in {stable,entered,missed},"fresh process did not get an independently distinct Godot ID")
            require(not g.many(f.records()[4],"join_sent"),"replacement was not held for socket proof")
            barrier.touch()
            f.wait(lambda rows:any(q["id"]==arriving and q["accepted"] for q in g.many(rows[0],"reply_ack")),
                   "fresh normal replacement receives and acknowledges the free seat")
            t=f.records()
            decisions=g.many(t[0],"decision")
            require([z["id"] for z in decisions].count(arriving)==1 and len(decisions)==4,"more than one admitted replacement request")
            refill=next(z["after"] for z in decisions if z["id"]==arriving)
            require(vacancy_proof(view,vacancy,refill,stable,entered,missed,arriving),"fresh roster failed")
            f.wait(lambda rows:all(g.many(rows[i],"roster") and g.many(rows[i],"roster")[-1]["data"]==refill for i in (1,4)),
                   "new replacement and still-connected survivor observe the identical new roster")
            # A separately altered local evidence record is not sent to any native peer.
            false_roster=json.loads(json.dumps(refill))
            row=next(x for x in false_roster["seats"] if x["peer_id"]==arriving)
            row["peer_id"]=entered
            try:
                vacancy_proof(view,vacancy,false_roster,stable,entered,missed,arriving)
            except RuntimeError as e:
                require(str(e)=="replacement roster retained a stale/ghost seat","offline control hit wrong guard")
            else:raise RuntimeError("offline stale-seat control was accepted")
            f.close(4);f.close(1)
            (f.tmp/"server.stop").touch()
            f.ps[0].wait(timeout=5)
            native=f.records()
            require(all(p.returncode==0 for p in f.ps.values()) and
                    g.one(native[0],"exit")["reason"]=="empty lobby reached" and
                    g.many(native[0],"disconnected")[-1]["after"]["seats"]==[],"cleanup left native members")
            require(not any("ERROR:" in log.read_text(errors="replace") for log in f.logs.values()),"engine reported errors")
            budget=f.budget_readback()
            budget.update({"g40_max_concurrent_engines":MAX_LIVE,"g40_max_summed_rss_mib":MAX_RSS,
                           "g40_wall_deadline_s":WALL,"max_started_engines_including_replacement":5})
            return {"task":"G40","engine":g.ENGINE,"pinned_unchanged_g38_sources":PINNED,
                    "source_one_detector_sha256":HELPER_SHA,"switched_teams":False,
                    "initial_full_roster":view,"first_refused_peer":missed,"ordinary_leaver":entered,
                    "unchanged_survivor":stable,"after_ordinary_absence":vacancy,"ordinary_vacancy_s":round(held,4),
                    "replacement_peer":arriving,"replacement_roster":refill,"real_peers_match_replacement_roster":True,
                    "offline_planted_stale_roster_rejected":True,"all_departed_no_ghosts":True,
                    "actual_binds":list(f.binds.values()),"resource_budget":budget,
                    "exit_codes":[p.returncode for p in f.ps.values()],"native_logs":native,
                    "limitations":["N04 supporting small-cap Godot source fixture only; exact G38 policy and 2-seat test setup.",
                                   "Ordinary client close only. Not ENet timeout, same-account reconnect/rejoin policy, in-round/respawn or receiving Relay game.",
                                   "No package, performance, 20-seat replay, public socket, or formal N04 acceptance."]}
        finally:
            f.terminate_own()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--godot",default="/usr/local/bin/godot")
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    if a.report.exists():p.error("choose a new report path")
    result=run(a.godot)
    with a.report.open("x") as out:json.dump(result,out,indent=2);out.write("\n")
    print(json.dumps({k:result[k] for k in ["task","after_ordinary_absence","ordinary_vacancy_s","replacement_roster","exit_codes"]},indent=2))
