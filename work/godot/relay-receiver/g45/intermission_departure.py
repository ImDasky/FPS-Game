#!/usr/bin/env python3
"""Verify only G29's ordinary client departure during first intermission, on its unchanged default source."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,time
from pathlib import Path
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parent
PIN="4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0"
MAIN="res://receiving/relay_game.tscn"
def require(ok,why):
    if not ok:raise RuntimeError(why)
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def many(rows,k):return [x for x in rows if x["event"]==k]
def only(rows,k):
    v=many(rows,k); require(len(v)==1,"expected one "+k);return v[0]
def dump_hud(file):
    return [json.loads(s[7:]) for s in file.read_text().splitlines(keepends=True) if s.startswith("G34HUD ") and s.endswith("\n")]
def run(a):
    detached_launch=a.launcher.resolve()
    spec=importlib.util.spec_from_file_location("g34_pinned_launcher",detached_launch/"launch_relay.py")
    g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
    m=g.load_manifest()
    require(hashfile(detached_launch/"source_manifest.json")==PIN and len(m["files"])==18,"not the reviewed exact G44 receiver")
    fs={row["path"]:row["sha256"] for row in m["files"]}
    copy_before={p:hashfile(a.project/p) for p in fs}
    require(copy_before==fs,"input source drift")
    launch_driver=detached_launch/"verify/relay_native_driver.gd"
    driver_hash=hashfile(launch_driver)
    require(driver_hash==m["diagnostics"]["sha256"],"native driver changed")
    prepared=None; report=None
    def start(argv, **kwargs):
        nonlocal prepared
        staged=Path(argv[argv.index("--path")+1]).resolve()
        if prepared is None:
            require(all(hashfile(staged/r)==v for r,v in fs.items()),"staging no longer exact G29 source")
            require(hashfile(staged/"verify/relay_native_driver.gd")==driver_hash,"staging input driver changed")
            cfg=staged/"override.cfg"
            conf=cfg.read_text()
            require(conf.strip()=='[autoload]\nRelayNativeDriver="*res://verify/relay_native_driver.gd"',"unexpected stock verify overlay")
            obs=staged/"verify/observe_hud.gd"
            shutil.copyfile(ROOT/"observe_hud.gd",obs)
            cfg.write_text(conf+'G34HudObserver="*res://verify/observe_hud.gd"\n')
            prepared=staged
        else:require(staged==prepared,"not the same runtime across roles")
        return subprocess.Popen(argv,**kwargs)
    # Deliberately do not rewrite the game files, production launcher source or native input driver.
    # Extending the private override and replacing only the automation's sequence is QA, not shipping behavior.
    g.subprocess=SimpleNamespace(Popen=start,TimeoutExpired=subprocess.TimeoutExpired,STDOUT=subprocess.STDOUT)
    def verify(procs,logs,tmp):
        nonlocal report
        serial={}
        def send(i,*actions):
            serial[i]=serial.get(i,0)+1
            f=tmp/f"command{i}.json";part=f.with_suffix(".part")
            part.write_text(json.dumps({"seq":serial[i],"actions":actions}));part.replace(f)
        def ready(f,msg,timeout=12):
            g.wait_for(procs,logs,f,msg,timeout)
            return [g.events(l) for l in logs]
        def body(rows,id):
            x=many(rows[0],"authority_poses");return x[-1]["positions"][str(id)] if x else {}
        def quit_seen(rows):
            return any(r["data"]["session_phase"]=="ended" and r["data"]["winner"]==2 for r in many(rows,"objective"))
        rows=ready(lambda r:all(many(i,"view_bound") for i in r[1:]),"two native views at start")
        ids={only(rows[i],"connected")["id"]:i for i in (1,2)}
        admitted={x["team"]:x["id"] for x in many(rows[0],"lobby_admitted")}
        require(len(admitted)==2 and sorted(admitted.values())==sorted(ids) and admitted[1]<admitted[2],"departure arm did not use lower-first mapped teams")
        left,right=admitted[2],admitted[1]
        for i in (1,2):send(i,{"type":"click"},{"type":"aim_other"})
        ready(lambda r:all(any(x["remote_in_view"] and x["mouse_events"]>0 for x in many(c,"client_poses")) for c in r[1:]),"own camera sees opposite local participant geometry")
        for i in (1,2):send(i,{"type":"look_forward"})
        ready(lambda r:all(any(x["mouse_events"]>=2 for x in many(c,"client_poses")) for c in r[1:]),"both native aim paths restored")
        send(ids[right],{"type":"key","key":"D","down":True})
        ready(lambda r:body(r,right).get("feet",[0,0,0])[0]>1.25,"right participant normal motion")
        send(ids[right],{"type":"key","key":"D","down":False})
        ready(lambda r:len(many(r[0],"authority_axes"))==2 and body(r,right).get("velocity")==[0,0,0],"right participant brakes")
        send(ids[left],{"type":"key","key":"W","down":True,"save_old":True})
        ready(lambda r:body(r,left).get("feet",[0,0,9])[2]<-2.78,"left participant approaches valid scoring zone",15)
        send(ids[left],{"type":"key","key":"W","down":False})
        # Capture and checkpoint ACKs happened before this input: this departure is precisely in intermission.
        first=ready(lambda r:all(quit_seen(z) for z in r),"all peers received actual first-round terminal",15)
        started=time.monotonic()
        remove_idx=ids[left];other_idx=ids[right]
        need_right=only(first[0],"reset_confirmed")
        require(need_right["data"]["round_id"]==1 and need_right["data"]["receipt_ids"]==sorted(ids),"not intermission after both reset receipts")
        require([x["new_round_id"] for x in many(first[0],"round_open")]==[1],"second round already opened")
        require(first[other_idx][-1]["round_id"]==1,"survivor already moved to next round")
        send(remove_idx,{"type":"quit"})
        left_receipt=None
        for _ in range(130):
            host=g.events(logs[0])
            if any(z["id"]==left for z in many(host,"peer_left")):
                left_receipt=time.monotonic(); break
            time.sleep(.008)
        require(left_receipt is not None and .0<=left_receipt-started<1.0 and procs[0].poll() is None,
                "no normal intermission departure confirmed before 1.8 s timer")
        procs[remove_idx].wait(timeout=5)
        # Keep the remaining real peer connected beyond the full 1.8 s timer and read the actual HUD.
        deadline=left_receipt+3.15
        while time.monotonic()<deadline:
            require(procs[other_idx].poll() is None and procs[0].poll() is None,"unexpected auto-exit during cancelled intermission")
            time.sleep(.02)
        waiting_over=time.monotonic()
        saved=[g.events(f) for f in logs]
        require(all([x["new_round_id"] for x in many(r,"round_open")]==[1] for r in saved),"round 2 actually started after normal departure")
        h=saved[0];c=saved[other_idx]
        require(len(many(h,"round_prepared"))==1 and all(x["round_id"]==1 for x in h if x["event"]!="round_prepared") and
                sorted(x["id"] for x in many(h,"removed"))==sorted(ids) and
                [x["id"] for x in many(h,"peer_left")]==[left],"round resources not fully retired")
        require([q["phase"] for q in many(c,"session")]==["WAITING","ACTIVE","ENDED"] and many(c,"session")[-1]["ids"]==[],
                "survivor did not keep the empty terminal roster")
        require(len(many(c,"objective"))==4 and many(c,"objective")[-1]["data"]["winner"]==2,"historical score receipt changed")
        hz=dump_hud(logs[other_idx])
        end=[x for x in hz if x["session_phase"]=="ENDED" and x["round_id"]==1]
        require(len(end)>=10 and end[-1]["time_msec"]-end[0]["time_msec"]>=2500 and end[-1]["visible_in_tree"],
                "actual surviving HUD was not sampled beyond intermission")
        last=end[-1]["label"]
        require(last==many(c,"hud")[-1]["text"],"readback is not the actual game HUD")
        n=only(h,"intermission_cancelled")
        me=only(c,"intermission_cancelled")
        require(n["ended_round_id"]==me["ended_round_id"]==1 and n["departed_id"]==left and n["surviving_id"]==right,
                "native generation-scoped cancellation not received by actual survivor")
        release=only(h,"lobby_released")
        require(release["id"]==left and release["ledger"]["revision"]==3 and release["ledger"]["seats"]==[{"peer_id":right,"team":1}],
                "intermission cleanup changed the admitted survivor's side")
        expected="Round 1  |  Team 1  |  Score 0 : 1\nTeam 2 captured Relay.  Next round canceled because the other player left."
        inaccurate=last!=expected or not all(r["label"]==expected for r in end[-10:])
        require(any("Next round starts shortly" in e["text"] for e in many(c,"hud")),
                "did not observe replacing the initial intermission promise")
        send(other_idx,{"type":"quit"})
        procs[other_idx].wait(timeout=6);procs[0].wait(timeout=6)
        final=[g.events(f) for f in logs]
        require([p.returncode for p in procs]==[0,0,0] and only(final[0],"exit")["code"]==0,"normal process close not clean")
        require(sorted(x["id"] for x in many(final[0],"peer_left"))==sorted(ids),"both client exits not seen on authority")
        require(all(hashfile(prepared/p)==h0 for p,h0 in fs.items()),"runtime production bytes changed during QA")
        report={"source_manifest_files":len(fs),"same_main":MAIN,"survivor_id":right,"departing_id":left,
          "first_round_capture_and_dual_checkpoint_ack":True,"seconds_after_first_terminal_to_left_receipt":round(left_receipt-started,4),
          "seconds_surviving_after_departure":round(waiting_over-left_receipt,4),
          "next_round_cancelled_and_no_respawn":True,"remaining_roster_empty":True,"both_quit_cleanly":True,
          "round1_result_retained":True,"final_hud_text":last,"survivor_hud_accurate":not inaccurate, "survivor_authoritative_team_after_leave":1, "forced_ready_order":"lower-first",
          "survivor_hud_samples_after_terminal":end,"hud_observer_sha256":hashfile(ROOT/"observe_hud.gd"),
          "diagnostic_launcher_sha256":hashfile(Path(__file__)),
          "classification":"HOLD: surviving client still promised second round after confirmed cancellation" if inaccurate else "PASS"}
        return report
    g.verification=verify
    opt=SimpleNamespace(godot=a.godot,workspace=None,project=a.project,mode="verify",ready_order="lower-first")
    out=g.launch(opt,m)
    require(out["summary"]==report and copy_before=={p:hashfile(a.project/p) for p in fs},"inputs not preserved")
    out["task"]="G45-exact-G44-intermission-departure"
    out["limits"]=["Exact G29 game source, loopback, native client headless input and HUD label readback only; no rendered/human/package claim.",
                   "Positive round 1 then real client leaves after both terminal receipts, before round-2 timer; ordinary leave, not a network attack or simulated score."]
    return out
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--project",type=Path,required=True);p.add_argument("--launcher",type=Path,required=True)
    p.add_argument("--godot",default=shutil.which("godot") or "godot");p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    if a.report.exists():p.error("choose a new report")
    r=run(a)
    a.report.parent.mkdir(parents=True,exist_ok=True)
    with a.report.open("x") as f: json.dump(r,f,indent=2,sort_keys=True);f.write("\n")
    print(r["summary"]["classification"], repr(r["summary"]["final_hud_text"]))
    if not r["summary"]["survivor_hud_accurate"]:raise SystemExit(2)
