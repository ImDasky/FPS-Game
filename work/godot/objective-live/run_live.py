#!/usr/bin/env python3
"""Three audited localhost Godot processes for native G08/G16/G19/G23 composition."""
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
from tempfile import TemporaryDirectory
from time import monotonic, sleep

ROOT = Path(__file__).resolve().parent
LOCAL = "127.0.0.1"
EVENT_PREFIX = "G08 "
PINS = {
    "authority_prep/relay_session.gd": "3bbbcd00f66f44aa7f553827d40760d3d883a6d80a53caaca8a6f0f7f5b9fb65",
    "authority_prep/relay_session_link.gd": "c40c9cc0b22880a01e5a826982a102134bcf085161fd2a84d73838a861fc1953",
    "authority_prep/relay_round_smoke.gd": "d3247129ad3523220fb2b4e4b5c8925214e5ffb9d56e727102d575c16f2924dd",
    "movement_probe/relay_motion_link.gd": "651e19df610bb131c280ea0ca1e774d0000e6340a1383fcda9861bb6a5fce602",
    "objective/relay_objective.gd": "3e08f265d4ab56273b580f38d7e1837c1102858820def11e7874a6da64a47e8f",
    "authority/relay_objective_authority.gd": "a8c30d6c62eaf84b66f487e96b7a20afa96f75728daa2dd6b5153b46cb817ff0",
    "scenes/relay_slice.tscn": "5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27",
    "player/relay_player.tscn": "6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6",
    "player/relay_player.gd": "1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a",
}


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def network_bindings(pid: int) -> list:
    require(Path(f"/proc/{pid}/net").is_dir(), "Linux /proc required to audit real per-process binds")
    handles = set()
    for fd in Path(f"/proc/{pid}/fd").iterdir():
        try:
            link = os.readlink(fd)
        except FileNotFoundError:
            continue
        if link.startswith("socket:["):
            handles.add(link[8:-1])
    endpoints = []
    for kind in ("udp", "udp6", "tcp", "tcp6"):
        for line in Path(f"/proc/{pid}/net/{kind}").read_text().splitlines()[1:]:
            cols = line.split()
            if cols[9] not in handles:
                continue
            addr, port = cols[1].split(":")
            raw = b"".join(bytes.fromhex(addr[i:i+8])[::-1] for i in range(0, len(addr), 8))
            ip = ipaddress.ip_address(raw)
            if ip.version == 6 and ip.ipv4_mapped is not None:
                ip = ip.ipv4_mapped
            endpoints.append([kind[:3], str(ip), int(port, 16)])
    return sorted(endpoints)


def records(path: Path, tolerate_partial: bool = False) -> list:
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(EVENT_PREFIX):
            try:
                out.append(json.loads(line.removeprefix(EVENT_PREFIX)))
            except json.JSONDecodeError:
                if not tolerate_partial:
                    raise
    return out


def select(rows, name):
    return [e for e in rows if e["event"] == name]


def one(rows, name):
    selected = select(rows, name)
    require(len(selected) == 1, f"expected one {name}; got {len(selected)}")
    return selected[0]


def verify(runs, planted):
    authority, *clients = runs
    identities = sorted(one(r, "connected")["id"] for r in clients)
    require(len(set(identities)) == 2 and identities[0] > 1, "two distinct process IDs required")
    expected_ids = set(identities)
    roles = ["authority", "client", "client"]
    for rows, role in zip(runs, roles, strict=True):
        require(all(row["role"] == role for row in rows) and one(rows, "exit")["code"] == 0, "role/exit mismatch")
        states = select(rows, "state")
        active = [frame for frame in states if frame["phase"] == "ACTIVE"]
        ended = [frame for frame in states if frame["phase"] == "ENDED"]
        require(len(active) == len(ended) == 1 and active[0]["ids"] == identities and ended[0]["ids"] == [], "G08 roster lifecycle differed")
    spawns = select(authority, "spawn")
    require([(s["id"], s["slot"]) for s in spawns] == list(zip(identities, (0, 1))), "authored slots not verified")
    start = one(authority, "start_walk")
    finish = one(authority, "walk_finished")
    require(start["id"] == finish["id"] == identities[0], "wrong moving seat")
    require(abs(start["actor"][0] + .6) < .002 and abs(start["actor"][2] - 9.) < .002, "left route did not start at its stock marker")
    require(finish["walk_ticks"] >= 175 and finish["grounded_walk_ticks"] >= finish["walk_ticks"] - 2
            and abs(finish["actor"][0] + .6) < .002 and finish["observer"] == start["observer"],
            "one grounded body must follow the original left lane and the other stay at its start")
    remote_axes = [event for rows in clients for event in select(rows, "g23_local_axes")]
    server_axes = select(authority, "g23_authority_axes")
    for events in (remote_axes, server_axes):
        require([(e["id"], e["axes"]) for e in events] == [(identities[0], [0, 1]), (identities[0], [0, 0])],
                "remote axes did not follow G16 client→authority lane")
    authority_frames = [e["data"] for e in select(authority, "g23_objective_state")]
    for rows in clients:
        seen = select(rows, "g23_objective_state")
        require([r["data"] for r in seen] == authority_frames and seen[-1]["observed_pose_frame"] >= 2,
                "client did not receive identical ordered objective snapshots alongside actual pose stream")
    require(authority_frames[0]["teams"] == [{"peer_id": identities[0], "team": 2}, {"peer_id": identities[1], "team": 1}],
            "team choice is not the explicit host mapping")
    phase_trace = [(f["session_phase"], f["objective_phase"]) for f in authority_frames]
    acks = select(authority, "g23_matching_echo")
    terminal_echoes = [e for e in acks if e["kind"] == "terminal"]
    require({e["id"] for e in terminal_echoes} == expected_ids and len(terminal_echoes) == 2
            and all(e["data"] == authority_frames[-1] for e in terminal_echoes), "terminal objective receipt missing")
    if planted:
        require(len(select(authority, "planted_blocker")) == 1 and finish["wall_contacts"] > 0
                and abs(finish["actor"][2] - 1.7) < .01 and not select(authority, "g23_authority_award")
                and not [e for e in acks if e["kind"] == "award"] and not finish["capture_acknowledgements"],
                "blocked control did not prevent both scoring and capture receipts")
        require(phase_trace == [("active", "neutral"), ("ended", "neutral")]
                and authority_frames[-1]["winner"] == 0, "false hold or score from blocked route")
    else:
        require(phase_trace == [("active", "neutral"), ("active", "holding"), ("active", "captured"), ("ended", "captured")],
                f"unexpected live transitions: {phase_trace}")
        award = one(authority, "g23_authority_award")["data"]
        require(award == authority_frames[-2] and award["winner"] == 2 and award["score_team1"] == 0 and award["score_team2"] == 1
                and award["hold_ticks"] == 60 and award["server_tick"] - authority_frames[1]["server_tick"] == 59,
                "wrong authority score, holder or time")
        echoes = [e for e in acks if e["kind"] == "award"]
        require(len(echoes) == 2 and {e["id"] for e in echoes} == expected_ids and all(e["data"] == award for e in echoes),
                "both peers did not observe the identical capture")
        require(finish["wall_contacts"] == 0 and abs(finish["actor"][2] + 3.1) < .25, "capture was not at the original objective route's end")
    require(sorted(e["id"] for e in select(authority, "removed")) == identities, "body cleanup missing")
    return {"client_ids": identities, "stages": phase_trace, "walk": finish, "first_objective": authority_frames[0],
            "terminal": authority_frames[-1], "objective_result_echoes": acks}


def simulate(project: Path, godot: str, folder: Path, planted: bool, out: Path):
    flag = folder / "socket-audit-complete"
    env = {**os.environ, "G08_START_FLAG": str(flag), "G23_PLANTED_ROUTE": str(int(planted))}
    for key in ("HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME"):
        var = folder / key
        var.mkdir()
        env[key] = str(var)
    with ExitStack() as stack:
        ps, logs, binds = [], [], []
        sockets = [stack.enter_context(socket.socket(socket.AF_INET, socket.SOCK_DGRAM)) for _ in range(3)]
        for fd in sockets:
            fd.bind((LOCAL, 0))
        ports = [fd.getsockname()[1] for fd in sockets]
        try:
            for i, role in enumerate(("authority", "client", "client")):
                sockets[i].close()
                path = out / (f"{i}-{role}.log")
                logs.append(path)
                fp = stack.enter_context(path.open("w", encoding="utf-8"))
                argv = [godot, "--headless", "--path", str(project),
                        "res://live_probe/relay_live_objective_smoke.tscn", "--",
                        f"--role={role}", f"--port={ports[0]}"]
                if i:
                    argv += [f"--bind-port={ports[i]}"]
                p = subprocess.Popen(argv, env=env, stdout=fp, stderr=subprocess.STDOUT)
                ps.append(p)
                expected_event = "connected" if i else "bound"
                until = monotonic() + 12
                while p.poll() is None and monotonic() < until and not select(records(path, True), expected_event):
                    sleep(.025)
                require(p.poll() is None and select(records(path, True), expected_event), f"{role} did not start; see {path.name}")
                bound = network_bindings(p.pid)
                require(bound == [["udp", LOCAL, ports[i]]], f"non-expected socket bind: {bound}")
                binds.append({"pid": p.pid, "role": role, "bindings": bound})
            flag.touch()
            for p in ps:
                p.wait(timeout=27)
            previews = [f.read_text(encoding="utf-8", errors="replace") for f in logs]
            require(all(p.returncode == 0 for p in ps) and not any("ERROR:" in f for f in previews), "Godot process failed; inspect run logs")
            rows = [records(log) for log in logs]
            return {"sockets": binds, "receipts": verify(rows, planted), "logs": [p.name for p in logs]}
        finally:
            for p in ps:
                if p.poll() is None:
                    p.terminate()
            for p in ps:
                try:
                    p.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot4")
    parser.add_argument("--boot", type=Path, required=True, help="pinned G08/G16 files")
    parser.add_argument("--pilot", type=Path, required=True, help="pinned G07 receiver")
    parser.add_argument("--g12", type=Path, required=True, help="pinned G12 score script")
    parser.add_argument("--g19", type=Path, required=True, help="pinned G19 composition script")
    parser.add_argument("--output", type=Path, required=True, help="fresh output directory")
    args = parser.parse_args()
    files = {
        p: args.boot / p if p.startswith(("authority_prep/", "movement_probe/")) else args.pilot / p
        for p in PINS if p not in ("objective/relay_objective.gd", "authority/relay_objective_authority.gd")
    }
    files.update({
        "objective/relay_objective.gd": args.g12, "authority/relay_objective_authority.gd": args.g19,
        "authority/relay_objective_wire.gd": ROOT / "authority/relay_objective_wire.gd",
        "live_probe/relay_live_objective_smoke.gd": ROOT / "live_probe/relay_live_objective_smoke.gd",
        "live_probe/relay_live_objective_smoke.tscn": ROOT / "live_probe/relay_live_objective_smoke.tscn",
        "project.godot": ROOT / "live_probe/fixture_project.godot"})
    args.output.mkdir(parents=True)
    with TemporaryDirectory(prefix="g23-objective-") as staging:
        tmp = Path(staging)
        project = tmp / "project"
        hashes = {}
        for relative, path in files.items():
            target = project / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            hashes[relative] = hashlib.sha256(target.read_bytes()).hexdigest()
            require(relative not in PINS or hashes[relative] == PINS[relative], f"unapproved fixture pin for {relative}")
        evidence = {"task": "G23", "scope": "three real loopback Godot processes; diagnostic axes, not human play",
                    "input_sha256": hashes, "runs": {}}
        for trial, plant in (("candidate", False), ("blocked", True)):
            folder = args.output / trial
            folder.mkdir()
            work = tmp / trial
            work.mkdir()
            evidence["runs"][trial] = simulate(project, args.godot, work, plant, folder)
        (args.output / "result.json").write_text(json.dumps(evidence, indent=2) + "\n")
        print(json.dumps({name: {"phases": run["receipts"]["stages"],
                                "end_z": run["receipts"]["walk"]["actor"][2],
                                "wall_contacts": run["receipts"]["walk"]["wall_contacts"]}
                          for name, run in evidence["runs"].items()}))


if __name__ == "__main__":
    main()
