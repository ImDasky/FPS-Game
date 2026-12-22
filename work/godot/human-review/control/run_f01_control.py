#!/usr/bin/env python3
"""Private, reversible cue comparison in the manifest-pinned Relay receiver."""
from __future__ import annotations
import argparse
from contextlib import ExitStack
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

ROOT = Path(__file__).resolve().parent
COMMIT = "97372bca362328a010de239895db37ef713ea768"
MANIFEST_SHA = "9b10c781e5a93ef271995c4cc75e22d70006795b3086275f8d502bd7f25412d6"
LAUNCHER_SHA = "bf1a1cb32e9df0c99e4439836d73f9666e65de12e7ed7090f79c7bf8cb1d2cdb"
DRIVER_SHA = "de23bbbfb1f6c1d1dada10254ad515f32c2c7d2934412990e84720bec31523b8"
HUD_GUIDED = "Reach the marked zone beyond the doors."
HUD_CONCEALED = "Find and hold the objective."
OVERLAY = ROOT / "observer/relay_f01_cues.gd"


def require(ok, description):
    if not ok:
        raise RuntimeError(description)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_reference(receiver):
    folder = receiver / "launcher"
    source = folder / "launch_relay.py"
    require(sha(source) == LAUNCHER_SHA, "a different launcher needs a new review")
    require(sha(folder / "source_manifest.json") == MANIFEST_SHA, "refusing non-97372bca receiver manifest")
    require(sha(folder / "verify/relay_native_driver.gd") == DRIVER_SHA, "verification driver pin changed")
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("relay_97372bca_launcher", source)
    require(spec and spec.loader, "could not load pinned receiver launcher")
    launch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launch)
    return launch


def spots(log, partial=False):
    result = []
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True):
        if line.startswith("G31_CUES ") and (line.endswith("\n") or not partial):
            result.append(json.loads(line.removeprefix("G31_CUES ")))
    require(not [r for r in result if r["event"] == "fault"], "overlay refused the receiving cue contract")
    return result


def wait_modes(ps, logs, wanted):
    until = monotonic() + 12
    while monotonic() < until:
        observed = [spots(log, True) for log in logs[1:]]
        if all([r["mode"] for r in frames] == wanted for frames in observed):
            return observed
        if any(p.poll() is not None for p in ps):
            break
        sleep(.02)
    raise RuntimeError(f"did not observe {wanted}; read raw logs")


def spot_contract(records, expect):
    require(len(records) == len(expect), "wrong number of visual switches")
    original = records[0]["hud_after"]
    require(HUD_GUIDED in original, "guided readback lacks the original text")
    for row, mode in zip(records, expect, strict=True):
        target = original if mode == "guided" else original.replace(HUD_GUIDED, HUD_CONCEALED)
        require(row["before"] == row["after"], "a visual toggle affected protected state")
        require(row["cue_ids"] == records[0]["cue_ids"] and len(set(row["cue_ids"])) == 4, "cue identity changed")
        require(row["before"]["camera_id"] == records[0]["before"]["camera_id"] and row["before"]["camera_path"].endswith("/FirstPersonCamera"), "wrong first-person camera")
        require(row["before"]["collision_count"] > 0 and row["before"]["mesh_count"] > 4, "geometry spot check incomplete")
        require(row["visibility_after"] == [mode == "guided"] * 4 and row["hud_after"] == target, "change escaped the four corners and selected HUD line")
    return {k: records[0]["before"][k] for k in ("collision_sha256", "collision_count",
            "geometry_sha256_except_cue_visibility", "mesh_count", "goal_transform", "camera_fov", "camera_projection")}


def run_arm(launch, args, output, trial, check):
    output.mkdir(mode=0o700)
    switch_dir = output / "supervisor"
    switch_dir.mkdir(mode=0o700)
    flag = switch_dir / "conceal-cues"
    if not check and trial == "concealed":
        flag.touch(mode=0o600)
    manifest = launch.load_manifest()
    with TemporaryDirectory(prefix="relay-g31-") as name, ExitStack() as scope:
        tmp = Path(name)
        project = tmp / "project"
        launch.stage(manifest, project, project=args.receiver / "game")
        overlay_path = project / "relay_f01_cues.gd"
        shutil.copyfile(OVERLAY, overlay_path)
        autoloads = '[autoload]\nRelayF01Cues="*res://relay_f01_cues.gd"\n'
        if check:
            d = project / "verify"
            d.mkdir()
            shutil.copyfile(args.receiver / "launcher/verify/relay_native_driver.gd", d / "relay_native_driver.gd")
            autoloads += 'RelayNativeDriver="*res://verify/relay_native_driver.gd"\n'
        (project / "override.cfg").write_text(autoloads)
        common = dict(os.environ)
        common.pop("RELAY_F01_CUE_FLAG", None)
        common.pop("RELAY_QA_COMMAND", None)
        if not common.get("XAUTHORITY") and (Path.home() / ".Xauthority").is_file():
            common["XAUTHORITY"] = str(Path.home() / ".Xauthority")
        for key in ("HOME", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME"):
            path = tmp / key
            path.mkdir()
            common[key] = str(path)
        gate = tmp / "loopback-audited"
        common["RELAY_READY_FLAG"] = str(gate)
        common["GODOT_SILENCE_ROOT_WARNING"] = "1"
        sockets = [scope.enter_context(socket.socket(socket.AF_INET, socket.SOCK_DGRAM)) for _ in range(3)]
        for sock in sockets:
            sock.bind((launch.HOST, 0))
        ports = [sock.getsockname()[1] for sock in sockets]
        ps, logs, bindings = [], [], []
        try:
            for i, role in enumerate(("authority", "client", "client")):
                sockets[i].close()
                target = output / f"{i}-{role}.log"
                logs.append(target)
                params = [args.godot, "--path", str(project)]
                params += ["--headless"] if i == 0 or check else [
                    "--rendering-method", "gl_compatibility", "--audio-driver", "Dummy", "--resolution", "960x540", "--position", f"{40+i*55},{60+i*45}"]
                params += ["--", f"--role={role}", f"--port={ports[0]}"]
                env = common.copy()
                if i:
                    params.append(f"--bind-port={ports[i]}")
                    env["RELAY_F01_CUE_FLAG"] = str(flag.resolve())
                    if check:
                        env["RELAY_QA_COMMAND"] = str(tmp / f"command{i}.json")
                proc = subprocess.Popen(params, env=env, stdout=scope.enter_context(target.open("w")),
                                        stderr=subprocess.STDOUT)
                ps.append(proc)
                known = "ready" if i == 0 else "connected"
                launch.wait_for(ps, logs, lambda r: launch.many(r[i], known), f"{role} started")
                actual = launch.kernel_udp(proc.pid)
                require(actual == [[launch.HOST, ports[i]]], f"unexpected bind {actual}")
                bindings.append({"role": role, "pid": proc.pid, "actual": actual})
            gate.touch()
            if not check:
                print("Review clients started. The supervisor controls the private conceal-cues file. Close both windows when finished.", flush=True)
                while any(proc.poll() is None for proc in ps[1:]):
                    sleep(.2)
                ps[0].wait(timeout=8)
                require(all(p.returncode == 0 for p in ps), "review client or authority did not close cleanly")
                require(not any("ERROR:" in f.read_text(errors="replace") for f in logs), "review output has an engine error")
                return {"mode": "review", "actual_bindings": bindings,
                        "scope": "supervisor log only; reviewer decision and visuals not inferred"}
            wait_modes(ps, logs, ["guided"])
            sequence = ["guided"]
            if trial == "concealed":
                flag.touch(mode=0o600)
                sequence += ["concealed"]
                wait_modes(ps, logs, sequence)
                flag.unlink()
                sequence += ["guided"]
                wait_modes(ps, logs, sequence)
                flag.touch(mode=0o600)
                sequence += ["concealed"]
                wait_modes(ps, logs, sequence)
            outcome = launch.verification(ps, logs, tmp)
            require(all(p.returncode == 0 for p in ps), "an engine process failed")
            require(not any("ERROR:" in f.read_text(errors="replace") for f in logs), "engine errors in comparison")
            require(not spots(logs[0]), "presentation observer unexpectedly ran on authority")
            cue_logs = [spots(log) for log in logs[1:]]
            fingerprints = [spot_contract(r, sequence) for r in cue_logs]
            require(fingerprints[0] == fingerprints[1], "clients differ on protected route geometry")
            runtime_files = {entry["path"]: sha(project / entry["path"]) for entry in manifest["files"]}
            require(all(runtime_files[entry["path"]] == entry["sha256"] for entry in manifest["files"]), "a receiver runtime file changed")
            host = launch.events(logs[0])
            award = launch.single(host, "award")
            stages = [(r["data"]["session_phase"], r["data"]["objective_phase"], r["data"]["winner"])
                      for r in launch.many(host, "objective")]
            return {"mode": "headless", "score": {k: award["data"][k] for k in
                    ("hold_ticks", "winner", "score_team1", "score_team2")}, "phases": stages,
                    "source_game_unchanged": runtime_files, "actual_bindings": bindings,
                    "g25_default_receiving_summary": outcome, "zone_center": award["zone"],
                    "authority_capture_feet": award["positions"][str(outcome["observed_ids"][0])]["feet"],
                    "geometry_readback": fingerprints[0], "local_spots": cue_logs}
        finally:
            for proc in ps:
                if proc.poll() is None:
                    proc.terminate()
            for proc in ps:
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--receiver", type=Path, required=True, help="exact 97372bca self-contained Relay receiver")
    p.add_argument("--godot", default=shutil.which("godot") or "godot")
    p.add_argument("--output", type=Path, required=True, help="new private directory for supervisor and real logs")
    p.add_argument("--mode", choices=("check", "review"), default="check")
    p.add_argument("--arm", choices=("guided", "concealed"), default="guided", help="initial arm for graphical review")
    a = p.parse_args()
    a.receiver = a.receiver.resolve()
    a.output = a.output.resolve()
    launch = load_reference(a.receiver)
    a.output.mkdir(mode=0o700, parents=True)
    variants = ("guided", "concealed") if a.mode == "check" else (a.arm,)
    results = {arm: run_arm(launch, a, a.output / arm, arm, a.mode == "check") for arm in variants}
    if a.mode == "check":
        g, c = [results[k] for k in variants]
        for key in ("score", "phases", "geometry_readback", "source_game_unchanged", "zone_center"):
            require(g[key] == c[key], f"protected {key} differed between control and candidate")
    report = {"task": "G31", "receiver_commit": COMMIT, "runtime_manifest_sha256": MANIFEST_SHA,
              "supervisor_overlay_sha256": sha(OVERLAY), "runs": results,
              "limits": ["No human review was performed by this tool", "No rendered image evidence from headless check",
                         "No physical blocker was installed", "Cue perception remains to be tested by a person"]}
    (a.output / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if a.mode == "check":
        print(json.dumps({"pass": True, "readback": results["guided"]["geometry_readback"], "score": results["guided"]["score"]}))


if __name__ == "__main__":
    main()
