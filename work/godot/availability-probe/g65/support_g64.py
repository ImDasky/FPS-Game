#!/usr/bin/env python3
"""Bounded native loopback availability fixture: one authority, two real clients."""
import argparse
import contextlib
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

HOST = "127.0.0.1"
SCENE = "res://tests/g64_live_availability.tscn"
DEFAULT = "res://receiving/relay_game.tscn"
MANIFEST = "4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0"
FENCES = [1,29,30,100,101,105,116]
INHERITED = {
    "g58_availability_view.gd": "a2df52c54edf05832850065e342470d84a1e3d8d6166837829960abe323c6493",
    "g50_eligibility_projection.gd": "b40f7cd8718999b936c389e9599344e68de4050ced9fb92687088f59ee689d18",
}


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entries(log, prefix="G64 "):
    if not log.is_file():
        return []
    return [json.loads(line[len(prefix):]) for line in log.read_text(errors="replace").splitlines(keepends=True)
            if line.startswith(prefix) and line.endswith("\n")]


def all_events(rows, name):
    return [row for row in rows if row["event"] == name]


def one(rows, name):
    subset = all_events(rows, name)
    require(len(subset) == 1, f"expected one {name}, got {len(subset)}")
    return subset[0]


def check_source(root):
    manifest = root / "source_manifest.json"
    require(digest(manifest) == MANIFEST, "G44 manifest changed")
    files=json.loads(manifest.read_text())["files"]
    require(len(files)==18 and all(digest(root/"game"/file["path"])==file["sha256"] for file in files),
            "G44 source bytes changed")
    require(all(digest(root/"game/tests"/p)==sha for p,sha in INHERITED.items()),"G50/G58 inheritance changed")
    return {n:digest(root/"game/tests"/n) for n in ("g64_live_availability.gd","g64_live_availability.tscn")}


def kernel_udp(pid):
    proc=Path(f"/proc/{pid}")
    inodes=set()
    for fd in (proc/"fd").iterdir():
        try:
            value=os.readlink(fd)
        except FileNotFoundError:
            continue
        if value.startswith("socket:["):
            inodes.add(value[8:-1])
    matches=[]
    for proto in ("udp","udp6"):
        path=proc/"net"/proto
        if not path.is_file():
            continue
        for row in path.read_text().splitlines()[1:]:
            cols=row.split()
            if len(cols)<10 or cols[9] not in inodes:
                continue
            dst, port=cols[1].split(":")
            packed=b"".join(bytes.fromhex(dst[i:i+8])[::-1] for i in range(0,len(dst),8))
            ip=ipaddress.ip_address(packed)
            if ip.version==6 and ip.ipv4_mapped is not None:
                ip=ip.ipv4_mapped
            matches.append([str(ip),int(port,16)])
    return sorted(matches)


def verify(disposables, binds, logs):
    host,*client=[entries(path) for path in logs]
    game_host,*game_clients=[entries(path,"G25 ") for path in logs]
    require([p.returncode for p in disposables]==[0,0,0], "normal closes did not finish")
    require(all("ERROR:" not in log.read_text(errors="replace") for log in logs), "Godot engine error")
    require(len({p["pid"] for p in binds})==3 and all(p["bind"][0][0]==HOST and len(p["bind"])==1 for p in binds),
            "did not use only three dedicated normal loopback sockets")
    for rows in [game_host,*game_clients]:
        boot=one(rows,"bound")
        require(boot["main"]==SCENE and boot["configured_main"]==DEFAULT,
                "isolated test scene or unchanged default identity was lost")
    ids=sorted(one(rows,"connected")["id"] for rows in game_clients)
    require(len(set(ids))==2 and ids[0]>1,"two real participants required")
    roster=one(host,"authority_roster")
    target,other=roster["target"],roster["other_actor"]
    require([target,other]==ids and [s["team"] for s in roster["seats"]]==[1,2],
            "planned real Ready order not exercised")
    require([s["spawn"] for s in roster["seats"]]==[[0.600000023841858,0,9],[-0.600000023841858,0,9]],
            "actual G44 authored markers differed")
    born=one(host,"abstract_authority_pause")
    back=one(host,"abstract_authority_return")
    require(born["tick"]==30 and back["tick"]==101 and born["id"]==back["id"]==target and
            born["target_removed_from_motion"] and born["old_intent_cleared"] and back["neutral"] and
            back["epoch"]>born["epoch_before"] and back["other_epoch"]==born["other_epoch"],
            "abstract authority transition failed")
    old=one(host,"stale_route_ignored")
    require(old["tick"]==101 and old["id"]==target and old["old_epoch"]==born["epoch_before"] and
            old["current_epoch"]==back["epoch"] and old["target_axes_still_zero"],
            "retained prior actor sample did not traverse the real authority epoch guard")
    require(not all_events(game_host,"award"),"an unavailable actor could score")
    sent={e["tick"]:e["state"] for e in all_events(host,"availability_fence_sent")}
    require(sorted(sent)==FENCES,"wrong authority readiness fences")
    require(sent[29]["score"]["team1_present"]==1 and sent[29]["score"]["hold_ticks"]>0,
            "missing real pre-absence native objective sample")
    for tick in (30,100):
        block=sent[tick]
        require(block["seats"][0]["pose"] is None and block["seats"][0]["kind"]=="unavailable" and
                block["score"]["team1_present"]==block["score"]["hold_ticks"]==block["score"]["winner"]==0,
                "absent actor had pose or scored on an acknowledged boundary")
    require(sent[101]["seats"][0]["pose"]==back["pose"] and back["pose"]==roster["seats"][0]["spawn"] and sent[101]["seats"][0]["kind"]=="returned",
            "new target pose was not the genuine authored start")
    echoes=all_events(host,"authority_availability_echo")
    for tick in FENCES:
        pair=[x for x in echoes if x["logical_tick"]==tick]
        require(sorted(x["id"] for x in pair)==ids and sorted(x["count"] for x in pair)==[1,2],f"both independent receipts not matched: {tick}")
    observed=[]
    for rows in client:
        state=one(rows,"bound_view")
        me=state["id"]
        require(me in ids and state["seen_roster"]==roster["seats"],"client initial immutable roster differs")
        receipts=all_events(rows,"client_availability_receipt")
        require([r["seen"]["tick"] for r in receipts]==FENCES and all(r["id"]==me for r in receipts),"client did not acknowledge the owned logical fences")
        anchors={member["peer_id"]:member["anchor_id"] for member in receipts[0]["seen"]["views"]}
        for row in receipts:
            slice_=row["seen"]
            corresponding=sent[slice_["tick"]]
            require(slice_["score"]==corresponding["score"] and slice_["score_frame_count"]==slice_["tick"] and
                    slice_["roster_revision"]==roster["revision"] and len(slice_["views"])==2 and
                    {r["peer_id"]: r["anchor_id"] for r in slice_["views"]}==anchors,
                    "native client changed roster/score/camera relation")
            for replica, peer in zip(slice_["views"],corresponding["seats"],strict=True):
                require(replica["team"]==peer["team"] and replica["pose"]==peer["pose"] and
                        replica["epoch"]==peer["epoch"] and replica["visible"]==(peer["kind"]!="unavailable"),
                        "native replica data did not match its authoritative availability")
                if replica["peer_id"]==me:
                    require(slice_["local_team"]==peer["team"] and slice_["camera_current"]==replica["visible"],
                            "camera changed owner during absence")
        end=one(rows,"terminal_roster")
        require(end["ids"]==[] and end["last_view_tick"]==116,"client did not observe ordinary terminal teardown")
        observed.append({"peer_id":me,"team":state["team"],"own_visible_during_pause":next(x["seen"]["camera_current"] for x in receipts if x["seen"]["tick"]==30),
                         "return_pose":next(x["seen"]["views"][0]["pose"] for x in receipts if x["seen"]["tick"]==101),"receipt_ticks":FENCES})
    done=one(host,"verified_round_done")
    require(done["frames"]==116 and done["absent_frames"]==71 and done["stale_epoch_rejected"] and sorted(done["both_final_echoes"])==ids and len(echoes)==2*len(FENCES),
            "not every versioned native tick and fence completed")
    require(sorted(e["id"] for e in all_events(game_host,"removed"))==ids,"G08 did not retire both bodies")
    return {"scene":SCENE,"configured_default_unchanged":DEFAULT,"round_id":sent[1]["round_id"],
            "authority_ticks":116,"no_pose_ticks":71,"matched_echoes":len(echoes),"clients":observed,
            "target_epoch":[born["epoch_before"],back["epoch"]],"other_epoch":back["other_epoch"],
            "active_roster_revision":roster["revision"],"return_position":back["pose"],"actual_old_sample_ignored":True,
            "real_pretick_hold":sent[29]["score"]["hold_ticks"],"same_accepted_teams":True,"score_awards":0,
            "final_native_pose":one(host,"last_native_poses")}


def launch(godot, root):
    pins=check_source(root)
    with tempfile.TemporaryDirectory(prefix="relay-g64-") as name, contextlib.ExitStack() as stack:
        scratch=Path(name)
        base=os.environ.copy()
        for key in ("HOME","XDG_DATA_HOME","XDG_CONFIG_HOME","XDG_CACHE_HOME","XDG_RUNTIME_DIR"):
            p=scratch/key
            p.mkdir(mode=0o700)
            base[key]=str(p)
        holds=[stack.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for _ in range(3)]
        for hold in holds:hold.bind((HOST,0))
        ports=[hold.getsockname()[1] for hold in holds]
        ready=[scratch/f"ready{i}" for i in range(3)]
        quit_flag=scratch/"normal_client_close"
        procs=[];logs=[];binds=[];invocations=[]
        def until(needed, label, seconds=10):
            end=time.monotonic()+seconds
            while time.monotonic()<end:
                if needed():return
                if any(p.poll() is not None for p in procs):break
                time.sleep(.02)
            tails="\n".join(log.read_text(errors="replace")[-3600:] for log in logs)
            raise RuntimeError(label+"\n"+tails)
        try:
            for i,role in enumerate(("authority","client","client")):
                path=scratch/f"process{i}.log";logs.append(path)
                holds[i].close()
                env={**base,"RELAY_READY_FLAG":str(ready[i]),"G64_QUIT_FLAG":str(quit_flag)}
                argv=[godot,"--headless","--path",str(root/"game"),SCENE,"--",f"--role={role}",f"--port={ports[0]}"]
                if i:argv.append(f"--bind-port={ports[i]}")
                procs.append(subprocess.Popen(argv,env=env,stdout=stack.enter_context(path.open("w")),stderr=subprocess.STDOUT))
                invocations.append([p if p!=str(root/"game") else "<isolated-fixture>" for p in argv])
                until(lambda: all_events(entries(path,"G25 "),"connected" if i else "ready"), f"native {role} did not start")
                bind=kernel_udp(procs[-1].pid)
                require(bind==[[HOST,ports[i]]],f"unexpected {role} socket {bind}")
                binds.append({"role":role,"pid":procs[-1].pid,"bind":bind})
            seats={i:one(entries(logs[i],"G25 "),"connected")["id"] for i in (1,2)}
            lower,higher=sorted(seats,key=seats.get)
            ready[lower].touch()
            until(lambda:len(all_events(entries(logs[0],"G25 "),"lobby_admitted"))==1,"first ordinary Ready did not reserve the seat")
            require(not all_events(entries(logs[0],"G25 "),"spawn"),"one admitted seat unexpectedly spawned")
            ready[higher].touch()
            until(lambda:all(all_events(entries(l),"terminal_roster") for l in logs),"two native clients did not complete availability receipts",12)
            quit_flag.touch()
            for p in procs:p.wait(timeout=5)
            info=verify(procs,binds,logs)
            require(pins==check_source(root),"source fixture was changed during run")
            return {"task":"G64","g44_manifest_sha256":MANIFEST,"g50_g58_inputs":INHERITED,"fixture_sha256":pins,
                    "invocations":invocations,"audit_loopback_binds":binds,"exit_codes":[p.returncode for p in procs],
                    "summary":info,"records":[entries(log) for log in logs],
                    "scope":"isolated Godot ENet source fixture only; normal peer transport and test-only authority event/receipt; no default, packages, WAN, hardware, human or combat proof"}
        finally:
            for process in procs:
                if process.poll() is None:process.terminate()
            for process in procs:
                try:process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill();process.wait()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot",default="godot")
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument("--report",type=Path,required=True)
    opt=parser.parse_args()
    if opt.report.exists():parser.error("choose a new report path")
    outcome=launch(opt.godot,opt.root)
    opt.report.parent.mkdir(parents=True,exist_ok=True)
    with opt.report.open("x",encoding="utf-8") as report:
        json.dump(outcome,report,indent=2,sort_keys=True)
        report.write("\n")
    print(json.dumps(outcome["summary"],sort_keys=True))
