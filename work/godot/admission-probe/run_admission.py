#!/usr/bin/env python3
"""G38 actual headless ENet admission. Detached, bounded IPv4 loopback fixture only."""
from __future__ import annotations
import argparse
from contextlib import ExitStack
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parent
HOST="127.0.0.1"
MIB=1024*1024
MAX_ENGINE_RSS_MIB=3200
MIN_FREE_MIB=1536
MIN_CANDIDATE_START_MIB=4800
CLOCK_SECONDS=85
ENGINE="4.8.stable.official.6b1d9928d"


class Inconclusive(RuntimeError):
    pass


def need(ok,label):
    if not ok:raise Inconclusive(label)


def hashes(game):
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(game.iterdir()) if p.suffix in (".gd",".tscn",".godot")}


def rows(path):
    if not path.is_file():return []
    return [json.loads(l[4:]) for l in path.read_text(errors="replace").splitlines(keepends=True)
            if l.startswith("G38 ") and l.endswith("\n")]


def many(log,event):
    return [x for x in log if x["event"]==event]


def one(log,event):
    selected=many(log,event)
    need(len(selected)==1,f"expected one {event}; got {len(selected)}")
    return selected[0]


def mem_mib():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1])//1024
    raise Inconclusive("no Linux MemAvailable readback")


def proc_stat(pid):
    try:
        content=Path(f"/proc/{pid}/status").read_text()
    except FileNotFoundError:return 0,0
    found={k:0 for k in ("VmRSS","Threads")}
    for line in content.splitlines():
        k,_,v=line.partition(":")
        if k in found:found[k]=int(v.split()[0])
    return found["VmRSS"],found["Threads"]


def kernel_binds(pid):
    p=Path(f"/proc/{pid}")
    handles=set()
    for fd in (p/"fd").iterdir():
        try:mark=os.readlink(fd)
        except FileNotFoundError:continue
        if mark.startswith("socket:["):handles.add(mark[8:-1])
    result=[]
    for proto in ("udp","udp6"):
        table=p/"net"/proto
        if not table.is_file():continue
        for line in table.read_text().splitlines()[1:]:
            fields=line.split()
            if fields[9] not in handles:continue
            addr,port=fields[1].split(":")
            octets=b"".join(bytes.fromhex(addr[i:i+8])[::-1] for i in range(0,len(addr),8))
            ip=ipaddress.ip_address(octets)
            if ip.version==6 and ip.ipv4_mapped is not None:ip=ip.ipv4_mapped
            result.append([str(ip),int(port,16)])
    return sorted(result)


class BoundedFixture:
    def __init__(self, tmp, scope, godot, starter_count, cap, attempts):
        self.tmp=tmp;self.scope=scope;self.godot=godot
        self.starter_count=starter_count;self.cap=cap;self.attempts=attempts
        self.cap_processes=attempts+1
        self.deadline=time.monotonic()+CLOCK_SECONDS
        self.mem_start=mem_mib()
        self.peak_rss_kib=0;self.peak_processes=0;self.peak_threads=0
        self.initial_projection=None
        self.ps={};self.logs={};self.binds={}
        need(self.mem_start>=(MIN_CANDIDATE_START_MIB if attempts==21 else 1600),"not enough free RAM for selected headless staged run")
        stage=tmp/"game";stage.mkdir()
        for name,digest in hashes(ROOT/"game").items():
            shutil.copyfile(ROOT/"game"/name,stage/name)
        self.project=stage
        self.env={**os.environ}
        for var in ("HOME","XDG_DATA_HOME","XDG_CONFIG_HOME","XDG_CACHE_HOME"):
            d=tmp/var;d.mkdir();self.env[var]=str(d)
        for key in ("G38_JOIN_FLAG","G38_QUIT_FLAG","G38_SERVER_STOP"):
            self.env.pop(key,None)
        self.env.update(GODOT_SILENCE_ROOT_WARNING="1",G38_SERVER_STOP=str(tmp/"server.stop"))
        sockets=[scope.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for _ in range(self.cap_processes)]
        for sock in sockets:sock.bind((HOST,0))
        self.reserved=sockets
        self.ports=[s.getsockname()[1] for s in sockets]

    def telemetry(self):
        need(time.monotonic()<self.deadline,"85-second hard time budget reached")
        live=[p for p in self.ps.values() if p.poll() is None]
        probes=[proc_stat(p.pid) for p in live]
        size=sum(v[0] for v in probes)
        peak_threads=sum(v[1] for v in probes)
        need(len(live)<=self.cap_processes and len(self.ps)<=self.cap_processes,"engine process budget reached")
        need(size<=MAX_ENGINE_RSS_MIB*1024,"engine resident-memory budget reached")
        need(mem_mib()>=MIN_FREE_MIB,"system memory floor reached")
        self.peak_rss_kib=max(self.peak_rss_kib,size)
        self.peak_processes=max(self.peak_processes,len(live))
        self.peak_threads=max(self.peak_threads,peak_threads)
        return [size,peak_threads]

    def records(self):
        return {i:rows(path) for i,path in self.logs.items()}

    def wait(self, predicate, label, timeout=6):
        until=min(self.deadline,time.monotonic()+timeout)
        while time.monotonic()<until:
            self.telemetry()
            entries=self.records()
            result=predicate(entries)
            if result:return result
            errors=[i for i,p in self.ps.items() if p.poll() is not None and p.returncode!=0]
            if errors:
                detail="\n".join(f"engine index {i}: {self.logs[i].read_text(errors='replace')[-3500:]}" for i in errors)
                raise Inconclusive(f"{label}: engine exited early\n{detail}")
            time.sleep(.02)
        brief="\n".join(f"engine {i}: {self.logs[i].read_text(errors='replace')[-650:]}" for i in sorted(self.logs))
        raise Inconclusive(f"deadline: {label}\n"+brief[-12000:])

    def start(self,i):
        self.telemetry()
        need(i not in self.ps and len(self.ps)<self.cap_processes,"max exactly authorized processes")
        self.reserved[i].close()
        role="authority" if i==0 else "client"
        log=self.tmp/f"godot-{i}.stdout";self.logs[i]=log
        args=[self.godot,"--headless","--path",str(self.project),"--max-fps","25","--log-file",str(self.tmp/f"engine-{i}.log"),
              "--",f"--role={role}",f"--port={self.ports[0]}"]
        env=dict(self.env)
        if i==0:args.extend([f"--capacity={self.cap}",f"--race-at={self.starter_count}"])
        else:
            args.append(f"--bind-port={self.ports[i]}")
            env["G38_JOIN_FLAG"]=str(self.tmp/(f"join-{i}" if i<=self.starter_count else "both-final-join"))
            env["G38_QUIT_FLAG"]=str(self.tmp/f"quit-{i}")
        proc=subprocess.Popen(args,env=env,stdout=self.scope.enter_context(log.open("w")),stderr=subprocess.STDOUT)
        self.ps[i]=proc
        selected=self.wait(lambda r:many(r[i],"ready" if i==0 else "connected"),f"role {i} connecting")
        sockets=kernel_binds(proc.pid)
        need(sockets==[[HOST,self.ports[i]]],"actual process socket escaped explicit loopback bind")
        need(f"Godot Engine v{ENGINE}" in log.read_text(errors="replace"),"different editor/runtime build")
        self.binds[i]={"launch_index":i,"os_pid":proc.pid,"role":role,
                       "peer_id":1 if i==0 else selected[0]["id"],"bindings":sockets}

    def ready(self,i):
        (self.tmp/f"join-{i}").touch()
        who=self.binds[i]["peer_id"]
        self.wait(lambda r:any(z["id"]==who and z["accepted"] for z in many(r[0],"reply_ack")),f"starter index {i} accepted with matching receipt")

    def close(self,i):
        (self.tmp/f"quit-{i}").touch()
        who=self.binds[i]["peer_id"]
        item=self.wait(lambda r:next((x for x in many(r[0],"disconnected") if x["id"]==who),None),f"ordinary client {i} left")
        self.ps[i].wait(timeout=5)
        need(self.ps[i].returncode==0,f"ordinary client {i} failed to close")
        return item

    def capture_init_budget(self):
        data=[proc_stat(p.pid) for p in self.ps.values()]
        worst=max(x[0] for x in data)
        need(worst>0,"could not read native process RSS")
        prediction=(worst*self.cap_processes + 1023)//1024
        self.initial_projection={"warm_headless_processes":len(data),"largest_measured_rss_mib":round(worst/1024,1),
                                 "conservative_full_projection_mib":prediction}
        need(prediction<=MAX_ENGINE_RSS_MIB,"warm processes project above detached memory budget; no full fill attempted")

    def budget_readback(self):
        return {"initial_available_mib":self.mem_start,"warmup":self.initial_projection,
                "observed_peak_processes":self.peak_processes,"observed_peak_summed_rss_mib":round(self.peak_rss_kib/1024,1),
                "observed_peak_live_threads":self.peak_threads,"max_engine_processes":self.cap_processes,
                "hard_sum_rss_mib":MAX_ENGINE_RSS_MIB,"hard_available_floor_mib":MIN_FREE_MIB,
                "hard_elapsed_seconds":CLOCK_SECONDS,"headless_cap_fps":25,
                "worker_pool_max_threads":1,"performance_gate_claim":False}

    def terminate_own(self):
        for p in self.ps.values():
            if p.poll() is None:p.terminate()
        for p in self.ps.values():
            try:p.wait(timeout=3)
            except subprocess.TimeoutExpired:p.kill();p.wait()


def roster_by_id(snapshot):
    out={x["peer_id"]:x["team"] for x in snapshot["seats"]}
    need(len(out)==len(snapshot["seats"])==snapshot["size"],"ghost or duplicate admitted slot")
    need(list(out)==sorted(out) and set(out.values())<={1,2},"noncanonical seat/team IDs")
    need([sum(v==1 for v in out.values()),sum(v==2 for v in out.values())]==snapshot["teams"],"team counter diverged from membership")
    return out


def cap_oracle(attempts, ledger_limit, logs, readback):
    authority=logs[0]
    batch=one(authority,"boundary_batch")
    boundary=batch["before"]
    need(boundary["size"]==ledger_limit-1,"no final-seat race from the stated occupancy")
    contenders=set(batch["pending"])
    need(len(contenders)==2,"race did not include two normal requests")
    requests=many(authority,"join_request")
    decisions=many(authority,"decision")
    need(len(requests)==len(decisions)==attempts and len({q["id"] for q in requests})==attempts,
        "not 21/3 distinct normal connection attempts")
    need(set(q["id"] for q in requests)==set(q["id"] for q in decisions),"request and decision owner differ")
    phases=[q for q in decisions if q["id"] in contenders]
    need(len(phases)==2 and [q["result"]["accepted"] for q in phases]==[True,False],
        "last-seat race did not yield exactly one accepted and one rejected")
    q1,q2=phases
    need(q1["physics_frame"]==q2["physics_frame"]==batch["physics_frame"],"decisions not from one authoritative arbitration tick")
    need([q["id"] for q in phases]==batch["pending"] and
        all(q["occupied_before"]==ledger_limit-1 for q in requests if q["id"] in contenders),"one challenger was not genuinely pending at the boundary")
    accepted={q["id"] for q in decisions if q["result"]["accepted"]}
    rejected=q2["id"]
    after=q1["after"]
    after_map=roster_by_id(after)
    need(after["size"]==ledger_limit and after==q2["after"] and set(after_map)==accepted and rejected not in after_map,
         "refused join mutated the committed roster")
    expected_message=f"Match full. {ledger_limit} of {ledger_limit} seats are occupied."
    need(q2["result"]["reason"]=="full" and q2["result"]["message"]==expected_message,"no explicit useful full result")
    peer_bind={x["peer_id"]:i for i,x in readback.items() if i!=0}
    need(len(peer_bind)==attempts and set(peer_bind)=={q["id"] for q in requests},"proof lacks separate native connections")
    resident_ids={x["os_pid"] for x in readback.values()}
    need(len(resident_ids)==len(readback)==attempts+1,"proof lacks distinct native processes")
    answers=many(authority,"reply_ack")
    need(len(answers)==attempts and {x["id"] for x in answers}==set(peer_bind),"not all actual clients acknowledged their result")
    for id,index in peer_bind.items():
        actual=one(logs[index],"reply")
        expected=next(x for x in decisions if x["id"]==id)
        need(actual["id"]==id and actual["result"]==expected["result"],"host and actual peer decision disagree")
        if id in accepted:
            need(any(x["data"]==after for x in many(logs[index],"roster")),
                 "accepted participant did not receive exactly the same full roster")
        else:
            need(not many(logs[index],"roster"),"unadmitted peer got an active roster")
    all_rosters=[x["data"] for seq in logs.values() for x in many(seq,"roster")]
    need(all(rejected not in roster_by_id(x) for x in all_rosters),"declined ghost seat entered a published roster")
    never_admitted=next((x for x in many(authority,"disconnected") if x["id"]==rejected),None)
    need(never_admitted is not None and not never_admitted["was_admitted"] and never_admitted["after"]==after,
         "refused peer's regular disconnect changed the full roster")
    return {"established_before":boundary["size"],"capacity":ledger_limit,"boundary_candidate_ids":batch["pending"],
            "both_pending_same_arbitration_tick":batch["physics_frame"],"last_accepted":q1["id"],
            "rejected":rejected,"rejected_message":expected_message,"final_teams":after["teams"],
            "final_roster":after["seats"],"both_real_participants":True,"all_accepted_client_rosters_agree":True,
            "rejected_disconnect_left_all_seats_intact":True,"no_ghost_in_any_received_roster":True}


def run(godot, mode):
    candidate=mode=="candidate"
    initial,capacity,attempts=(19,20,21) if candidate else (1,3,3)
    started=time.monotonic()
    with tempfile.TemporaryDirectory(prefix="g38-ordinary-joins-") as name,ExitStack() as scope:
        fixed=BoundedFixture(Path(name),scope,godot,initial,capacity,attempts)
        balance=[]
        try:
            fixed.start(0)
            warm=min(initial,2)
            for i in range(1,warm+1):
                fixed.start(i);fixed.ready(i)
            fixed.capture_init_budget()
            # No uncontrolled fan-out: start at most four additional ordinary peers in each stage.
            for lo in range(warm+1,initial+1,4):
                group=list(range(lo,min(initial+1,lo+4)))
                for index in group:fixed.start(index)
                for index in group:fixed.ready(index)
            fixed.wait(lambda r:bool(many(r[0],"roster")) and many(r[0],"roster")[-1]["data"]["size"]==initial,
                       "initial participants reached exact authority occupancy")
            before=many(fixed.records()[0],"roster")[-1]["data"]
            need(before["teams"]==([10,9] if candidate else [1,0]),"odd occupancy team assignment differs")
            for i in (initial+1,initial+2):fixed.start(i)
            (fixed.tmp/"both-final-join").touch()
            test_ids=[fixed.binds[i]["peer_id"] for i in (initial+1,initial+2)]
            fixed.wait(lambda r:len(many(r[0],"decision"))==attempts and len(many(r[0],"reply_ack"))==attempts
                       and all(many(r[i],"reply") for i in (initial+1,initial+2)),
                       "both real final clients have the authority result and their receipt")
            current=fixed.records()
            final=next(iter(x["data"] for x in many(current[0],"roster") if x["data"]["size"]==capacity),None)
            need(final is not None,"policy didn't produce a full roster")
            boarded={row["peer_id"] for row in final["seats"]}
            id_to_index={attrs["peer_id"]:i for i,attrs in fixed.binds.items() if i>0}
            fixed.wait(lambda r:all(any(x["data"]==final for x in many(r[id_to_index[id]],"roster")) for id in boarded),
                       "all admitted native clients received the shared canonical roster")
            if candidate:
                full=[x for x in test_ids if x not in boarded]
                need(len(full)==1,"expected useful full response for one final challenger")
                fixed.close(id_to_index[full[0]])
                admission=cap_oracle(attempts,20,fixed.records(),fixed.binds)
                need(admission["final_teams"]==[10,10],"20 seats did not produce 10+10 independent teams")
                original=roster_by_id(final)
                drop2=next(x for x,t in original.items() if t==2)
                odd=fixed.close(id_to_index[drop2])
                need(odd["was_admitted"] and odd["after"]["teams"]==[10,9],"normal team2 leave didn't create odd roster")
                middle=roster_by_id(odd["after"])
                need(middle=={x:t for x,t in original.items() if x!=drop2},"remaining players were switched after a leave")
                drop1=next(x for x,t in middle.items() if t==1)
                equal=fixed.close(id_to_index[drop1])
                need(equal["was_admitted"] and equal["after"]["teams"]==[9,9],"normal leave from larger team didn't restore count balance")
                need(roster_by_id(equal["after"])=={x:t for x,t in middle.items() if x!=drop1},"remaining side ownership mutated")
                balance=[{"stage":"warm 19","counts":before["teams"]},{"stage":"at capacity","counts":final["teams"]},
                         {"stage":"one ordinary team2 leave","counts":odd["after"]["teams"],"peer_id":drop2},
                         {"stage":"one ordinary larger-team leave","counts":equal["after"]["teams"],"peer_id":drop1}]
            else:
                try:
                    cap_oracle(attempts,2,fixed.records(),fixed.binds)
                except Inconclusive as e:
                    need(str(e)=="last-seat race did not yield exactly one accepted and one rejected","planted permissive fixture hit the wrong oracle guard")
                    admission={"deliberate_expectation":2,"actual_reduced_fixture_capacity":3,"both_boundary_peers_admitted":True,
                               "rejected_by_oracle":str(e),"normal_join_traffic_only":True}
                else:
                    raise Inconclusive("capacity oracle missed the real planted permissive fixture")
            for pid,index in id_to_index.items():
                if fixed.ps[index].poll() is None:fixed.close(index)
            (fixed.tmp/"server.stop").touch()
            fixed.ps[0].wait(timeout=5)
            capture=fixed.records()
            exits={i:p.returncode for i,p in fixed.ps.items()}
            need(set(exits.values())=={0} and one(capture[0],"exit")["reason"]=="empty lobby reached" and
                len(many(capture[0],"disconnected"))==attempts and not many(capture[0],"disconnected")[-1]["after"]["seats"],
                "not all distinct local processes left a clean empty lobby")
            need(not any("ERROR:" in p.read_text(errors="replace") for p in fixed.logs.values()),"engine error in a native process")
            return {"arm":mode,"engine":ENGINE,"sources":hashes(ROOT/"game"),"reports":admission,
                    "team_balance":balance,"budget":fixed.budget_readback(),"elapsed_seconds":round(time.monotonic()-started,3),
                    "actual_process_udp_peers":list(fixed.binds.values()),"exit_codes":exits,
                    "all_disconnected_and_empty":True,"native_logs":capture}
        finally:
            fixed.terminate_own()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--godot",default=shutil.which("godot") or "godot")
    p.add_argument("--arm",choices=["candidate","control","both"],default="both")
    p.add_argument("--report",type=Path,required=True)
    cfg=p.parse_args()
    if cfg.report.exists():p.error("choose a new report")
    if not sys.platform.startswith("linux"):p.error("native socket proof expects Linux /proc")
    series=("control","candidate") if cfg.arm=="both" else (cfg.arm,)
    outputs=[]
    try:
        for mode in series:
            x=run(cfg.godot,mode)
            outputs.append(x)
            print(json.dumps({k:x[k] for k in ("arm","reports","team_balance","budget","elapsed_seconds")}),flush=True)
    except (OSError,Inconclusive,subprocess.SubprocessError) as exc:
        if outputs:
            with cfg.report.open("x") as f:json.dump({"task":"G38","result":"inconclusive","completed_arms":outputs,"blocker":str(exc)},f,indent=2)
        p.exit(2,f"{exc}\n")
    out={"task":"G38","source_review_commit":"2513bc8f457d89243b4f62a8a55141390a433337",
         "arms":outputs,"formal_plan_entries_accepted":[],
         "limitations":["Source-only local headless membership prototype; not the existing Relay build or main.",
                        "Team numbers are assignment policy and ordinary leave only, not team fairness or a played 10v10 match.",
                        "No production reconnect/timeout/authentication, station scale, profiles, performance claims or human verification."]}
    with cfg.report.open("x") as f:json.dump(out,f,indent=2);f.write("\n")
