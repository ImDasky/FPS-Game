#!/usr/bin/env python3
"""Reuse the independent G34 experiment against the separately pinned G35 repair."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, shutil

HERE=Path(__file__).resolve().parent
REPLACEMENT="4b52935481f0c4940003588152e1b01cc5c7faeb3d2a5d8c25d70fff48814b73"
EXPECTED="Round 1  |  Team 1  |  Score 0 : 1\nTeam 2 captured Relay.  Next round canceled because the other player left."
def need(check,error):
    if not check:raise ValueError(error)
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    return m
def report(args,r):
    s=r["summary"]; rows=r["records"]
    id2client={next(x["id"] for x in c if x["event"]=="connected"):c for c in rows[1:]}
    host_events=[x for x in rows[0] if x["event"]=="intermission_cancelled"]
    corrected=[x for x in id2client[s["survivor_id"]] if x["event"]=="intermission_cancelled"]
    outdated=[x for x in id2client[s["departing_id"]] if x["event"]=="intermission_cancelled"]
    need(len(host_events)==len(corrected)==1 and not outdated,"one authority cancellation must reach only surviving peer")
    need(host_events[0]["ended_round_id"]==corrected[0]["ended_round_id"]==1 and
         host_events[0]["departed_id"]==s["departing_id"] and host_events[0]["surviving_id"]==s["survivor_id"],"wrong cancel generation/peer")
    view=s["survivor_hud_samples_after_terminal"]
    need(s["final_hud_text"]==EXPECTED and s["survivor_hud_accurate"] and
         all(p["label"]==EXPECTED for p in view[-10:]) and s["next_round_cancelled_and_no_respawn"] and s["round1_result_retained"],"HUD did not permanently correct while retaining prior result")
    r["task"]="G35-independent-intermission-departure"
    r["summary"]["observed_server_and_client_cancellation"]=[host_events[0],corrected[0]]
    return r
def run(args):
    prior=load("g34",HERE.parent/"g34"/"intermission_departure.py")
    prior.PIN=REPLACEMENT # runtime source exactly G35; rerun unmodified test sequence and observer.
    return report(args,prior.run(args))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--project",type=Path,required=True);p.add_argument("--launcher",type=Path,required=True)
    p.add_argument("--report",type=Path,required=True);p.add_argument("--godot",default=shutil.which("godot") or "godot")
    a=p.parse_args()
    if a.report.exists():p.error("choose a new report")
    r=run(a)
    a.report.parent.mkdir(parents=True,exist_ok=True)
    with a.report.open("x") as f:json.dump(r,f,indent=2,sort_keys=True);f.write("\n")
    print("G35 independent PASS",repr(r["summary"]["final_hud_text"]))
