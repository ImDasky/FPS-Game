#!/usr/bin/env python3
"""Replay the isolated, pinned G44 authority respawn fixture in native Godot."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

PIN = "4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0"
PREFIX = "G50_RESPAWN "
FIXTURE = (
    "tests/g50_local_motion.gd", "tests/g50_eligibility_projection.gd",
    "tests/g50_respawn.gd", "tests/g50_respawn.tscn",
)
ARMS = {
    "prototype": (0, 23, set()),
    "no-event": (0, 9, set()),
    "plant-no-eligibility-filter": (1, 23, {
        "unavailable_target_excluded_same_tick", "no_capture_from_suspended_body",
    }),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def verify_source(root):
    manifest = root / "source_manifest.json"
    require(sha(manifest) == PIN, "different G44 source manifest")
    entries = json.loads(manifest.read_text(encoding="utf-8"))["files"]
    require(len(entries) == 18, "wrong number of untouched G44 runtime files")
    require(all(sha(root / "game" / e["path"]) == e["sha256"] for e in entries), "exact candidate runtime source changed")
    return {n: sha(root / "game" / n) for n in FIXTURE}


def run(root, godot, arm):
    with tempfile.TemporaryDirectory(prefix="relay-g50-") as scratch:
        env = os.environ.copy()
        for key, sub in (
            ("XDG_DATA_HOME", "data"),
            ("XDG_CONFIG_HOME", "config"),
            ("XDG_CACHE_HOME", "cache"),
            ("XDG_RUNTIME_DIR", "runtime"),
        ):
            directory = Path(scratch) / sub
            directory.mkdir(mode=0o700)
            env[key] = str(directory)
        result = subprocess.run(
            [godot, "--headless", "--path", str(root / "game"), "--fixed-fps", "60",
             "res://tests/g50_respawn.tscn", "--", f"--arm={arm}"],
            text=True, capture_output=True, env=env, timeout=12,
        )
    code, count, failures = ARMS[arm]
    logs = (result.stdout + "\n" + result.stderr).splitlines()
    require(result.returncode == code and not any(line.startswith(("ERROR:", "WARNING:", "SCRIPT ERROR:")) for line in logs),
            f"{arm}: exit {result.returncode}, engine errors: {logs[:12]}")
    outputs = [json.loads(line[len(PREFIX):]) for line in logs if line.startswith(PREFIX)]
    require(len(outputs) == 1, f"{arm}: missing native record")
    data = outputs[0]
    require(data["arm"] == arm and data["status"] == ("PASS" if code == 0 else "FAIL") and len(data["checks"]) == count and
            {k for k, v in data["checks"].items() if v is not True} == failures,
            f"{arm}: unexpected native checks")
    return data


def hash_trace(trace):
    return hashlib.sha256(json.dumps(trace, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        parser.error("a fresh report path is required")
    pin = verify_source(args.root)
    outcomes = {arm: run(args.root, args.godot, arm) for arm in ARMS}
    require(pin == verify_source(args.root), "input source drifted during native run")
    trial, present, plant = outcomes.values()
    trace = trial["other_trace"]
    require(trace == present["other_trace"] == plant["other_trace"] and [x[0] for x in trace] == list(range(1, 117)),
            "other peer's timeline diverged from exact no-event and planted traces")
    omitted = trial["paused_target_frames"]
    require([x[0] for x in omitted] == list(range(30, 101)) and all(x[1:] == [0,0,0,0] for x in omitted),
            "absent target contributed occupancy, hold or score")
    require(trial["awards"] == [] and present["awards"] == plant["awards"] and len(plant["awards"]) == 1 and
            plant["awards"][0]["winner"] == 1 and plant["awards"][0]["hold_ticks"] == 60,
            "native scoring detector control did not identify the omission")
    require(trial["metrics"]["old_target_epoch"] == 1 and trial["metrics"]["returned_target_epoch"] == 3 and
            trial["metrics"]["other_epoch"] == 2, "per-actor epoch ownership drift")
    report = {
        "task": "G50",
        "status": "pass",
        "g44_manifest_sha256": PIN,
        "fixture_sha256": pin,
        "scope": "detached OfflineMultiplayerPeer physical authority using exact G44 runtime sources and three test-only scripts; no network or default integration",
        "clocks": {"matching_other_actor_ticks": len(trace), "unavailable_ticks": len(omitted)},
        "other_body_trace_sha256": hash_trace(trace),
        "other_start_and_end_feet": [trace[0][1], trace[-1][1]],
        "arms": {
            arm: {
                **{k: v for k, v in data.items() if k not in ("other_trace","paused_target_frames")},
                "native_exit_code": ARMS[arm][0],
                "paused_objective_trace_sha256": hash_trace(data["paused_target_frames"]),
            } for arm, data in outcomes.items()
        },
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x", encoding="utf-8") as f:
        json.dump(report,f,indent=2,sort_keys=True)
        f.write("\n")
    print("G50 PASS: 23 native checks; 71 absent ticks; all 116 unaffected-peer samples equal; real planted G12 score detected.")


if __name__ == "__main__":
    main()
