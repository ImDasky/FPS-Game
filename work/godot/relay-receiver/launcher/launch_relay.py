#!/usr/bin/env python3
"""Assemble or launch the one manifest-locked Godot Relay project on three local processes."""
from __future__ import annotations
import argparse
import contextlib
import hashlib
import ipaddress
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import socket
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
MAIN = "res://receiving/relay_game.tscn"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def safe_path(root, name):
    rel=PurePosixPath(name)
    require(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix() not in (".",""),"invalid manifest path")
    run=(root/rel).resolve()
    require(run.is_relative_to(root.resolve()),"manifest leaves source root")
    return run


def load_manifest():
    result=json.loads((ROOT/"source_manifest.json").read_text())
    require(result.get("schema")==1 and result.get("default_scene")==MAIN,"different application contract")
    require(len({r["path"] for r in result["files"]})==len(result["files"]),"duplicate destination path")
    return result


def stage(manifest,dest,workspace=None,project=None):
    source=(workspace or project).resolve()
    sources=[]
    for row in manifest["files"]:
        path=safe_path(source,row["source"] if workspace else row["path"])
        require(path.is_file() and digest(path)==row["sha256"],f"source drift: {path}")
        sources.append((path,row["path"]))
    require(not dest.exists() or dest.is_dir() and not any(dest.iterdir()),"--stage expects an empty destination")
    dest.mkdir(parents=True,exist_ok=True)
    for old,new in sources:
        target=safe_path(dest,new)
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(old,target)


def kernel_udp(pid):
    proc=Path(f"/proc/{pid}")
    inodes=set()
    for item in (proc/"fd").iterdir():
        try:link=os.readlink(item)
        except FileNotFoundError:continue
        if link.startswith("socket:["):inodes.add(link[8:-1])
    got=[]
    for proto in ("udp","udp6"):
        table=proc/"net"/proto
        if not table.is_file():continue
        for line in table.read_text().splitlines()[1:]:
            cols=line.split()
            if cols[9] not in inodes:continue
            addr, port=cols[1].split(":")
            raw=b"".join(bytes.fromhex(addr[i:i+8])[::-1] for i in range(0,len(addr),8))
            ip=ipaddress.ip_address(raw)
            if ip.version==6 and ip.ipv4_mapped is not None: ip=ip.ipv4_mapped
            got.append([str(ip),int(port,16)])
    return sorted(got)


def events(path):
    if not path.exists():return []
    rows=[]
    for l in path.read_text(errors="replace").splitlines(keepends=True):
        if l.startswith("G25 ") and l.endswith("\n"):rows.append(json.loads(l[4:]))
    return rows


def diagnostic(path):
    return [json.loads(l[6:]) for l in path.read_text(errors="replace").splitlines() if l.startswith("G25QA ")]


def many(rows,event):
    return [r for r in rows if r["event"]==event]


def single(rows,event):
    out=many(rows,event)
    require(len(out)==1,f"expected one {event}; saw {len(out)}")
    return out[0]


def close_vec(a,b,epsilon=.002):
    return len(a)==len(b) and max(abs(x-y) for x,y in zip(a,b)) <= epsilon


def wait_for(procs,logs,condition,label,timeout=12,allow_exit=False):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        rows=[events(f) for f in logs]
        out=condition(rows)
        if out:return out
        if not allow_exit and any(p.poll() is not None for p in procs):break
        time.sleep(.02)
    data="\n".join(f"role {i}:\n"+f.read_text(errors="replace")[-1700:] for i,f in enumerate(logs))
    raise RuntimeError(f"{label} not observed\n{data}")


def validate(logs):
    host,*clients=[events(x) for x in logs]
    inputs=[diagnostic(x) for x in logs[1:]]
    ids=sorted(single(c,"connected")["id"] for c in clients)
    require(len(set(ids))==2 and min(ids)>1,"same session must include two real client peers")
    require(all(single(r,"bound")["main"]==single(r,"bound")["configured_main"]==MAIN for r in [host,*clients]),"does not run configured default scene")
    ready=single(host,"ready")
    require(ready["map"]=="res://scenes/relay_slice.tscn" and close_vec(ready["objective"],[0,0,-3.1]),"wrong receiving map/marker")
    all_rows=[host,*clients]
    repeats=[]
    past_tick=-1
    past_frame=0
    past_reset_id=0
    prior_epoch={}
    expected_spawns={ids[0]:[-.6,0,9],ids[1]:[.6,0,9]}
    require([e["new_round_id"] for e in many(host,"round_open")]==[1,2],"unexpected round-generation flow")
    require([e["fresh_session"] for e in many(host,"round_prepared")]==["RelaySession1","RelaySession2"] and
            [e["fresh_scorer"] for e in many(host,"round_prepared")]==["RelayObjectiveAuthority1","RelayObjectiveAuthority2"],"receiving host reused old authority objects")
    for round_id in (1,2):
        logs_by_round=[[e for e in source if e["round_id"]==round_id] for source in all_rows]
        authority,*viewpoints=logs_by_round
        initiator=ids[round_id-1]
        stationary=ids[2-round_id]
        initial=single(authority,"round_open")["server_tick"]
        require(all(single(rows,"round_open")["new_round_id"]==round_id for rows in logs_by_round),"round was not announced to both sessions")
        starts=many(authority,"spawn")
        require([(e["id"],e["slot"]) for e in starts]==[(ids[0],0),(ids[1],1)] and
                all(close_vec(e["pose"],expected_spawns[e["id"]]) for e in starts),"authority slot registration changed")
        host_path=many(authority,"authority_poses")
        require(len(host_path)>15 and all(close_vec(b["feet"],expected_spawns[int(pid)]) for pid,b in host_path[0]["positions"].items()),"new bodies did not start at authored feet")
        routes=[r for r in host_path if r["positions"][str(initiator)]["feet"][2]<8.7 and r["positions"][str(initiator)]["feet"][2]>-3.5]
        require(len(routes)>20,"missing actual authority-measured continuous approach")
        all_idle=[r["positions"][str(stationary)]["feet"] for r in routes]
        require(all(close_vec(pos,all_idle[0]) for pos in all_idle),"owner cross-talk or stale displacement")
        if round_id==2:
            require(close_vec(all_idle[0],expected_spawns[stationary]),"round 1 mover did not stay reset in round 2")
        timeline=[r["data"] for r in many(authority,"objective")]
        require([r["objective_phase"] for r in timeline]==["neutral","holding","captured","captured"] and all(r["round_id"]==round_id for r in timeline),"objective state progression not round-scoped")
        require(timeline[0]["winner"]==0 and timeline[0]["score_team1"]==timeline[0]["score_team2"]==0 and
                timeline[0]["hold_ticks"]==0 and timeline[0]["team1_present"]==timeline[0]["team2_present"]==0,"new scorer reused previous score/hold/occupancy")
        require(timeline[-1]["session_phase"]=="ended" and timeline[-1]["teams"]==[],"no clear terminal objective roster")
        award=single(authority,"award")
        frame=award["data"]
        selected=award["positions"][str(initiator)]
        winner=3-round_id
        require(award["data"]==timeline[2] and frame["winner"]==winner and frame["hold_ticks"]==60 and
                frame["score_team1"]==int(winner==1) and frame["score_team2"]==int(winner==2) and frame["server_tick"]>initial>=past_tick,
                "fresh score or monotonic tick invalid")
        require(selected["grounded"] and abs(selected["feet"][0])<=.6501 and abs(selected["feet"][2]+3.1)<=.5501 and abs(selected["feet"][1])<=.25,"winner not grounded in physical zone")
        require(all(many(rows,"session")[-1]["phase"]=="ENDED" and many(rows,"session")[-1]["ids"]==[] for rows in logs_by_round),"terminal session roster was not empty")
        receipts=many(authority,"score_receipt")
        require(sorted(e["id"] for e in receipts)==ids and all(e["data"]==frame for e in receipts),"new score not exactly acknowledged by same two peers")
        started=single(authority,"reset_applied")
        fresh=single(authority,"reset_confirmed")
        require(all(fresh["data"][k]==started["data"][k] for k in ("frame","round_id","reset_id","poses","ids")) and
                fresh["data"]["frame"]>past_frame and fresh["data"]["reset_id"]>past_reset_id and fresh["data"]["receipt_ids"]==ids and
                fresh["data"]["normal_movement_steps"]==0,"checkpoint identity or receipt guard")
        require(all(started["data"]["previous_epochs"][str(id)]>prior_epoch.get(str(id),0) and
                    started["data"]["epochs"][str(id)]>started["data"]["previous_epochs"][str(id)] for id in ids),"motion epochs not monotonic across separate rounds")
        for id in ids:
            for record in (started,fresh):
                actor=record["positions"][str(id)]
                require(close_vec(actor["feet"],expected_spawns[id]) and close_vec(actor["velocity"],[0,0,0],.0001),"checkpoint moved from authored marker or retained velocity")
        require(not many(authority[authority.index(started):],"authority_axes"),"movement still accepted after checkpoint")
        require(sorted(e["id"] for e in many(authority,"removed"))==ids,"ghost body remained in round teardown")
        local_old=[e for e in many(authority,"old_epoch_discarded") if authority.index(started)<authority.index(e)<authority.index(fresh)]
        require(len(local_old)==1 and local_old[0]["id"]==initiator,"within-round ordinary delayed sample guard absent")
        inp=many(authority,"authority_axes")
        by=[e["axes"] for e in inp if e["id"]==initiator]
        require(len(by)==(2 if round_id==1 else 4) and abs(by[-2][0])<.001 and by[-2][1]>.999 and by[-1]==[0,0],"normal W/neutral missing")
        if round_id==1:
            others=[e["axes"] for e in inp if e["id"]==stationary]
            require(len(others)==2 and others[0][0]>.999 and abs(others[0][1])<.001 and others[1]==[0,0],"round 1 right-owner input not isolated")
        else:
            require(by[0][0]<-.999 and abs(by[0][1])<.001 and by[1]==[0,0] and not [e for e in inp if e["id"]==stationary],"round 2 native left detour and untouched other body not proven")
        for k,view in enumerate(viewpoints):
            b=single(view,"view_bound")
            me=single(clients[k],"connected")["id"]
            other=ids[1-ids.index(me)]
            require(b["local_id"]==me and b["remote_id"]==other and f"PeerView_{me}/LocalView/FirstPersonCamera" in b["camera"],"fresh local camera not attached to owner")
            require(b["remote_style"]==("coral" if other==ids[0] else "teal") and b["remote_meshes"]==(7 if other==ids[0] else 8),"fresh remote mesh identity changed")
            pose_samples=many(view,"client_poses")
            require(len(pose_samples)>15 and all(e["camera_matches_root"] and e["remote_visible"] and
                   close_vec(e["eye"],[e["self"][0],e["self"][1]+1.55,e["self"][2]]) for e in pose_samples),"camera/mesh ownership failed during actual play")
            require(any(e["remote_in_view"] and e["mouse_events"]>0 for e in pose_samples),"native local mouse did not frame remote proxy")
            reset_view=single(view,"reset_visible")
            require(reset_view["id"]==me and reset_view["camera_owned"] and reset_view["held_inputs"]==0 and
                    reset_view["data"]["poses"]==fresh["data"]["poses"] and reset_view["data"]["frame"]==fresh["data"]["frame"],"client reset pose or epoch mismatch")
            require([e["data"] for e in many(view,"objective")]==timeline,"both clients must view the same two-round scoring chronology")
        if round_id==2:
            stale_in=[e for e in many(authority,"old_epoch_discarded") if authority.index(e)<authority.index(inp[0])]
            require(len(stale_in)==1 and stale_in[0]["id"]==ids[0] and stale_in[0]["previous"]<prior_epoch[str(ids[0])]<stale_in[0]["current"],
                    "round 1 ordinary command was not filtered while round 2 was live, before normal motion")
            stale_result=single(authority,"old_round_result_ignored")
            require(stale_result["id"]==ids[0] and stale_result["submitted_round"]==1 and stale_result["expected_round"]==2 and stale_result["live_capture_waiting"] and
                    authority.index(stale_result)<authority.index(next(r for r in receipts if r["id"]==ids[0])),
                    "matching ordinary round 1 result was not rejected before that client's legitimate round 2 result ACK")
        past_tick=frame["server_tick"]
        past_frame=fresh["data"]["frame"]
        past_reset_id=fresh["data"]["reset_id"]
        prior_epoch=fresh["data"]["epochs"]
        repeats.append({"round_id":round_id,"winning_team":winner,"scoring_peer":initiator,"capture_tick":past_tick,
                        "reset_id":past_reset_id,"pose_frame":past_frame,"score_receipts":len(receipts),"reset_receipts":len(fresh["data"]["receipt_ids"])})
    require(sorted(e["id"] for e in many(host,"peer_left"))==ids and single(host,"exit")["code"]==0,"three-role teardown was not orderly")
    require(sum(len([v for v in q if v["event"]=="round1_intent_delivered_in_round2" and v["status"]==0]) for q in inputs)==1 and
            sum(len([v for v in q if v["event"]=="round1_result_delivered_in_round2" and v["status"]==0]) for q in inputs)==1,"delayed controls not sent by a real connected client")
    return {"main":MAIN,"observed_ids":ids,"rounds":repeats,"old_round_intents_discarded":1,"old_round_results_ignored":1,
            "within_round_old_intents_discarded":2,"same_enet_session":True,"third_round_started":False}


def verification(procs,logs,tmp):
    serial={}
    def send(i,*actions):
        serial[i]=serial.get(i,0)+1
        f=tmp/f"command{i}.json";new=f.with_suffix(".part")
        new.write_text(json.dumps({"seq":serial[i],"actions":actions}));new.replace(f)
    def await_data(f,what,timeout=12):
        return wait_for(procs,logs,f,what,timeout)
    def rows_for(rows,event,round_id):
        return [e for e in many(rows,event) if e["round_id"]==round_id]
    def last_body(rows,pid,round_id):
        moves=rows_for(rows[0],"authority_poses",round_id)
        return moves[-1]["positions"][str(pid)] if moves else {"feet":[0,0,9],"velocity":[0,0,0]}
    def stopped(rows,pid,round_id):
        accepted=[m for m in rows_for(rows[0],"authority_axes",round_id) if m["id"]==pid]
        return len(accepted)>=2 and accepted[-1]["axes"]==[0,0] and last_body(rows,pid,round_id)["velocity"]==[0,0,0]
    def hold_key(i,name,down,**kwargs):
        send(i,{"type":"key","key":name,"down":down,**kwargs})
    await_data(lambda r:all(many(x,"view_bound") for x in r[1:]),"both clients own cameras")
    rows=[events(f) for f in logs]
    idx={single(rows[i],"connected")["id"]:i for i in (1,2)}
    one,two=sorted(idx)
    for round_id,initiator in ((1,one),(2,two)):
        await_data(lambda r:all(rows_for(x,"view_bound",round_id) for x in r[1:]),f"both clients own fresh round {round_id} camera")
        for i in (1,2):send(i,{"type":"click"},{"type":"aim_other"})
        await_data(lambda r:all(any(e["remote_in_view"] and e["mouse_events"]>0 for e in rows_for(x,"client_poses",round_id)) for x in r[1:]),
                   f"both peers framed opposite avatar in round {round_id}")
        for i in (1,2):send(i,{"type":"look_forward"})
        await_data(lambda r:all(any(e["mouse_events"]>=2 for e in rows_for(x,"client_poses",round_id)) for x in r[1:]),"both cameras restored forward")
        if round_id==1:
            hold_key(idx[two],"D",True)
            await_data(lambda r:last_body(r,two,1)["feet"][0]>1.25,"round 1 right participant D")
            hold_key(idx[two],"D",False)
            await_data(lambda r:stopped(r,two,1),"round 1 non-scorer stopped")
        else:
            send(idx[one],{"type":"deliver_later"})
            await_data(lambda r:rows_for(r[0],"old_epoch_discarded",2),"deferred normal round 1 intent was filtered before new motion")
            initial=rows_for(events(logs[0]),"authority_poses",2)[-1]["tick"]
            await_data(lambda r:any(e["tick"]>=initial+12 and close_vec(e["positions"][str(one)]["feet"],[-.6,0,9]) and
                       close_vec(e["positions"][str(two)]["feet"],[.6,0,9]) for e in rows_for(r[0],"authority_poses",2)),
                       "stale input did not move either fresh body")
            hold_key(idx[two],"A",True)
            await_data(lambda r:last_body(r,two,2)["feet"][0]<.36,"right-slot authored detour around stock screen")
            hold_key(idx[two],"A",False)
            await_data(lambda r:stopped(r,two,2),"right seated owner reached walkable center stripe")
        hold_key(idx[initiator],"W",True,save_old=True)
        await_data(lambda r:last_body(r,initiator,round_id)["feet"][2]<-2.78,f"round {round_id} owner walked into EndCenter",14)
        hold_key(idx[initiator],"W",False)
        await_data(lambda r:all(any(m["data"]["session_phase"]=="ended" and m["data"]["winner"]==3-round_id
                   for m in rows_for(x,"objective",round_id)) for x in r),
                   f"round {round_id} identical score and checkpoint receipts",12)
    for i in (1,2):
        send(i,{"type":"quit"})
        procs[i].wait(timeout=8)
    procs[0].wait(timeout=8)
    return validate(logs)


def launch(args,manifest):
    require(sys.platform.startswith("linux"),"local launcher verifies sockets using Linux /proc")
    with tempfile.TemporaryDirectory(prefix="relay-receiving-") as name,contextlib.ExitStack() as scope:
        tmp=Path(name);project=tmp/"project";stage(manifest,project,args.workspace,args.project)
        if args.mode=="verify":
            d=project/"verify";d.mkdir()
            shutil.copyfile(ROOT/"verify/relay_native_driver.gd",d/"relay_native_driver.gd")
            (project/"override.cfg").write_text('[autoload]\nRelayNativeDriver="*res://verify/relay_native_driver.gd"\n')
        base_env=dict(os.environ)
        for key in ("HOME","XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            p=tmp/key;p.mkdir();base_env[key]=str(p)
        if not base_env.get("XAUTHORITY") and (Path.home()/".Xauthority").is_file():
            base_env["XAUTHORITY"]=str(Path.home()/".Xauthority")
        flag=tmp/"actual_loopback_audit_passed"
        base_env.update(RELAY_READY_FLAG=str(flag),GODOT_SILENCE_ROOT_WARNING="1")
        base_env.pop("RELAY_QA_COMMAND",None)
        reserved=[scope.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for _ in range(3)]
        for s in reserved:s.bind((HOST,0))
        ports=[s.getsockname()[1] for s in reserved]
        logs=[];ps=[];actual_binds=[];commands=[]
        try:
            for i,role in enumerate(["authority","client","client"]):
                reserved[i].close()
                path=tmp/f"process{i}.log";logs.append(path)
                options=[args.godot,"--path",str(project)]
                options+=["--headless"] if i==0 or args.mode=="verify" else ["--rendering-method","gl_compatibility","--audio-driver","Dummy","--resolution","960x540","--position",f"{40+i*55},{60+i*45}"]
                options+=["--",f"--role={role}",f"--port={ports[0]}"]
                if i:options.append(f"--bind-port={ports[i]}")
                env=base_env.copy()
                if args.mode=="verify" and i:env["RELAY_QA_COMMAND"]=str(tmp/f"command{i}.json")
                ps.append(subprocess.Popen(options,env=env,stdout=scope.enter_context(path.open("w")),stderr=subprocess.STDOUT));commands.append(options)
                wait_for(ps,logs,lambda r:many(r[i],"ready" if i==0 else "connected"),f"{role} became ready")
                bindings=kernel_udp(ps[-1].pid)
                require(bindings==[[HOST,ports[i]]],f"unexpected socket state for {role}")
                actual_binds.append({"role":role,"pid":ps[-1].pid,"bindings":bindings})
            flag.touch()
            if args.mode=="play":
                print("Relay local pilot: focus a window, click, WASD to move, Esc releases mouse. Close both windows to quit.",flush=True)
                while any(p.poll() is None for p in ps[1:]):time.sleep(.2)
                return None
            outcome=verification(ps,logs,tmp)
            require(all(p.returncode==0 for p in ps),"nonzero process exit")
            require(not any("ERROR:" in l.read_text(errors="replace") for l in logs),"Godot errors in process logs")
            return {"task":"G29","engine":single(events(logs[0]),"bound")["engine"],"invocations":[[v if v!=str(project) else "<clean-stage>" for v in c] for c in commands],
                    "actual_binds":actual_binds,"exit_codes":[p.returncode for p in ps],"summary":outcome,
                    "manifest_sha256":digest(ROOT/"source_manifest.json"),"test_driver_sha256":digest(ROOT/"verify/relay_native_driver.gd"),
                    "records":[events(l) for l in logs],"diagnostic_inputs":[diagnostic(l) for l in logs[1:]],
                    "limits":["source default game, not packaged export", "native inputs scripted by a disposable read-only override",
                              "no actual graphics capture, human play feel, arbitrary rematch count, combat, public host, or 20-player claim"]}
        finally:
            for p in ps:
                if p.poll() is None:p.terminate()
            for p in ps:
                try:p.wait(timeout=3)
                except subprocess.TimeoutExpired:p.kill();p.wait()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--workspace",type=Path,help="stage from pinned per-owner checkout paths in the manifest")
    group.add_argument("--project",type=Path,help="stage from an assembled manifest-matching project")
    parser.add_argument("--stage",type=Path,help="assemble production project only; never copy verification autoload")
    parser.add_argument("--mode",choices=("play","verify"),default="play")
    parser.add_argument("--godot",default=shutil.which("godot") or "godot")
    parser.add_argument("--report",type=Path)
    cfg=parser.parse_args();manifest=load_manifest()
    if cfg.stage:
        stage(manifest,cfg.stage,cfg.workspace,cfg.project)
        print(f"Staged {len(manifest['files'])} verified production files")
    else:
        result=launch(cfg,manifest)
        if result is not None:
            if cfg.report:
                cfg.report.parent.mkdir(parents=True,exist_ok=True)
                cfg.report.write_text(json.dumps(result,indent=2)+"\n")
            else: print(json.dumps(result["summary"],indent=2))
