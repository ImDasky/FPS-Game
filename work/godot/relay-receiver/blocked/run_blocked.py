#!/usr/bin/env python3
"""Plant one collision-only control in the exact default receiver, never alter its source."""
from __future__ import annotations
import argparse, contextlib, importlib.util, json, os, shutil, socket, subprocess, tempfile, time
from pathlib import Path
from receiving_audit import audit, check_source, many, only, sha
HERE=Path(__file__).resolve().parent
HOST="127.0.0.1"
ROLES=["authority","client","client"]
def extract(path,prefix):
    if not path.exists():return []
    return [json.loads(l[len(prefix):]) for l in path.read_text(errors="replace").splitlines(keepends=True) if l.startswith(prefix) and l.endswith("\n")]
def run(a, t):
    from types import SimpleNamespace
    l=a.launcher.resolve()
    spec=importlib.util.spec_from_file_location("pinned_receive",l/"launch_relay.py")
    native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
    manifest=l/"source_manifest.json";m=native.load_manifest()
    pre=check_source(a.project,manifest); dest=t/"clean-stage"
    native.stage(m,dest,project=a.project)
    verify=dest/"verify";verify.mkdir()
    driver=l/"verify"/"relay_native_driver.gd"
    native.require(sha(driver)==m["diagnostics"]["sha256"],"changed native input driver")
    shutil.copyfile(driver,verify/driver.name)
    for name in ("block_route.gd","observe_default.gd"):shutil.copyfile(HERE/name,verify/name)
    (dest/"override.cfg").write_text('[autoload]\nRelayNativeDriver="*res://verify/relay_native_driver.gd"\n'
        'G22Observer="*res://verify/observe_default.gd"\nG22Blocker="*res://verify/block_route.gd"\n')
    flags=t/"audited"
    ready_flags={i:t/f"ready{i}" for i in (1,2)}
    base={**os.environ,"G22_OBSERVE":"1","RELAY_READY_FLAG":str(flags),"LC_ALL":"C"}
    base.pop("RELAY_QA_COMMAND",None)
    for k in ("HOME","XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
        d=t/k;d.mkdir();base[k]=str(d)
    with contextlib.ExitStack() as stack:
        held=[stack.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for _ in ROLES]
        for f in held:f.bind((HOST,0))
        ports=[h.getsockname()[1] for h in held]
        logs=[];ps=[];binds=[];invocations=[]
        seq={}
        def await_for(fn,why,seconds=15,allowed_exits=()):
            deadline=time.monotonic()+seconds
            while time.monotonic()<deadline:
                rec=[extract(f,"G25 ") for f in logs]
                if fn(rec):return rec
                if any(p.poll() is not None and i not in allowed_exits for i,p in enumerate(ps)):break
                time.sleep(.02)
            raise RuntimeError(why+"\n"+"\n".join(l.read_text(errors="replace")[-1700:] for l in logs))
        def send(i,*acts):
            seq[i]=seq.get(i,0)+1
            f=t/f"cmd{i}.json";work=f.with_suffix(".part")
            work.write_text(json.dumps({"seq":seq[i],"actions":acts}));work.replace(f)
        def body(r,k):
            positions=many(r[0],"authority_poses")
            return positions[-1]["positions"].get(str(k),{}) if positions else {}
        def axis(l):return many(l,"authority_axes")
        def tail_tick(r):
            poses=many(r[0],"authority_poses")
            return poses[-1]["tick"] if poses else 0
        try:
            for i,role in enumerate(ROLES):
                held[i].close()
                log=t/f"{i}.log";logs.append(log)
                env={**base,"G22_ROLE":role}
                args=[a.godot,"--path",str(dest),"--headless","--",f"--role={role}",f"--port={ports[0]}"]
                if i:
                    env["RELAY_QA_COMMAND"]=str(t/f"cmd{i}.json")
                    env["RELAY_READY_FLAG"]=str(ready_flags[i])
                    args.append(f"--bind-port={ports[i]}")
                p=subprocess.Popen(args,env=env,stdout=stack.enter_context(log.open("w")),stderr=subprocess.STDOUT);ps.append(p)
                await_for(lambda r:many(r[i],"connected" if i else "ready"),"local role not ready: "+role)
                addr=native.kernel_udp(p.pid);native.require(addr==[[HOST,ports[i]]],"not the expected private UDP bind")
                binds.append({"role":role,"pid":p.pid,"bindings":addr})
                invocations.append([v if v!=str(dest) else "<clean-stage>" for v in args])
            native.require(len(extract(logs[0],"G22BLOCK "))==1,"planted block not staged before player consent")
            rec=[extract(f,"G25 ") for f in logs]
            inds={only(rec[i],"connected")["id"]:i for i in (1,2)}
            # Exercise the non-default [Team 1, Team 2] sorted-slot order.
            lower,higher=sorted(inds)
            ready_flags[inds[lower]].touch()
            await_for(lambda r:len(many(r[0],"lobby_admitted"))==1 and not many(r[0],"spawn"),"first real accepted Ready must not spawn")
            ready_flags[inds[higher]].touch()
            rec=await_for(lambda r:all(many(z,"view_bound") for z in r[1:]),"real view binding")
            by_team={e["team"]:e["id"] for e in many(rec[0],"lobby_admitted")}
            native.require(by_team=={1:lower,2:higher},"wrong admission-control order")
            left,right=by_team[2],by_team[1]
            for i in (1,2):send(i,{"type":"click"},{"type":"aim_other"})
            await_for(lambda r:all(any(x["remote_in_view"] and x["mouse_events"]>0 for x in many(c,"client_poses")) for c in r[1:]),"actual opposite proxy in view")
            for i in (1,2):send(i,{"type":"look_forward"})
            await_for(lambda r:all(any(x["mouse_events"]>=2 for x in many(c,"client_poses")) for c in r[1:]),"real yaw restored")
            send(inds[right],{"type":"key","key":"D","down":True})
            await_for(lambda r:body(r,right).get("feet",[0,0,0])[0]>1.25,"right body did not move")
            send(inds[right],{"type":"key","key":"D","down":False})
            await_for(lambda r:len(axis(r[0]))==2 and body(r,right).get("velocity")==[0,0,0],"right body not braked")
            send(inds[left],{"type":"key","key":"W","down":True})
            await_for(lambda r:any(x.get("count",0)>=150 for x in extract(logs[0],"G22BLOCK ")),"native blocker caught fewer than 150 held-input ticks")
            send(inds[left],{"type":"key","key":"W","down":False})
            rec=await_for(lambda r:len(axis(r[0]))==4 and body(r,left).get("velocity")==[0,0,0],"left body not stopped")
            released=tail_tick(rec)
            await_for(lambda r:tail_tick(r)>=released+60,"proof window ended before 60 further neutral ticks")
            # No test-side end/score calls. One client leaves normally; observe server and remaining client, then quit.
            send(inds[left],{"type":"quit"})
            ps[inds[left]].wait(timeout=8)
            await_for(lambda r:all(any(s["phase"]=="ENDED" and s["ids"]==[] for s in many(r[i],"session")) for i in (0,inds[right])),
                      "actual normal departure did not clean up remaining receiver",allowed_exits=(inds[left],))
            send(inds[right],{"type":"quit"})
            for p in ps:p.wait(timeout=8)
            native.require(all(p.returncode==0 for p in ps) and not any("ERROR:" in f.read_text() for f in logs),"native test error")
            native.require(pre==check_source(a.project,manifest)==check_source(dest,manifest),"production source changed")
            record={"task":"G44-blocked","manifest_sha256":sha(manifest),"source_hashes":pre,"input_driver_sha256":sha(driver),
                    "observer_sha256":sha(HERE/"observe_default.gd"),"planted_autoload_sha256":sha(HERE/"block_route.gd"),
                    "invocations":invocations,"actual_binds":binds,"exit_codes":[p.returncode for p in ps],
                    "records":[extract(f,"G25 ") for f in logs],"diagnostic_inputs":[extract(f,"G25QA ") for f in logs[1:]],
                    "block_contacts":extract(logs[0],"G22BLOCK "),"observations":[extract(f,"G22OBS ") for f in logs],
                    "limits":"Both real clients observed neutral status until deliberate client departure. Only the remaining client sees terminal no-score immediately after that departure. No rendered/human/default rematch claim."}
            record["independent_audit"]=audit(record,a.project,manifest,"blocked")
            return record
        finally:
            for p in ps:
                if p.poll() is None:p.terminate()
            for p in ps:
                try:p.wait(timeout=3)
                except subprocess.TimeoutExpired:p.kill();p.wait()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--project",type=Path,required=True);p.add_argument("--launcher",type=Path,required=True)
    p.add_argument("--godot",default=shutil.which("godot") or "godot");p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    if a.report.exists():p.error("use a fresh report")
    with tempfile.TemporaryDirectory(prefix="g22_blocked_") as s:result=run(a,Path(s))
    a.report.parent.mkdir(parents=True,exist_ok=True)
    with a.report.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(result["independent_audit"],sort_keys=True))
