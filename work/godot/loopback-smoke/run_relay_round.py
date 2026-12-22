#!/usr/bin/env python3
"""Compose G08 from a clean, read-only copy of named G07 resources. Never touch the input project."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time

from run_smoke import kernel_udp_bindings, require, LOOPBACK

ROOT = Path(__file__).resolve().parent
FILES = ("player/relay_player.gd", "player/relay_player.tscn", "scenes/relay_slice.tscn")
POSITIONS = [[-0.6, 0., 9.], [0.6, 0., 9.]]  # From actual G03 start markers, intentionally not balanced team spawns.


def records(path):
    return [json.loads(x[4:]) for x in path.read_text(errors="replace").splitlines() if x.startswith("G08 ")]


def wait_for(proc, log, name):
    until = time.monotonic() + 12
    while time.monotonic() < until:
        if any(x["event"] == name for x in records(log)): return
        if proc.poll() is not None: break
        time.sleep(.02)
    raise RuntimeError(f"{name} missing: {log.read_text(errors='replace')[-4000:]}")


def select(rows, event):
    return [r for r in rows if r["event"] == event]


def single(rows, event):
    matches = select(rows, event)
    require(len(matches) == 1, f"expected one {event}")
    return matches[0]


def approx_vec(actual, ref, tol=.002):
    return len(actual) == len(ref) and all(abs(x-y) <= tol for x,y in zip(actual,ref))


def check(all_rows):
    authority, *clients = all_rows
    ids = sorted(single(rows, "connected")["id"] for rows in clients)
    require(len(set(ids)) == 2 and ids[0]>1, "two unique client IDs required")
    spawns = select(authority,"spawn")
    require([(r["id"],r["slot"],r["class"]) for r in spawns] == [(ids[0],0,"CharacterBody3D"),(ids[1],1,"CharacterBody3D")], "server body assignments incorrect")
    require(all(approx_vec(r["at"],p) for r,p in zip(spawns, POSITIONS)), "not on authored start markers")
    for i, rows in enumerate(all_rows):
        require(single(rows,"exit")["code"] == 0, f"process {i} exit")
        states=select(rows,"state")
        accepted=[r for r in states if r["phase"]=="ACTIVE"]
        ended=[r for r in states if r["phase"]=="ENDED"]
        require(len(accepted)==len(ended)==1 and accepted[0]["ids"]==ids and ended[0]["ids"]==[], "bad active/end state")
        require(states.index(accepted[0]) < states.index(ended[0]), "end preceded active")
        require(len(accepted[0]["positions"])==2 and all(approx_vec(a,b) for a,b in zip(accepted[0]["positions"],POSITIONS)), "replicated positions wrong")
    settled=single(authority,"settled")
    require(settled["same_floor_ticks"]>=10 and [a["id"] for a in settled["bodies"]] == ids, "grounded history missing")
    for actor, start in zip(settled["bodies"],POSITIONS):
        require(actor["on_floor"] and approx_vec(actor["feet"],start,.01), "body failed to ground at assigned marker")
    for tag in ("removed","left"):
        require(sorted(r["id"] for r in select(authority,tag))==ids, f"incomplete cleanup: {tag}")
    return ids


def main(godot, pilot):
    with tempfile.TemporaryDirectory(prefix="g08-round-") as tmp:
        tmp=Path(tmp)
        project=tmp/"project"; project.mkdir()
        shutil.copyfile(ROOT/"project.godot",project/"project.godot")
        shutil.copytree(ROOT/"authority_prep",project/"authority_prep",ignore=shutil.ignore_patterns("*.uid"))
        hashes={}
        for name in FILES:
            target=project/name; target.parent.mkdir(exist_ok=True)
            shutil.copyfile(pilot/name,target); hashes[name]=hashlib.sha256(target.read_bytes()).hexdigest()
        env={**os.environ}
        for name in ("HOME","XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            d=tmp/name; d.mkdir(); env[name]=str(d)
        flag=tmp/"loopback-audited"; env["G08_START_FLAG"]=str(flag); env["GODOT_SILENCE_ROOT_WARNING"]="1"
        unit=subprocess.run([godot,"--headless","--path",str(project),"--script","res://authority_prep/session_unit.gd"],text=True,capture_output=True,env=env,timeout=20)
        require(unit.returncode==0 and "ERROR:" not in unit.stdout+unit.stderr, f"unit failure: {unit.stdout}\n{unit.stderr}")
        unit_rows=[json.loads(r[len("G08_UNIT "):]) for r in unit.stdout.splitlines() if r.startswith("G08_UNIT ")]
        require(len(unit_rows)==1 and unit_rows[0]["total"]>=19 and unit_rows[0]["failed"]==0,"missing component evidence")
        ps=[]; logs=[]; binds=[]
        with contextlib.ExitStack() as stack:
            try:
                socks=[stack.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for _ in range(3)]
                for s in socks: s.bind((LOOPBACK,0))
                ports=[s.getsockname()[1] for s in socks]
                for i,role in enumerate(["authority","client","client"]):
                    socks[i].close()
                    logs.append(tmp/f"{i}.log"); log=stack.enter_context(logs[i].open("w"))
                    args=[godot,"--headless","--path",str(project),"res://authority_prep/relay_round_smoke.tscn",
                          "--",f"--role={role}",f"--port={ports[0]}"]
                    if i: args.append(f"--bind-port={ports[i]}")
                    proc=subprocess.Popen(args,env=env,stdout=log,stderr=subprocess.STDOUT); ps.append(proc)
                    wait_for(proc,logs[i],"connected" if i else "ready")
                    actual=kernel_udp_bindings(proc.pid)
                    require(actual==[[LOOPBACK,ports[i]]], f"unexpected UDP bindings: {actual}")
                    binds.append({"role":role,"pid":proc.pid,"bound":actual})
                flag.touch()
                for p in ps: p.wait(timeout=29)
                raw=[p.read_text(errors="replace") for p in logs]
                require(all(p.returncode==0 for p in ps) and not any("ERROR:" in i for i in raw),"engine failure:\n"+"\n".join(raw)[-16000:])
                rows=[records(p) for p in logs]; ids=check(rows)
                return {"task":"G08-prep","engine":single(rows[0],"ready")["engine"],"source_sha256":hashes,
                        "scope":"headless source-composed pilot, three independent processes, first-person bodies on authority; only lifecycle transforms on clients",
                        "participant_ids":ids,"process_binds":binds,"process_exit_codes":[p.returncode for p in ps],
                        "state_unit":unit_rows[0], "events":rows,
                        "limits":["not packaged exports, coordinated movement, team policy, objective, full match or capacity evidence","not a production gate acceptance"]}
            finally:
                for p in ps:
                    if p.poll() is None: p.terminate()
                for p in ps:
                    try: p.wait(timeout=3)
                    except subprocess.TimeoutExpired: p.kill();p.wait()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot",type=Path,required=True,help="read-only copy of G07, containing player/ and scenes/")
    p.add_argument("--godot",default=shutil.which("godot") or "godot")
    p.add_argument("--report",type=Path)
    a=p.parse_args(); out=json.dumps(main(a.godot,a.pilot),indent=2)+"\n"
    if a.report:
        a.report.parent.mkdir(parents=True,exist_ok=True); a.report.write_text(out)
    else: print(out,end="")
