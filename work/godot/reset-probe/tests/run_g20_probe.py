#!/usr/bin/env python3
"""Replay an isolated, offline G08/G13 composition and compare native physics traces."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


FIXTURE = "res://tests/g20_authority_reset_probe.tscn"
TOKEN = "G20_AUTHORITY_RESET "
EXPECTED_INPUTS = {
    "g03_scene": "5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27",
    "g04_player": "1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a",
    "g08_session": "3bbbcd00f66f44aa7f553827d40760d3d883a6d80a53caaca8a6f0f7f5b9fb65",
    "g13_checkpoint": "99beb6ceda350a0aea34805a82709928dd38d321f6c6643324caa4773871eae4",
}
EXPECTED_FAILURES = {
    "baseline": set(),
    "no-reset": set(),
    "retain-old-command": {
        "old_intent_does_not_restart_reset_actor",
        "reset_actor_cached_intent_cleared",
    },
    "clear-all-commands": {
        "unrelated_actor_intent_not_cleared",
        "other_continues_at_separate_intended_speed_on_reset_tick",
        "non_reset_actor_continues_through_owner_idle_window",
    },
}


def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def run_arm(binary, project, arm):
    with tempfile.TemporaryDirectory(prefix="godot-g20-") as cache:
        env = os.environ.copy()
        for key, name in (
            ("XDG_DATA_HOME", "data"),
            ("XDG_CONFIG_HOME", "config"),
            ("XDG_CACHE_HOME", "cache"),
            ("XDG_RUNTIME_DIR", "runtime"),
        ):
            item = Path(cache) / name
            item.mkdir(mode=0o700)
            env[key] = str(item)
        run = subprocess.run(
            [binary, "--headless", "--path", str(project), "--fixed-fps", "60",
             FIXTURE, "--", f"--arm={arm}"],
            env=env, capture_output=True, text=True, timeout=20,
        )
    lines = (run.stdout + "\n" + run.stderr).splitlines()
    errors = [line for line in lines if line.startswith(("ERROR:", "WARNING:", "SCRIPT ERROR:"))]
    require(not errors, f"{arm}: Godot errors: {errors}")
    matches = [json.loads(line[len(TOKEN):]) for line in lines if line.startswith(TOKEN)]
    require(len(matches) == 1, f"{arm}: expected one engine report; exit={run.returncode}")
    report = matches[0]
    failures = {key for key, result in report["checks"].items() if result is not True}
    expected = EXPECTED_FAILURES[arm]
    require(failures == expected, f"{arm}: failed {sorted(failures)}, expected {sorted(expected)}")
    require(run.returncode == int(bool(expected)), f"{arm}: wrong process status {run.returncode}")
    require(report["inputs"] == EXPECTED_INPUTS, f"{arm}: fixture input changed")
    require(report["arm"] == arm, f"{arm}: incorrect arm")
    return report


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--godot", default="godot")
    args.add_argument("--project", type=Path, default=Path(__file__).resolve().parent.parent)
    args.add_argument("--output", type=Path)
    ns = args.parse_args()
    arms = {arm: run_arm(ns.godot, ns.project, arm) for arm in EXPECTED_FAILURES}
    main = arms["baseline"]
    require(len(main["checks"]) == 26, "baseline local check count changed")
    require(main["counts"] == {"11": 1, "29": 0}, "wrong actor checkpoint count")
    require(main["applied_at"] == main["queued_at"] + 1, "baseline did not reset on next physics tick")
    require(arms["no-reset"]["applied_at"] == -1, "no-reset arm did reset")
    baseline_trace = main["second_trace"]
    require(len(baseline_trace) == 102, "baseline trace must contain all 102 physics ticks")
    require([row[0] for row in baseline_trace] == list(range(1, 103)), "baseline trace tick coverage")
    for nonmutating in ("no-reset", "retain-old-command"):
        require(arms[nonmutating]["second_trace"] == baseline_trace, f"{nonmutating}: unintended second actor changes")
    cleared_trace = arms["clear-all-commands"]["second_trace"]
    first_difference = next((old[0] for old, new in zip(baseline_trace, cleared_trace, strict=True) if old != new), None)
    require(first_difference == main["applied_at"], "whole-cache negative must diverge at checkpoint tick")
    require(abs(cleared_trace[-1][3] - baseline_trace[-1][3]) > 1.0, "whole-cache negative did not meaningfully block the other actor")
    require(arms["retain-old-command"]["metrics"]["owner_drift_before_fresh_command_m"] > 1.0, "stale A input did not meaningfully re-drive the reset actor")
    out = {
        "status": "pass",
        "scope": "one OfflineMultiplayerPeer authority; two G08 CharacterBody3D actors; no network peers, RPCs or real input",
        "inputs": EXPECTED_INPUTS,
        "engine": main["engine"],
        "reports": {
            arm: {
                **{key: value for key, value in item.items() if key not in ("second_trace", "inputs", "engine")},
                "second_trace_102_ticks_sha256": hashlib.sha256(canonical_bytes(item["second_trace"])).hexdigest(),
            }
            for arm, item in arms.items()
        },
        "matched_second_actor_ticks_vs_no_reset": len(baseline_trace),
        "matched_second_actor_ticks_vs_retained_owner_command": len(baseline_trace),
        "clear_all_first_affected_tick": first_difference,
        "clear_all_final_other_position_error_m": abs(cleared_trace[-1][3] - baseline_trace[-1][3]),
    }
    encoded = json.dumps(out, indent=2, sort_keys=True) + "\n"
    if ns.output is not None:
        ns.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
