#!/usr/bin/env python3
"""Stage exact Relay source inputs in a new project and execute the Godot G12 probe."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
REQUIRED_CONTROL_FAILURES = {"round_1_walk_reached_and_captured", "two_rounds_once_per_team"}
PREFIX = "G12_OBJECTIVE "


def run(project: Path, godot: str, out: Path, case: str, plant: bool, env: dict[str, str]) -> dict:
    argv = [godot, "--headless", "--path", str(project), "--fixed-fps", "60",
            "res://tests/relay_objective_probe.tscn", "--"]
    if plant:
        argv.append("--plant-route-blocker")
    result = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            env=env, text=True, encoding="utf-8", timeout=30, check=False)
    (out / (case + ".log")).write_text(result.stdout, encoding="utf-8")
    emitted = [line[len(PREFIX):] for line in result.stdout.splitlines() if line.startswith(PREFIX)]
    if len(emitted) != 1 or "SCRIPT ERROR:" in result.stdout or "ERROR:" in result.stdout:
        raise RuntimeError(f"{case}: bad/no engine packet; see {case}.log")
    record = json.loads(emitted[0])
    if record["pass"] is plant or result.returncode != (1 if plant else 0):
        raise RuntimeError(f"{case}: unexpected outcome or status {result.returncode}")
    checks = record["checks"]
    failed = {key for key, ok in checks.items() if not ok}
    expected = REQUIRED_CONTROL_FAILURES if plant else set()
    if failed != expected:
        raise RuntimeError(f"{case}: failed {sorted(failed)}, expected {sorted(expected)}")
    routes = record["route_rounds"]
    if plant and (len(routes) != 1 or routes[0]["winner"] != 0 or routes[0]["entry_tick"] != -1 or
                  routes[0]["blocker_collision_samples"] <= 0 or record["capture_events"]):
        raise RuntimeError("planted route blocker did not physically prevent reaching the objective")
    if not plant and (len(routes) != 2 or len(record["capture_events"]) != 2 or
                      [r["winner"] for r in routes] != [1, 2]):
        raise RuntimeError("both provisional rounds must traverse and capture once")
    return {"exit": result.returncode, "result": record}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--godot", default="godot4")
    p.add_argument("--slice", required=True, type=Path, help="path to self-contained G03 relay_slice.tscn")
    p.add_argument("--player-dir", required=True, type=Path, help="directory containing G04 player .gd and .tscn")
    p.add_argument("--output", required=True, type=Path, help="new output directory; never overwrite former evidence")
    a = p.parse_args()
    a.output.mkdir(parents=True)
    files = {"project.godot": ROOT / "tests/fixture_project.godot", "scenes/relay_slice.tscn": a.slice,
             "player/relay_player.tscn": a.player_dir / "relay_player.tscn",
             "player/relay_player.gd": a.player_dir / "relay_player.gd",
             "objective/relay_objective.gd": ROOT / "objective/relay_objective.gd",
             "tests/relay_objective_probe.gd": ROOT / "tests/relay_objective_probe.gd",
             "tests/relay_objective_probe.tscn": ROOT / "tests/relay_objective_probe.tscn"}
    inputs = {}
    with TemporaryDirectory(prefix="godot-relay-g12-") as tmp:
        folder = Path(tmp)
        project = folder / "project"
        for dst, src in files.items():
            dest = project / dst
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
            inputs[dst] = hashlib.sha256(dest.read_bytes()).hexdigest()
        env = os.environ.copy()
        for key in ("XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME"):
            writable = folder / key.lower()
            writable.mkdir()
            env[key] = str(writable)
        results = {c: run(project, a.godot, a.output, c, plant, env)
                   for c, plant in (("candidate_a", False), ("candidate_b", False), ("blocked_route", True))}
        if results["candidate_a"] != results["candidate_b"]:
            raise RuntimeError("The two independent replay processes differed")
    evidence = {"scope": "G12 supporting Godot fixture; no network, human approval, or combat",
                "input_sha256": inputs, "candidate_repeats_exactly": True, "runs": results}
    (a.output / "result.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passes": len(results["candidate_a"]["result"]["checks"]),
                      "candidate_round_ticks": [r["round_ticks"] for r in results["candidate_a"]["result"]["route_rounds"]],
                      "matched_repeat": True,
                      "negative_exit": results["blocked_route"]["exit"], "output": str(a.output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
