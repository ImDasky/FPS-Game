#!/usr/bin/env python3
"""Starts three real Godot processes. Binds each socket to IPv4 loopback; Linux verifies the bindings."""
import argparse
import copy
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

ROOT = Path(__file__).resolve().parent
LOOPBACK = "127.0.0.1"
BUILD, MAP = "g05.1", "relay-bootstrap-fixture"


def require(value, detail):
    if not value:
        raise ValueError(detail)


def events(path):
    return [json.loads(line[4:]) for line in path.read_text(errors="replace").splitlines() if line.startswith("G05 ")]


def validate(runs):
    """Independent checks: compare observed IDs cross-process, do not trust pass banners."""
    expected_roles = ["authority", "client", "client"]
    for role, rows in zip(expected_roles, runs, strict=True):
        require(rows and all(row["role"] == role for row in rows), "role mismatch")
        require([r["code"] for r in rows if r["event"] == "exit"] == [0], "missing clean exit")
    def one(rows, event):
        selected = [r for r in rows if r["event"] == event]
        require(len(selected) == 1, f"expected exactly one {event}")
        return selected[0]
    a = runs[0]
    identity = one(a, "ready")
    require(identity["id"] == 1 and identity["build"] == BUILD and identity["map"] == MAP, "bad server identity")
    client_ids = sorted(one(rows, "connected")["id"] for rows in runs[1:])
    require(len(client_ids) == len(set(client_ids)) == 2 and min(client_ids) > 1, "client identities not distinct")
    for rows in runs:
        roster = one(rows, "roster")
        require(roster["ids"] == client_ids, "roster mismatch across processes")
        require(roster["build"] == BUILD and roster["map"] == MAP, "build or map differs from expected")
    require(one(a, "all_seen")["ids"] == client_ids, "authority not done")
    for event in ("peer_ready", "receipt", "peer_left"):
        require(sorted(r["id"] for r in a if r["event"] == event) == client_ids, f"wrong {event} set")
    for rows in runs[1:]:
        require(one(rows, "released")["id"] == one(rows, "connected")["id"], "bad release")
    return client_ids


def kernel_udp_bindings(pid):
    """Linux only. Match actual kernel UDP sockets to this specific Godot PID."""
    fds = Path(f"/proc/{pid}/fd")
    inodes = set()
    for fd in fds.iterdir():
        try:
            link = os.readlink(fd)
        except FileNotFoundError:
            continue
        if link.startswith("socket:["):
            inodes.add(link[8:-1])
    sockets = []
    for protocol in ("udp", "udp6"):
        table = Path(f"/proc/{pid}/net/{protocol}")
        if not table.is_file():
            continue
        for line in table.read_text().splitlines()[1:]:
            cols = line.split()
            if cols[9] not in inodes:
                continue
            addr, port = cols[1].split(":")
            raw = b"".join(bytes.fromhex(addr[i:i+8])[::-1] for i in range(0, len(addr), 8))
            ip = ipaddress.ip_address(raw)
            if ip.version == 6 and ip.ipv4_mapped is not None:
                ip = ip.ipv4_mapped
            sockets.append([str(ip), int(port, 16)])
    return sorted(sockets)


def wait_for_log(process, path, event, timeout=12):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if any(r["event"] == event for r in events(path)):
            return
        if process.poll() is not None:
            break
        time.sleep(0.025)
    raise RuntimeError(f"{event} missing: {path.read_text(errors='replace')[-2500:]}")


def run(godot):
    require(sys.platform.startswith("linux"), "This validation requires Linux /proc for actual socket auditing.")
    with tempfile.TemporaryDirectory(prefix="relay-net-") as tmpname:
        tmp = Path(tmpname)
        # Standalone fixture sandbox; never import or write .godot into a source project.
        (tmp / "project").mkdir()
        shutil.copy2(ROOT / "project.godot", tmp / "project")
        shutil.copytree(ROOT / "net_smoke", tmp / "project/net_smoke", ignore=shutil.ignore_patterns("*.uid"))
        dirs = {name: str(tmp/name.lower()) for name in ("HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME")}
        for x in dirs.values():
            Path(x).mkdir()
        env = {**os.environ, **dirs, "G05_START_FLAG": str(tmp/"audit-complete"), "GODOT_SILENCE_ROOT_WARNING": "1"}
        reserved, procs, handles, logs, observations = [], [], [], [], []
        try:
            for _ in range(3):
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                reserved.append(s)
                s.bind((LOOPBACK, 0))
            ports = [s.getsockname()[1] for s in reserved]
            for idx, role in enumerate(["authority", "client", "client"]):
                reserved[idx].close()
                log = tmp/f"{idx}.log"
                out = log.open("w")
                logs.append(log); handles.append(out)
                args = [godot, "--headless", "--path", str(tmp/"project"), "res://net_smoke/session_probe.tscn",
                        "--", f"--role={role}", f"--port={ports[0]}"]
                if idx:
                    args.append(f"--bind-port={ports[idx]}")
                proc = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT, env=env)
                procs.append(proc)
                wait_for_log(proc, log, "ready" if idx == 0 else "connected")
                actual = kernel_udp_bindings(proc.pid)
                require(actual == [[LOOPBACK, ports[idx]]], f"unexpected UDP binds for {role}: {actual}")
                observations.append({"process": idx, "pid": proc.pid, "role": role, "bound": actual})
            (tmp/"audit-complete").touch()
            for proc in procs:
                proc.wait(timeout=24)
            raw = [path.read_text(errors="replace") for path in logs]
            require(all(proc.returncode == 0 for proc in procs), "Godot diagnostic failed: " + "\n".join(raw)[-4000:])
            require(not any("SCRIPT ERROR:" in body or "ERROR:" in body for body in raw), "engine error in logs:\n" + "\n".join(raw)[-12000:])
            records = [events(path) for path in logs]
            ids = validate(records)
            # Deliberately inconsistent evidence, not a network request. This must fail validation.
            bad = copy.deepcopy(records)
            for r in bad[2]:
                if r["event"] == "roster":
                    r["ids"] = [ids[0], ids[0]]
            try:
                validate(bad)
            except ValueError as exc:
                require(str(exc) == "roster mismatch across processes", "negative control caught the wrong thing")
            else:
                raise AssertionError("independent verifier accepted inconsistent participant roster")
            return {"task": "G05", "state": "two-client loopback source-fixture smoke passed",
                    "engine": next(r["engine"] for r in records[0] if r["event"] == "bound"),
                    "transport": "Godot high-level ENet/UDP; headless Linux; no wildcard bind",
                    "processes": observations, "observed_participants": ids,
                    "exit_codes": [p.returncode for p in procs], "events": records,
                    "planted_control": "duplicate client roster in offline record rejected",
                    "limits": ["no exported game or dedicated-server package", "no gameplay scene or replicated movement",
                               "no 20-player load, latency, bandwidth or fairness result", "no plan gate promoted"]}
        finally:
            for proc in procs:
                if proc.poll() is None:
                    proc.terminate()
            for proc in procs:
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill(); proc.wait()
            for s in reserved: s.close()
            for h in handles: h.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default=shutil.which("godot") or "godot")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = run(args.godot)
    text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text)
    else:
        print(text, end="")
