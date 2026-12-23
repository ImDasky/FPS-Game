#!/usr/bin/env python3
"""Audit exact G63 Relay sources with two standard rounds plus normal-version mismatch cases."""
from __future__ import annotations
import argparse
import contextlib
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import types

BASE = Path(__file__).resolve().parent
GATE_PIN = "b65b2abf17d4e6cbc3056a312c79f9c9517b99328db8860f5448b4e0e9ef2459"
RUNNER_PIN = "203338263e7707da26813d30c9d59a8174faa9eeed86ce5628ba576b6f3e707a"
DRIVER_PIN = "2d79ec3e5ad979369e8aae81c28906534c38ae822cab22cd5d1d2c6b285dd391"
HOST = "127.0.0.1"
ENGINE = "4.8.stable.official.6b1d9928d"
BUILD = "relay-local-v1"
MAP = "res://scenes/relay_slice.tscn"
OTHER_MAP = "res://scenes/relay_compatibility_other_slice.tscn"
MAIN = "res://receiving/relay_game.tscn"
EMPTY = {"limit":2,"revision":0,"seats":[],"size":0,"teams":[0,0]}
CASES = {
    "stale": ("relay-local-v0", MAP, "build_mismatch",
              "Build mismatch. Open the same Relay build as the local host."),
    "wrong_map": (BUILD, OTHER_MAP, "map_mismatch",
                  "Map mismatch. Open the same Relay map as the local host."),
}
STOCK_TWO_ROUNDS_LIMIT = 55
NEGATIVE_WAVE_LIMIT = 32


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def list_events(rows, event, peer=None):
    return [r for r in rows if r["event"] == event and (peer is None or r.get("id") == peer)]


def one(rows, event, peer=None):
    result = list_events(rows, event, peer)
    require(len(result) == 1, f"expected one {event} for {peer}, saw {len(result)}")
    return result[0]


def read_qa(path):
    if not path.exists():
        return []
    return [json.loads(line[6:]) for line in path.read_text(errors="replace").splitlines(keepends=True)
            if line.startswith("G63QA ") and line.endswith("\n")]


def reviewed_tools():
    base_runner = BASE / "launcher/launch_relay.py"
    manifest = BASE / "launcher/source_manifest.json"
    diagnostic = BASE / "launcher/verify/relay_native_driver.gd"
    require(sha(base_runner) == RUNNER_PIN, "G63 diagnostic two-round runner drift (G44 plus brake threshold)")
    require(sha(manifest) == GATE_PIN, "candidate manifest drift")
    require(sha(diagnostic) == DRIVER_PIN, "native-input driver drift")
    spec = importlib.util.spec_from_file_location("reviewed_relay_launcher", base_runner)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    parsed = module.load_manifest()
    require(parsed["task"] == "G63" and len(parsed["files"]) == 19, "incorrect G63 source list")
    require(not any(f["path"].startswith("verify/") or f["path"]=="override.cfg" for f in parsed["files"]),
            "diagnostic file leaked into normal receiving manifest")
    return module, parsed


def observe_positive(report, order):
    host, *clients = report["records"]
    require(report["manifest_sha256"] == GATE_PIN and report["test_driver_sha256"] == DRIVER_PIN,
            "positive runtime not pinned")
    require(report["engine"] == "4.8-stable (official)" and report["exit_codes"] == [0,0,0], "two-round runtime did not close")
    require(len({r["pid"] for r in report["actual_binds"]}) == 3 and
            len({p[1] for r in report["actual_binds"] for p in r["bindings"]}) == 3 and
            all(len(r["bindings"]) == 1 and r["bindings"][0][0] == HOST for r in report["actual_binds"]),
            "expected exactly three distinct localhost-only process sockets")
    boot = one(host,"ready")
    require(boot["build"] == BUILD and boot["map"] == MAP, "unexpected authority identity")
    report_rows = []
    for client in clients:
        conn = one(client,"connected")
        peer = conn["id"]
        decision = one(host,"compatibility_decided",peer)
        receipt = one(host,"compatibility_receipt",peer)
        announce = one(client,"compatibility_visible",peer)
        opened = list_events(client,"round_open")
        ready = list_events(client,"client_ready_sent",peer)
        require((conn["build"],conn["map"]) == (decision["build"],decision["map"]) == (BUILD,MAP),
                "not the actual matched build/map")
        require(decision["decision"] == receipt["decision"] == announce["decision"] ==
                {"compatible":True,"reason":"compatible","message":"Build and map match."} and
                decision["actor_count"] == receipt["actor_count"] == 0,
                "compatibility did not finish before live receiver bodies")
        require([r["round_id"] for r in opened] == [1,2] and [r["round_id"] for r in ready] == [1,2] and
                client.index(conn) < client.index(announce) < client.index(opened[0]) < client.index(ready[0]) <
                client.index(opened[1]) < client.index(ready[1]),
                "native client sent Ready before it had an approved round")
        admissions = list_events(host, "lobby_admitted", peer)
        seat = list_events(host, "seat_ready", peer)
        spawn = list_events(host, "spawn", peer)
        require(len(admissions) == 1 and len(seat) == len(spawn) == 2 and
                host.index(decision) < host.index(receipt) < host.index(admissions[0]) <
                host.index(seat[0]) < host.index(spawn[0]) < host.index(seat[1]) < host.index(spawn[1]),
                "authority admitted/spawned before received compatibility")
        left = one(host,"compatibility_left",peer)
        require(left["decision"]["reason"] == "compatible" and left["decision"]["received"] and left["had_seat"],
                "approved session not released")
        report_rows.append({"peer":peer,"host_decision_index":host.index(decision),
                            "host_receipt_index":host.index(receipt),"host_first_admission_index":host.index(admissions[0]),
                            "client_decision_index":client.index(announce),"client_round_one_ready_index":client.index(ready[0]),
                            "rounds_with_ready":[1,2],"rounds_with_spawns":[1,2]})
    left = list_events(host,"compatibility_left")
    require([ev["decision"]["remaining"] for ev in left] == [1,0] and left[-1]["lobby"]["seats"] == [] and
            left[-1]["actor_count"] == 0, "approved compatibility or roster ghost")
    ids = report["summary"]["observed_ids"]
    require(report["summary"]["accepted_ready_order"] == sorted(ids,reverse=order=="higher-first"), "native Ready order not exercised")
    require([r["winning_team"] for r in report["summary"]["rounds"]] == [2,1] and
            all(r["score_receipts"] == r["reset_receipts"] == 2 for r in report["summary"]["rounds"]),
            "lost existing fully confirmed captures or resets")
    return {"ready_order":order,"peers":report_rows,"rounds":report["summary"]["rounds"],
            "lobby_revisions":report["summary"]["lobby_revisions"],"compatibility_finally_empty":True}


def stage_identity(project, variant):
    """Stage an ordinary same-schema build with different static metadata. Not a runtime override."""
    if variant == "stale":
        profile = project / "authority_prep/relay_compatibility.gd"
        text = profile.read_text()
        change = 'const BUILD := "' + BUILD + '"'
        require(text.count(change) == 1, "build metadata anchor drift")
        profile.write_text(text.replace(change, 'const BUILD := "relay-local-v0"'))
    elif variant == "wrong_map":
        receiving = project / "receiving/relay_game.tscn"
        content = receiving.read_text()
        require(content.count(MAP) == 1, "the client map identity is not its actual scene")
        old = project / MAP.removeprefix("res://")
        moved = project / OTHER_MAP.removeprefix("res://")
        before = sha(old);old.rename(moved)
        require(before == sha(moved), "synthetic variant changed map geometry")
        receiving.write_text(content.replace(MAP,OTHER_MAP))


def check_negative(records, qa, ids):
    host = records["authority"]
    ready = one(host,"ready")
    require((ready["build"],ready["map"]) == (BUILD,MAP), "the negative authority is not exact G63")
    peer = ids["supported"]
    anchor = {"limit":2,"revision":1,"seats":[{"peer_id":peer,"team":1}],"size":1,"teams":[1,0]}
    for kind, (build, scene, reason, message) in CASES.items():
        client = records[kind]
        uid = ids[kind]
        conn = one(client,"connected")
        require((conn["id"],conn["build"],conn["map"]) == (uid,build,scene), f"{kind} variant was not a real normal client")
        shown = one(client,"compatibility_visible",uid)
        expected = {"compatible":False,"reason":reason,"message":message}
        called = one(host,"compatibility_decided",uid)
        receipt = one(host,"compatibility_receipt",uid)
        released = one(host,"compatibility_left",uid)
        closed = one(client,"compatibility_closed")
        label = one(qa[kind],"label_after_disconnect")
        quit_row = one(qa[kind],"ordinary_client_exit")
        require(qa[kind].index(label) < qa[kind].index(quit_row), "did not read label before ordinary exit")
        require((called["build"],called["map"]) == (build,scene) and called["decision"] == receipt["decision"] == shown["decision"] == expected,
                f"{kind} did not exchange one matching benign decision")
        require(closed["reason"] == reason and closed["actor_count"] == 0 and client.index(shown) < client.index(closed),
                f"{kind} was not cleanly disconnected after its visible reason")
        require(label["reason"] == reason and label["text"] == message+"\nClose this window to leave." and
                label["map"] == scene and label["round_id"] == label["actors"] == 0 and not label["has_game_camera"],
                f"{kind} native Label/replicas differ after disconnect")
        require(all(not list_events(client,e) for e in ("round_open","client_ready_sent","session","view_bound","objective")),
                f"{kind} was invited, readied or received a body/round")
        want = EMPTY if kind == "stale" else anchor
        remaining = 0 if kind == "stale" else 1
        require(called["lobby"] == receipt["lobby"] == released["lobby"] == want and
                called["actor_count"] == receipt["actor_count"] == released["actor_count"] == 0 and not released["had_seat"] and
                released["decision"] == dict(reason=reason,received=True,remaining=remaining),
                f"{kind} left a roster/body/compatibility ghost or changed the live seat")
        require(host.index(called) < host.index(receipt) < host.index(released), f"{kind} transport did not release after receipt")
    allowed = one(host,"compatibility_receipt",peer)
    admitted = one(host,"lobby_admitted",peer)
    seat = one(host,"seat_ready",peer)
    released = one(host,"compatibility_left",peer)
    dropped = one(host,"lobby_released",peer)
    done = one(host,"exit")
    native_approved = records["supported"]
    require(allowed["decision"]["compatible"] and allowed["lobby"] == EMPTY and allowed["actor_count"] == 0 and
            host.index(one(host,"compatibility_left",ids["stale"])) < host.index(allowed) < host.index(admitted) <
            host.index(one(host,"compatibility_decided",ids["wrong_map"])) <
            host.index(one(host,"compatibility_left",ids["wrong_map"])) < host.index(dropped) <= host.index(released) < host.index(done),
            "same authority did not preserve availability and the ordinary surviving seat")
    require(native_approved.index(one(native_approved,"compatibility_visible",peer)) <
            native_approved.index(one(native_approved,"round_open")) <
            native_approved.index(one(native_approved,"client_ready_sent",peer)) and
            admitted["ledger"] == anchor and seat["actor_count"] == 0 and
            dropped["ledger"] == {**EMPTY,"revision":2} and released["decision"]["remaining"] == 0 and
            done["code"] == 0 and not list_events(host,"spawn") and len(list_events(host,"lobby_admitted")) == 1,
            "no-ghost wave did not retain then release exactly one real seat without any actor")
    return {"stale_build_denied_without_seat":True,"wrong_map_denied_without_seat":True,
            "actual_client_labels_retained":True,"same_authority_stayed_up_then_served_approved_peer":True,
            "wrong_map_did_not_change_existing_accepted_seat":True,"positive_lobby_revisions_on_same_authority":[0,1,2],
            "no_actor_created_in_mixed_wave":True,"no_pending_profile_left":True}


def mismatch_run(godot, project, tools, manifest):
    with tempfile.TemporaryDirectory(prefix="relay-g63-denials-") as directory, contextlib.ExitStack() as resources:
        tmp=Path(directory)
        env=dict(os.environ)
        for key in ("HOME","XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            p=tmp/key;p.mkdir();env[key]=str(p)
        for key in ("RELAY_READY_FLAG","RELAY_QA_COMMAND","G63_QUIT"):
            env.pop(key,None)
        env["GODOT_SILENCE_ROOT_WARNING"]="1"
        slots = ("authority","stale","supported","wrong_map")
        sockets = {role:resources.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for role in slots}
        for sock in sockets.values():
            sock.bind((HOST,0))
        ports={role:sock.getsockname()[1] for role,sock in sockets.items()}
        processes={};logs={};binds={};ids={};flags={}
        ready=tmp/"approved_ready"
        deadline=time.monotonic()+NEGATIVE_WAVE_LIMIT

        def start(role):
            runtime=tmp/role
            tools.stage(manifest,runtime,project=project)
            stage_identity(runtime, role)
            actual=env.copy()
            if role!="authority":
                diagnostic=runtime/"verify";diagnostic.mkdir()
                shutil.copyfile(BASE/"launcher/verify/relay_compatibility_readback.gd",diagnostic/"relay_compatibility_readback.gd")
                (runtime/"override.cfg").write_text('[autoload]\nG63Readback="*res://verify/relay_compatibility_readback.gd"\n')
                flags[role]=tmp/f"{role}_ordinary_quit"
                actual["G63_QUIT"]=str(flags[role])
            if role=="supported":
                actual["RELAY_READY_FLAG"]=str(ready)
            path=tmp/f"{role}.log";logs[role]=path
            options=[godot,"--headless","--max-fps","120","--path",str(runtime),"--",
                     f"--role={'authority' if role=='authority' else 'client'}",f"--port={ports['authority']}"]
            if role!="authority":
                options.append(f"--bind-port={ports[role]}")
            sockets[role].close()
            child=subprocess.Popen(options,stdout=resources.enter_context(path.open("w")),stderr=subprocess.STDOUT,env=actual)
            processes[role]=child
            wait(lambda: list_events(tools.events(path), "ready" if role=="authority" else "connected"), f"{role} boot")
            bindings=tools.kernel_udp(child.pid)
            require(bindings == [[HOST,ports[role]]], f"{role} not explicitly localhost")
            binds[role]={"pid":child.pid,"udp":bindings}
            if role!="authority":
                ids[role]=one(tools.events(path),"connected")["id"]

        def wait(predicate, desc):
            end=min(time.monotonic()+7,deadline)
            while time.monotonic()<end:
                data=predicate()
                if data:
                    return data
                time.sleep(.018)
            tail="\n".join(f"[{s}] {logs[s].read_text(errors='replace')[-2200:]}" for s in logs)
            raise RuntimeError(f"{desc} not observed\n{tail}")

        def closed(role):
            wait(lambda:list_events(tools.events(logs[role]),"compatibility_closed") and
                 list_events(tools.events(logs["authority"]),"compatibility_left",ids[role]) and
                 list_events(read_qa(logs[role]), "label_after_disconnect"), f"{role} announced and left")
            flags[role].touch()
            require(processes[role].wait(timeout=3)==0, f"{role} ordinary client exit not zero")

        try:
            start("authority")
            start("stale")
            closed("stale")
            require(processes["authority"].poll() is None and tools.kernel_udp(processes["authority"].pid)==[[HOST,ports["authority"]]],
                    "initial denial closed the empty authority")
            start("supported")
            wait(lambda:list_events(tools.events(logs["authority"]),"compatibility_receipt",ids["supported"]) and
                 list_events(tools.events(logs["supported"]),"round_open"),"eligible client before its launcher's Ready gate")
            require(not list_events(tools.events(logs["authority"]),"lobby_admitted"), "compatible is not itself a lobby seat")
            ready.touch()
            wait(lambda:list_events(tools.events(logs["authority"]),"lobby_admitted",ids["supported"]), "approved client ordinary Ready")
            start("wrong_map")
            closed("wrong_map")
            require(processes["supported"].poll() is None and processes["authority"].poll() is None, "map rejection stopped a valid peer")
            flags["supported"].touch()
            require(processes["supported"].wait(timeout=4)==0 and processes["authority"].wait(timeout=5)==0, "mixed wave did not shut down cleanly")
            require(len({p.pid for p in processes.values()})==4 and len(set(ids.values()))==3 and min(ids.values())>1 and
                    len(set(ports.values()))==4 and all("ERROR:" not in p.read_text(errors="replace") for p in logs.values()),
                    "the mixed wave did not use distinct native peers/ports or had engine errors")
            records={role:tools.events(path) for role,path in logs.items()}
            qa={role:read_qa(path) for role,path in logs.items()}
            summary=check_negative(records,qa,ids)
            bad=copy.deepcopy(records)
            planted=one(bad["authority"],"compatibility_left",ids["stale"])
            planted["lobby"]["size"]=1
            planted["lobby"]["seats"]=[{"peer_id":ids["stale"],"team":1}]
            try:
                check_negative(bad,qa,ids)
            except ValueError as exc:
                summary["offline_planted_stale_seat_rejected"]=str(exc)
            else:
                raise ValueError("oracle missed deliberately planted old seat in a copied trace")
            return {"summary":summary,"binds":binds,"peers":ids,"exit_codes":[processes[r].returncode for r in slots],
                    "records":records,"diagnostic_readback":qa}
        finally:
            for process in processes.values():
                if process.poll() is None:
                    process.terminate()
            for process in processes.values():
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill();process.wait()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project",type=Path,default=BASE/"game")
    parser.add_argument("--godot",default=shutil.which("godot") or "godot")
    parser.add_argument("--report",type=Path,required=True)
    args=parser.parse_args()
    require(sys.platform.startswith("linux") and not args.report.exists(), "Linux and a new report path required")
    tools, manifest=reviewed_tools()
    require(subprocess.run([args.godot,"--version"],capture_output=True,text=True,timeout=8,check=True).stdout.strip()==ENGINE,
            "Godot executable is not the fixed known editor build")
    start=time.monotonic()
    failed=mismatch_run(args.godot,args.project,tools,manifest)
    passes={}
    t=time.monotonic()
    for order in ("lower-first","higher-first"):
        cfg=types.SimpleNamespace(workspace=None,project=args.project,mode="verify",godot=args.godot,ready_order=order)
        run=tools.launch(cfg,manifest)
        passes[order]={"compatibility_review":observe_positive(run,order),"original_native_round_proof":run}
        require(time.monotonic()-t < STOCK_TWO_ROUNDS_LIMIT, "bounded sequential round run exceeded envelope")
    bad=copy.deepcopy(passes["lower-first"]["original_native_round_proof"])
    client=bad["records"][1]
    mark=one(client,"compatibility_visible")
    client.remove(mark)
    first_ready=list_events(client,"client_ready_sent")[0]
    client.insert(client.index(first_ready)+1,mark)
    try:
        observe_positive(bad,"lower-first")
    except ValueError as exc:
        inversion=str(exc)
    else:
        raise ValueError("oracle missed planted Ready-before-compatibility chronology")
    output={"task":"G63","engine":ENGINE,"manifest_sha256":GATE_PIN,"elapsed_seconds":round(time.monotonic()-start,3),
            "native_mismatches":failed,"positive_replays":passes,"offline_ready_inversion_detected":inversion,
            "limits":["Linux source/headless and loopback only; no exported build, public endpoint or 20-player match",
                      "Same wire schema and declared metadata; not authentication, artifact integrity, or pre-handshake legacy-wire compatibility",
                      "Actual Godot Label property, no graphical pixel capture or human review"]}
    with args.report.open("x") as out:
        json.dump(output,out,indent=2);out.write("\n")
    print(json.dumps({"negative":failed["summary"],"positive":{k:v["compatibility_review"] for k,v in passes.items()},
                      "offline_ready_inversion_detected":inversion,"elapsed_seconds":output["elapsed_seconds"]},indent=2))


if __name__=="__main__":
    main()
