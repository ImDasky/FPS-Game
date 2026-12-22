#!/usr/bin/env python3
"""Run the pinned two-seat G41 local authority and check its actual allocation trace."""

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


INPUTS = {
    "ledger_script": ("lobby/admission_ledger.gd", "24021458144ff07423349c6819b4d225f333b6fd9478c5d146b898a163bea1ba"),
    "g08_session": ("authority_prep/relay_session.gd", "3bbbcd00f66f44aa7f553827d40760d3d883a6d80a53caaca8a6f0f7f5b9fb65"),
    "g03_map": ("scenes/relay_slice.tscn", "5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27"),
    "g04_player_scene": ("player/relay_player.tscn", "6692fda46f00568f8713e1bd462920eadb1478a6a3f5be14ee8d08fcf0d875e6"),
    "g04_player_script": ("player/relay_player.gd", "1e9cf7240105b5e26e66c9f25085c4ce7c3d62346eeb66f25f28e2be5f035f7a"),
}
SCENE = "res://tests/g41_handoff_smoke.tscn"
PREFIX = "G41_HANDOFF "


def check(ok, what):
    if not ok:
        raise ValueError(what)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def side_ok(position, team):
    want = (0.6 if team == 1 else -0.6, 0, 9)
    return len(position) == 3 and all(abs(got - expected) < 0.002 for got, expected in zip(position, want))


def trace_contract(data):
    """Read facts from the engine's observed allocations, not its PASS flag."""
    trace = data["trace"]
    expected_rosters = [
        ("first_full_lobby", 2, {11: 1, 29: 2}),
        ("vacancy", 3, {11: 1}),
        ("replacement_lobby", 4, {11: 1, 43: 2}),
        ("final_lobby", 6, {}),
    ]
    for name, rev, mapping in expected_rosters:
        state = trace[name]
        peers = {row["peer_id"]: row["team"] for row in state["seats"]}
        check(state["revision"] == rev and state["size"] == len(mapping) and peers == mapping,
              f"unexpected ledger admission/release evidence: {name}")
    owners = [
        ("FirstSeatOwner", "initial_authority_seats", "first_terminal", 2, {11: 1, 29: 2}),
        ("ReplacementSeatOwner", "replacement_authority_seats", "second_terminal", 4, {11: 1, 43: 2}),
    ]
    check(len(trace["allocations"]) == len(trace["releases"]) == 4, "ghost, duplicate or missing actor event")
    for owner, active_key, end_key, revision, expected in owners:
        alloc = [row for row in trace["allocations"] if row["owner"] == owner]
        rel = [row for row in trace["releases"] if row["owner"] == owner]
        stage = trace[active_key]
        allowed = list(sorted(expected))
        check([row["peer_id"] for row in alloc] == [row["peer_id"] for row in rel] == allowed,
              "unaccepted or former peer allocated or released")
        check(stage["phase"] == "ACTIVE" and stage["lobby_revision"] == revision and stage["actor_count"] == 2,
              "wrong frozen ready generation")
        check([row["peer_id"] for row in stage["participants"]] == allowed, "invalid authority roster")
        for rank, (a, departure, state_row) in enumerate(zip(alloc, rel, stage["participants"], strict=True)):
            team = expected[a["peer_id"]]
            check(a["slot"] == state_row["slot"] == departure["slot"] == rank and a["team"] == state_row["team"] == departure["team"] == team,
                  "lobby assignment lost through actor lifecycle")
            check(a["body_class"] == "CharacterBody3D", "allocation was not an actual Godot body")
            check(side_ok(a["position"], team) and side_ok(state_row["spawn"], team), "lobby team allocated wrong authored side")
        final = trace[end_key]
        check(final["phase"] == "ENDED" and final["terminal_reason"] == "participant left" and
              final["actor_count"] == 0 and not final["participants"], "G08 authority teardown left actors")


def capture(godot, project):
    files = [project / row[0] for row in INPUTS.values()]
    check([digest(p) for p in files] == [row[1] for row in INPUTS.values()], "upstream input drift")
    with tempfile.TemporaryDirectory(prefix="relay-g41-") as temp:
        env = dict(os.environ)
        for var, name in (
            ("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
            ("XDG_CACHE_HOME", "cache"), ("XDG_RUNTIME_DIR", "runtime"),
        ):
            folder = Path(temp) / name
            folder.mkdir(mode=0o700)
            env[var] = str(folder)
        run = subprocess.run(
            [godot, "--headless", "--path", str(project), "--fixed-fps", "60", SCENE],
            text=True, capture_output=True, env=env, timeout=20,
        )
    lines = (run.stdout + "\n" + run.stderr).splitlines()
    check(run.returncode == 0 and not any(i.startswith(("ERROR:", "SCRIPT ERROR:", "WARNING:")) for i in lines), str(lines))
    rows = [json.loads(i[len(PREFIX):]) for i in lines if i.startswith(PREFIX)]
    check(len(rows) == 1, "exactly one G41 Godot result expected")
    report = rows[0]
    check(report["status"] == "PASS" and len(report["checks"]) == 33 and all(report["checks"].values()), "native Godot authority checks did not all pass")
    check(report["inputs"] == {key: row[1] for key, row in INPUTS.items()}, "different source appeared in engine")
    trace_contract(report)
    check([digest(p) for p in files] == [row[1] for row in INPUTS.values()], "upstream input changed during the test")
    return report


def planted_failure(data, change, expected):
    mutant = copy.deepcopy(data)
    change(mutant["trace"])
    try:
        trace_contract(mutant)
    except ValueError as err:
        check(str(err) == expected, f"wrong reason for detector control: {err}")
        return str(err)
    raise ValueError("trace oracle accepted a planted assignment/lifecycle error")


def swap_actual_sides(trace):
    a, b = trace["allocations"][:2]
    a["position"], b["position"] = b["position"], a["position"]


def reuse_departed_id(trace):
    trace["allocations"][3]["peer_id"] = 29


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--godot", default="godot")
    args.add_argument("--project", type=Path, default=Path(__file__).resolve().parent.parent / "game")
    args.add_argument("--report", type=Path, required=True)
    ns = args.parse_args()
    if ns.report.exists():
        args.error("choose a new report path")
    report = capture(ns.godot, ns.project)
    report["task"] = "G41"
    report["scope"] = "headless local authority with OfflineMultiplayerPeer, prospective handoff only; no network, default receiver, package or 20-player gameplay change"
    report["source_sha256"] = digest(ns.project / "authority_prep/relay_seat_handoff.gd")
    report["native_fixture_sha256"] = digest(ns.project / "tests/g41_handoff_smoke.gd")
    report["offline_detector_controls"] = {
        "swap_team_markers_by_numeric_slot": planted_failure(report, swap_actual_sides, "lobby team allocated wrong authored side"),
        "substitute_departed_peer_for_replacement": planted_failure(report, reuse_departed_id, "unaccepted or former peer allocated or released"),
    }
    ns.report.parent.mkdir(parents=True, exist_ok=True)
    with ns.report.open("x", encoding="utf-8") as result:
        result.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("G41 PASS: 33 native checks, 2 offline detector controls")


if __name__ == "__main__":
    main()
