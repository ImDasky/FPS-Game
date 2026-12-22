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
    qa=[diagnostic(x) for x in logs[1:]]
    ids=sorted(single(r,"connected")["id"] for r in clients)
    require(len(ids)==len(set(ids))==2,"not two real IDs")
    require(all(single(r,"bound")["main"]==single(r,"bound")["configured_main"]==MAIN for r in [host,*clients]),"did not launch configured default scene")
    starter=single(host,"ready")
    require(starter["map"]=="res://scenes/relay_slice.tscn" and close_vec(starter["objective"],[0,0,-3.1]),"wrong receiving objective")
    slots={r["id"]:r for r in many(host,"spawn")}
    require(list(slots)==ids and all(slots[k]["slot"]==i for i,k in enumerate(ids)),"2 assigned slots not stable")
    for i,idx in enumerate(ids):
        require(close_vec(slots[idx]["pose"],[-.6 if i==0 else .6,0,9]),"wrong authored start")
    seqs=[many(host,"authority_poses"),*(many(c,"client_poses") for c in clients)]
    require(all(len(x)>10 for x in seqs),"not enough pose evidence")
    pre=single(host,"award")
    score=pre["data"]
    require(score["winner"]==2 and score["score_team2"]==1 and score["score_team1"]==0 and score["hold_ticks"]>=60,"missing single real objective")
    require(abs(pre["positions"][str(ids[0])]["feet"][0]) <= .65001 and abs(pre["positions"][str(ids[0])]["feet"][2]+3.1)<=.55001 and pre["positions"][str(ids[0])]["grounded"],"award has no physical settled scorer in zone")
    require(pre["positions"][str(ids[1])]["feet"][0]>.95 and abs(pre["positions"][str(ids[1])]["feet"][2]-9)<.01,"second owner did not exercise and remain separate")
    initial=seqs[0][0]["positions"]
    idle_walk=[r["positions"][str(ids[1])]["feet"] for r in seqs[0] if r["positions"][str(ids[0])]["feet"][2]<8.7 and r["tick"]<=score["server_tick"]]
    require(idle_walk and all(close_vec(q,idle_walk[0]) for q in idle_walk),"incorrect cross-body movement")
    require(close_vec(initial[str(ids[0])]["feet"],slots[ids[0]]["pose"]),"capture route did not start at left marker")
    unique_input={x:[] for x in ids}
    for inp in many(host,"authority_axes"):unique_input[inp["id"]].append(inp["axes"])
    require(len(unique_input[ids[0]])==2 and abs(unique_input[ids[0]][0][0])<.001 and unique_input[ids[0]][0][1]>.999 and unique_input[ids[0]][1]==[0,0],"left turn/forward/release not derived from own source input")
    require(len(unique_input[ids[1]])==2 and unique_input[ids[1]][0][0]>.999 and abs(unique_input[ids[1]][0][1])<.001 and unique_input[ids[1]][1]==[0,0],"right control tied to wrong owner")
    require(sorted(r["id"] for r in many(host,"score_receipt"))==ids and all(r["data"]==score for r in many(host,"score_receipt")),"two exact score receipts missing")
    applied=single(host,"reset_applied")
    reset=single(host,"reset_confirmed")
    require(reset["data"]["receipt_ids"]==ids and reset["data"]["normal_movement_steps"]==0,"two exact checkpoint acknowledgements missing")
    require(reset["data"]["frame"]==applied["data"]["frame"] and reset["data"]["id"]==applied["data"]["id"] if "id" in reset["data"] else reset["data"]["reset_id"]==applied["data"]["reset_id"],"checkpoint wrote multiple IDs")
    require(all(reset["data"]["epochs"][str(k)] > applied["data"]["previous_epochs"][str(k)] for k in ids),"epochs did not advance")
    stale=single(host,"old_epoch_discarded")
    require(stale["id"]==ids[0] and stale["previous"]==applied["data"]["previous_epochs"][str(ids[0])] and stale["current"]==applied["data"]["epochs"][str(ids[0])],"old normal input wasn't rejected after reset")
    for idx in ids:
        b=reset["positions"][str(idx)]
        require(close_vec(b["feet"],slots[idx]["pose"]) and close_vec(b["velocity"],[0,0,0],.0001),"checkpoint changed spawn or velocity")
    terminal=[r["data"] for r in many(host,"objective") if r["data"]["session_phase"]=="ended"]
    require(len(terminal)==1 and terminal[0]["winner"]==score["winner"] and terminal[0]["teams"]==[],"terminal authority score/roster wrong")
    host_timeline=[r["data"] for r in many(host,"objective")]
    require([r["objective_phase"] for r in host_timeline]==["neutral","holding","captured","captured"],"objective path missing transition")
    require(sorted(r["id"] for r in many(host,"removed"))==ids and sorted(r["id"] for r in many(host,"peer_left"))==ids and single(host,"exit")["code"]==0,"authority did not cleanly leave")
    for i,client in enumerate(clients):
        me=single(client,"connected")["id"];other=ids[1-ids.index(me)]
        vb=single(client,"view_bound")
        require(vb["local_id"]==me and vb["remote_id"]==other and ("PeerView_"+str(me)+"/LocalView/FirstPersonCamera") in vb["camera"],"wrong first person hierarchy")
        require(vb["remote_style"]==("coral" if other==ids[0] else "teal") and vb["remote_meshes"]==(7 if other==ids[0] else 8),"remote representation not distinct")
        require(all(x["camera_matches_root"] and x["remote_visible"] and close_vec(x["eye"],[x["self"][0],x["self"][1]+1.55,x["self"][2]]) for x in seqs[i+1]),"camera disconnected or showed own mesh instead")
        require(any(x["remote_in_view"] and x["mouse_events"]>0 for x in seqs[i+1]),"client could not frame actual opposite body via native mouse")
        view=single(client,"reset_visible")
        require(view["id"]==me and view["camera_owned"] and view["held_inputs"]==0 and view["data"]["poses"]==reset["data"]["poses"],"client reset did not stay owned/neutral")
        require([x["data"] for x in many(client,"objective")]==host_timeline,"client saw different objective")
        require(len([x for x in many(client,"session") if x["phase"]=="ENDED" and x["ids"]==[]])==1,"terminal session outstanding")
        require([x["event"] for x in qa[i]].count("quit")==1,"client quit not observed")
    return {"main":MAIN,"observed_ids":ids,"objective_tick":score["server_tick"],"round_winner":score["winner"],
            "active_sender_receipts":len(ids),"checkpoint_frame":reset["data"]["frame"],"old_epoch_discards":1,
            "native_keys":"D then W, normal local G21 events","next_round_started":False}


def verification(procs,logs,tmp):
    serial={}
    def send(i,*actions):
        serial[i]=serial.get(i,0)+1
        f=tmp/f"command{i}.json";new=f.with_suffix(".part")
        new.write_text(json.dumps({"seq":serial[i],"actions":actions}));new.replace(f)
    def await_data(f,what,timeout=12,allow_exit=False):
        return wait_for(procs,logs,f,what,timeout,allow_exit)
    aim={"type":"aim_other"}
    restore={"type":"look_forward"}
    view_pair=await_data(lambda r:all(many(x,"view_bound") for x in r[1:]),"both clients own cameras")
    for i in (1,2):send(i,{"type":"click"},aim)
    await_data(lambda r:all(any(e["remote_in_view"] and e["mouse_events"]>0 for e in many(x,"client_poses")) for x in r[1:]),"both peers can see opposite avatar geometry")
    for i in (1,2):send(i,restore)
    await_data(lambda r:all(any(e["mouse_events"]>=2 for e in many(x,"client_poses")) for x in r[1:]),"both camera yaw settings restored")
    rows=[events(f) for f in logs]
    ids={single(rows[i],"connected")["id"]:i for i in (1,2)}
    one,two=sorted(ids)
    send(ids[two],{"type":"key","key":"D","down":True})
    def last_body(rows, pid):
        moves=many(rows[0],"authority_poses")
        return moves[-1]["positions"][str(pid)] if moves else {"feet":[0,0,0],"velocity":[0,0,0]}
    await_data(lambda r:last_body(r,two)["feet"][0] > 1.25,"D moved only right participant")
    send(ids[two],{"type":"key","key":"D","down":False})
    def stopped(rows,pid):
        a=[m for m in many(rows[0],"authority_axes") if m["id"]==pid]
        return len(a)>=2 and a[-1]["axes"]==[0,0] and last_body(rows,pid)["velocity"]==[0,0,0]
    await_data(lambda r:stopped(r,two),"right participant stopped")
    send(ids[one],{"type":"key","key":"W","down":True,"save_old":True})
    await_data(lambda r:last_body(r,one)["feet"][2] < -2.78,"left participant walked from marker into actual objective",14)
    send(ids[one],{"type":"key","key":"W","down":False})
    await_data(lambda r:all(any(m["data"]["session_phase"]=="ended" and m["data"]["winner"]==2 for m in many(x,"objective")) for x in r),"authority and clients agree on score and checkpoint then end",12)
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
            return {"task":"G25","engine":single(events(logs[0]),"bound")["engine"],"invocations":[[v if v!=str(project) else "<clean-stage>" for v in c] for c in commands],
                    "actual_binds":actual_binds,"exit_codes":[p.returncode for p in ps],"summary":outcome,
                    "manifest_sha256":digest(ROOT/"source_manifest.json"),"test_driver_sha256":digest(ROOT/"verify/relay_native_driver.gd"),
                    "records":[events(l) for l in logs],"diagnostic_inputs":[diagnostic(l) for l in logs[1:]],
                    "limits":["source default game, not packaged export", "native inputs scripted by a disposable read-only override",
                              "no actual graphics capture, human play feel, rematch, combat, public host, or 20-player claim"]}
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
