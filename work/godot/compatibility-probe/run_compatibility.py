#!/usr/bin/env python3
"""G57 detached normal loopback compatibility check before ordinary Godot Ready."""
from __future__ import annotations
from contextlib import ExitStack
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time

ROOT=Path(__file__).resolve().parent
G44="4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0"
ENGINE="4.8.stable.official.6b1d9928d"
LIMITS={"live_engines":3,"sum_rss_mib":640,"wall_s":38}
HELPER_PIN="f3cc22488c75b5eed192b7d820dc9305faaa42c19aeff61cc9cdbdf81bbcfd69"
STARTS={"scenes/relay_slice.tscn":"5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27",
        "player/relay_player.tscn":"6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6",
        "player/relay_player.gd":"1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a",
        "authority_prep/relay_session.gd":"3bbbcd00f66f44aa7f553827d40760d3d883a6d80a53caaca8a6f0f7f5b9fb65",
        "lobby/admission_ledger.gd":"24021458144ff07423349c6819b4d225f333b6fd9478c5d146b898a163bea1ba"}
HOST="127.0.0.1"


def require(ok,why):
    if not ok:raise RuntimeError(why)


def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


def rows(log):
    if not log.exists():return []
    return [json.loads(line[4:]) for line in log.read_text(errors="replace").splitlines(keepends=True)
            if line.startswith("G57 ") and line.endswith("\n")]


def many(rows,event):
    return [v for v in rows if v["event"]==event]


def one(rows,event):
    data=many(rows,event)
    require(len(data)==1,f"expected one {event}")
    return data[0]


def support_code():
    file=ROOT.parent/"g38/run_admission.py"
    require(sha(file)==HELPER_PIN,"exact reviewed G38 socket/budget helper drift")
    spec=importlib.util.spec_from_file_location("g57_pinned_g38",file)
    tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
    return tool


def verify_source(receiver):
    require(sha(receiver/"launcher/source_manifest.json")==G44,"not the reviewed G44 source donor")
    for name,pin in STARTS.items():require(sha(receiver/"game"/name)==pin,"named default scene or test component changed")


def rule(records, peers):
    host=records[0];declined={peers[i]["peer_id"] for i in (1,2)};supported={peers[i]["peer_id"] for i in (3,4)}
    require(len(declined|supported)==4 and len({v["pid"] for v in peers.values()})==5,"not real distinct source processes/peer identities")
    decision=many(host,"profile_decision")
    require(len(decision)==4 and len(many(host,"profile_ack"))==4,"missing native compatibility outcome from one peer")
    named=[(1,"build_mismatch","Build mismatch. Use the Relay v1 test build."),(2,"map_mismatch","Map mismatch. Use Relay test map A.")]
    for i,reason,message in named:
        peer=peers[i]["peer_id"]
        denied=one(records[i],"profile_seen")
        official=one([r for r in decision if r["id"]==peer],"profile_decision")
        require(official["offered_build"]==one(records[i],"profile_sent")["build"] and official["offered_map"]==one(records[i],"profile_sent")["map"],
                "ordinary advertised profile did not match authority readback")
        require(denied["result"]==official["result"]=={"compatible":False,"reason":reason,"message":message},
                "rejected client did not actually receive understandable mismatch")
        require(not many(records[i],"ready_sent") and not many(records[i],"round"),"rejected client reached ordinary Ready or roster")
    for e in decision:
        require(e["lobby_count"]==e["actors"]==0,"compatibility itself touched lobby or body")
    require({r["id"] for r in many(host,"ordinary_ready_admitted")}==supported and
            {r["id"] for r in many(host,"spawn")}==supported,"mismatch was given a lobby seat or body")
    for host_event in many(host,"round"):
        ids={x["peer_id"] for x in host_event["roster"]["seats"]}|set(host_event["active_ids"])
        require(not declined&ids,"mismatch got into a host/published roster")
    admitted=many(host,"ordinary_ready_admitted")
    require([r["roster"]["size"] for r in admitted]==[1,2] and [r["actors_before"] for r in admitted]==[0,0],"body spawned before both ordinary Ready")
    for i in (3,4):
        peer=peers[i]["peer_id"]
        proof=records[i]
        c=one(proof,"profile_seen")
        a=one(proof,"ready_sent")
        require(c["result"]["compatible"] and proof.index(a)>proof.index(c),"ready preceded native compatible delivery")
        ok=next(x for x in decision if x["id"]==peer)
        ready=next(x for x in admitted if x["id"]==peer)
        reply=one([x for x in host if x.get("id")==peer and x["event"]=="profile_ack"],"profile_ack")
        require(host.index(ok)<host.index(reply)<host.index(ready),"authority admission preceded accepted/replied compatibility")
    active=one([v for v in host if v.get("phase")=="ACTIVE"],"round")
    require(active["actors"]==2 and set(active["active_ids"])==supported,"actual native receiving bodies not tied to supported peers")
    for i in (3,4):
        v=one([q for q in records[i] if q.get("phase")=="ACTIVE"],"round")
        require(v["active_ids"]==active["active_ids"] and v["roster"]==active["roster"] and v["actors"]==2,
                "admitted peers did not observe identical live roster")
    require(all(q["type"]=="CharacterBody3D" for q in many(host,"spawn")),"body instance type differed")
    return {"actual_denied_reasons":[q[1] for q in named],"live_compatible_native_peers":sorted(supported),
            "active_mirrored_roster":active["roster"],"first_ready_no_body":True,
            "no_seat_before_compatibility_and_ordinary_ready":True,"no_mismatched_peer_lobby_or_body":True}


def run(cfg):
    donor=cfg.receiver.resolve();verify_source(donor)
    g=support_code()
    with tempfile.TemporaryDirectory(prefix="g57-compat-loopback-") as work,ExitStack() as stack:
        tmp=Path(work);stage=tmp/"game";shutil.copytree(ROOT/"game",stage)
        for name in STARTS:
            src=donor/"game"/name;to=stage/name;to.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,to)
        before={str(p.relative_to(stage)):sha(p) for p in stage.rglob("*") if p.is_file()}
        env=dict(os.environ)
        for k in ("HOME","XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            p=tmp/k;p.mkdir();env[k]=str(p)
        env.update(G57_STOP=str(tmp/"server-stop"),GODOT_SILENCE_ROOT_WARNING="1")
        reserve=[stack.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for _ in range(5)]
        for s in reserve:s.bind((HOST,0))
        ports=[s.getsockname()[1] for s in reserve]
        process={};history={};peers={};peak=[0,0]
        end=time.monotonic()+LIMITS["wall_s"]
        def readback():return {i:rows(p) for i,p in history.items()}
        def budget():
            alive=[p for p in process.values() if p.poll() is None]
            rss=sum(g.proc_stat(p.pid)[0] for p in alive)
            require(time.monotonic()<end and len(alive)<=LIMITS["live_engines"] and rss<=LIMITS["sum_rss_mib"]*1024,"bounded localhost fixture resource limit")
            peak[0]=max(peak[0],len(alive));peak[1]=max(peak[1],rss)
        def wait(when,why):
            marker=min(end,time.monotonic()+6)
            while time.monotonic()<marker:
                budget();value=when(readback())
                if value:return value
                err=[i for i,p in process.items() if p.poll() is not None and p.returncode!=0]
                if err:raise RuntimeError(f"{why}: "+history[err[0]].read_text(errors="replace")[-2500:])
                time.sleep(.02)
            tail="\n".join(v.read_text(errors="replace")[-650:] for v in history.values())
            raise RuntimeError(f"{why} timed out\n{tail}")
        def spawn(i,label="supported"):
            budget();reserve[i].close();role="authority" if i==0 else "client"
            filename=tmp/f"native-{i}.log";history[i]=filename
            args=[cfg.godot,"--headless","--path",str(stage),"--max-fps","25","--log-file",str(tmp/f"engine-{i}.log"),
                  "--",f"--role={role}",f"--port={ports[0]}"]
            scoped=dict(env)
            if i:
                args += [f"--bind-port={ports[i]}",f"--variant={label}"]
                for key,n in [("G57_SEND_PROFILE","profile"),("G57_READY","ready"),("G57_LEAVE","leave")]:scoped[key]=str(tmp/f"{n}-{i}")
            p=subprocess.Popen(args,env=scoped,stdout=stack.enter_context(filename.open("w")),stderr=subprocess.STDOUT)
            process[i]=p
            got=wait(lambda r:many(r[i],"ready" if i==0 else "connected"),f"actual process {i} bound {role}")[0]
            binding=g.kernel_binds(p.pid)
            require(binding==[[HOST,ports[i]]] and f"Godot Engine v{ENGINE}" in filename.read_text(errors="replace"),
                    "actual socket or engine identity failed")
            peers[i]={"process_index":i,"pid":p.pid,"role":role,"peer_id":got["id"],"variant":label,"udp_bind":binding}
        def launch_profile(i,label):
            spawn(i,label)
            (tmp/f"profile-{i}").touch()
            return wait(lambda r:many(r[i],"profile_seen") and any(e["id"]==peers[i]["peer_id"] for e in many(r[0],"profile_ack")),
                        f"native ordinary {label} profile response")
        def leave(i):
            (tmp/f"leave-{i}").touch()
            got=wait(lambda r:next((x for x in many(r[0],"left") if x["id"]==peers[i]["peer_id"]),None),f"normal capable or declined {i} departure")
            process[i].wait(timeout=4)
            require(process[i].returncode==0,"probe client did not shut down normally")
            return got
        try:
            spawn(0)
            for i,label in [(1,"stale-build"),(2,"wrong-map")]:
                launch_profile(i,label)
                departed=leave(i)
                require(departed["supplied_profile"] and not departed["had_seat"] and departed["actors"]==departed["roster"]["size"]==0,
                        "mismatch left a fixture member or actor")
            launch_profile(3,"supported");launch_profile(4,"supported")
            frozen=readback()
            require(not many(frozen[0],"ordinary_ready_admitted") and not many(frozen[0],"spawn"),
                    "profile-only connectivity allocated a seat/body before ordinary Ready")
            (tmp/"ready-3").touch()
            wait(lambda r:len(many(r[0],"ordinary_ready_admitted"))==1 and not many(r[0],"spawn"),"first normal Ready seat only")
            (tmp/"ready-4").touch()
            wait(lambda r:all(any(e.get("phase")=="ACTIVE" for e in many(r[i],"round")) for i in (0,3,4)),
                 "both legitimate peers see two actual source-derived bodies")
            stable=readback()
            result=rule(stable,peers)
            misplaced=copy.deepcopy(stable)
            next(d for d in many(misplaced[0],"profile_decision") if d["id"]==peers[1]["peer_id"])["lobby_count"]=1
            try:rule(misplaced,peers)
            except RuntimeError as exc:require(str(exc)=="compatibility itself touched lobby or body","offline control hit unexpected guard")
            else:raise RuntimeError("offline planted denied-seat evidence passed")
            leave(4);leave(3)
            (tmp/"server-stop").touch();process[0].wait(timeout=4)
            logs=readback()
            require(all(p.returncode==0 for p in process.values()) and one(logs[0],"exit")["reason"]=="empty compatibility, lobby and actor state",
                    "actual shutdown retained a peer or body")
            require(not any("ERROR:" in p.read_text(errors="replace") for p in history.values()),"native engine reported an error")
            verify_source(donor)
            return {"task":"G57","engine":ENGINE,"g44_donor_manifest":G44,"pinned_readonly_source_assets":STARTS,
                    "detached_project_sources":before,"findings":result,"actual_processes":list(peers.values()),
                    "exit_codes":[p.returncode for p in process.values()],
                    "memory_bound_mib":LIMITS["sum_rss_mib"],"peak_summed_engine_rss_mib":round(peak[1]/1024,1),"peak_concurrent":peak[0],
                    "offline_planted_roster_corruption_rejected":True,"native":logs,
                    "limits":["Synthetic compatibility only, not account authentication, production versioning, malicious traffic testing or security.",
                              "Detached Godot source fixture and unchanged G44 donor/Release. No formal planner acceptance, match, networking beyond localhost or package."]}
        finally:
            for p in process.values():
                if p.poll() is None:p.terminate()
            for p in process.values():
                try:p.wait(timeout=3)
                except subprocess.TimeoutExpired:p.kill();p.wait()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--receiver",type=Path,default=Path("godot-player-live-seats"))
    p.add_argument("--godot",default=shutil.which("godot") or "godot")
    p.add_argument("--report",type=Path,required=True)
    cfg=p.parse_args()
    if cfg.report.exists():p.error("use a new report path")
    actual=run(cfg)
    with cfg.report.open("x") as f:json.dump(actual,f,indent=2);f.write("\n")
    print(json.dumps({"findings":actual["findings"],"exits":actual["exit_codes"],"max_live":actual["peak_concurrent"],
                      "peak_mib":actual["peak_summed_engine_rss_mib"]},indent=2))
