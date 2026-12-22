#!/usr/bin/env python3
"""G16: two real client inputs mapped to their own G04 player bodies, on an isolated G07 copy."""
import argparse
import contextlib
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile

from run_smoke import kernel_udp_bindings, require, LOOPBACK
from run_relay_round import FILES, approx_vec, wait_for, records, single, select
ROOT = Path(__file__).resolve().parent


def validate(rows):
    authority,*clients=rows
    ids=sorted(single(c,"connected")["id"] for c in clients)
    require(len(set(ids))==2 and ids[0]>1,"distinct client participants missing")
    verify_roles=(["authority","client","client"])
    for role,logs in zip(verify_roles,rows):
        require(all(e["role"]==role for e in logs) and single(logs,"exit")["code"]==0,"process failed")
        states=select(logs,"state")
        require([s["ids"] for s in states if s["phase"]=="ACTIVE"]==[ids] and [s["ids"] for s in states if s["phase"]=="ENDED"]==[[]],"wrong lifecycle state")
    require([r["id"] for r in select(authority,"spawn")]==ids,"unexpected server bodies")
    expect_axes={ids[0]:[[0,1],[0,0]],ids[1]:[[1,0],[0,0]]}
    inputs=select(authority,"input_applied")
    for logs in clients:
        client_id=single(logs,"connected")["id"]
        local=select(logs,"local_axes")
        require(len(local)==2 and all(x["id"]==client_id for x in local),"client input identity mismatch")
        require([e["axes"] for e in local]==expect_axes[client_id],"client input trial missing")
        require([e["axes"] for e in inputs if e["id"]==client_id]==expect_axes[client_id],"authority input owner mismatch")
    phases=select(authority,"phase_end"); starts=select(authority,"phase_start")
    require(len(phases)==len(starts)==2, "missing directional trial")
    final=None
    distances=[]
    for i,(a,b) in enumerate(zip(starts,phases)):
        require(b["actor"]==a["actor"]==ids[i] and a["index"]==b["index"]==i and a["at_tick"]<b["at_tick"] and b["both_grounded"],"bad phase markers")
        require(a["start"]==b["start"],"start markers differ")
        if final: require(a["start"]==final,"discontinuous next phase")
        start,end = b["start"],b["end"]
        require([p[0] for p in start]==[p[0] for p in end]==ids,"pose owner mismatch")
        require(approx_vec(start[1-i][1:],end[1-i][1:],.002),"inactive participant moved")
        d=[x-y for x,y in zip(end[i][1:],start[i][1:])]
        travel= -d[2] if i==0 else d[0]
        require(.40 <= travel <= 3.0 and abs(d[1])<=.01 and abs(d[0 if i==0 else 2])<=.002,"wrong active trajectory")
        distances.append(travel)
        final=end
    end=single(authority,"movement_settled")
    require([x["id"] for x in end["bodies"]]==ids and all(x["on_floor"] for x in end["bodies"]),"final grounding missing")
    require(all(approx_vec(x["feet"], y[1:],.001) for x,y in zip(end["bodies"],final)), "authority final feet differ")
    for logs in clients:
        v=single(logs,"view_final")
        require(v["frame"]==end["frame"] and v["count"]>=2 and v["local_id"]==single(logs,"connected")["id"], "client missing final fence")
        require([p[0] for p in v["poses"]]==ids and all(approx_vec(p[1:],q[1:],.001) for p,q in zip(v["poses"],final)), "client final positions differ")
    for tag in ("removed","left"):
        require(sorted(r["id"] for r in select(authority,tag))==ids, "terminal cleanup missing")
    return {"distinct_ids":ids,"first_forward_m":distances[0],"second_right_m":distances[1],
            "held_other_threshold_m":.002,"runtime_ticks":end["ticks"],"final_frame":end["frame"]}


def main(godot,pilot):
    with tempfile.TemporaryDirectory(prefix="g16-") as name, contextlib.ExitStack() as stack:
        tmp=Path(name); project=tmp/"project"; project.mkdir()
        shutil.copyfile(ROOT/"project.godot",project/"project.godot")
        for directory in ("authority_prep","movement_probe"):
            shutil.copytree(ROOT/directory,project/directory,ignore=shutil.ignore_patterns("*.uid"))
        hashes={}
        for name in FILES:
            target=project/name; target.parent.mkdir(exist_ok=True)
            shutil.copyfile(pilot/name,target);hashes[name]=hashlib.sha256(target.read_bytes()).hexdigest()
        env=dict(os.environ)
        for key in ("HOME","XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            d=tmp/key; d.mkdir();env[key]=str(d)
        flag=tmp/"local-sockets-verified"
        env.update(G08_START_FLAG=str(flag),GODOT_SILENCE_ROOT_WARNING="1")
        ps=[];logs=[];observations=[]
        try:
            socks=[stack.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for _ in range(3)]
            for s in socks:s.bind((LOOPBACK,0))
            ports=[s.getsockname()[1] for s in socks]
            for i,role in enumerate(["authority","client","client"]):
                socks[i].close(); logs.append(tmp/f"{i}.log"); out=stack.enter_context(logs[i].open("w"))
                cmd=[godot,"--headless","--path",str(project),"res://movement_probe/relay_movement_smoke.tscn",
                     "--",f"--role={role}",f"--port={ports[0]}"] + ([f"--bind-port={ports[i]}"] if i else [])
                p=subprocess.Popen(cmd,env=env,stdout=out,stderr=subprocess.STDOUT);ps.append(p)
                wait_for(p,logs[i],"connected" if i else "ready")
                bound=kernel_udp_bindings(p.pid);require(bound==[[LOOPBACK,ports[i]]],f"bad UDP binding: {bound}")
                observations.append({"role":role,"pid":p.pid,"bound":bound})
            flag.touch()
            for p in ps:p.wait(timeout=30)
            raw=[l.read_text(errors="replace") for l in logs]
            require(all(p.returncode==0 for p in ps) and not any("ERROR:" in x for x in raw), "engine failed:\n"+"\n".join(raw)[-16000:])
            rows=[records(l) for l in logs]; summary=validate(rows)
            # Change only the *stored* trace to ensure a broken ownership result cannot pass.
            control=copy.deepcopy(rows)
            select(control[0],"phase_end")[0]["end"][1][1]+=.20
            try:validate(control)
            except ValueError as e:require(str(e)=="inactive participant moved","control was rejected for the wrong reason")
            else:raise AssertionError("inactive movement control went undetected")
            return {"task":"G16","engine":single(rows[0],"ready")["engine"],"source_sha256":hashes,
                    "summary":summary,"binds":observations,"exit_codes":[p.returncode for p in ps],"events":rows,
                    "planted_control":"separately modified offline inactive-body position rejected",
                    "limits":["scripted axis gestures, same-host headless peers and source project","no live people, packaged exports, prediction, correction, WAN, sensitivity, load or production security claim","no cross-round input sequence or G13 checkpoint integration yet"]}
        finally:
            for p in ps:
                if p.poll() is None:p.terminate()
            for p in ps:
                try:p.wait(timeout=3)
                except subprocess.TimeoutExpired:p.kill();p.wait()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--pilot",type=Path,required=True)
    p.add_argument("--godot",default=shutil.which("godot") or "godot");p.add_argument("--report",type=Path)
    a=p.parse_args();out=json.dumps(main(a.godot,a.pilot),indent=2)+"\n"
    if a.report:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(out)
    else:print(out,end="")
