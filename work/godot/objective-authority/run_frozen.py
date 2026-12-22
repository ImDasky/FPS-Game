#!/usr/bin/env python3
"""Native no-network Objective Authority composition with immutable source inputs."""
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
PREFIX = "G19_FROZEN "
CONTROL_FAILURE = "same_authority_tick_contested_instead_of_award"


def execute(root: Path, godot: str, env: dict, variant: str, output: Path, plant: bool) -> dict:
    cmd = [godot, "--headless", "--path", str(root),
           "res://tests/relay_objective_authority_smoke.tscn", "--"]
    if plant:
        cmd.append("--plant-outside-both")
    proc = subprocess.run(cmd, env=env, cwd=root, check=False, text=True, encoding="utf-8",
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20)
    (output / f"{variant}.log").write_text(proc.stdout, encoding="utf-8")
    hits = [line.removeprefix(PREFIX) for line in proc.stdout.splitlines() if line.startswith(PREFIX)]
    if len(hits) != 1 or "ERROR:" in proc.stdout or proc.returncode != int(plant):
        raise RuntimeError(f"Missing result or unexpected Godot exit in {variant}; see {variant}.log")
    result = json.loads(hits[0])
    fail = {key for key, value in result["checks"].items() if not value}
    if result["pass"] is plant or fail != ({CONTROL_FAILURE} if plant else set()):
        raise RuntimeError(f"Unexpected {variant} checks: {fail}")
    observed = result["measured"]["authority_timeline"]
    rows = [frame for frame in observed if frame["server_tick"] == 103]
    if len(rows) != 1 or rows[0]["objective_phase"] != ("neutral" if plant else "contested"):
        raise RuntimeError("Negative control did not selectively remove the contest")
    return {"exit": proc.returncode, "result": result}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot4")
    parser.add_argument("--pilot", type=Path, required=True, help="exact G07 source root with scenes/ and player/")
    parser.add_argument("--session", type=Path, required=True, help="exact G08 relay_session.gd")
    parser.add_argument("--objective", type=Path, required=True, help="exact G12 relay_objective.gd")
    parser.add_argument("--output", type=Path, required=True, help="new output directory")
    args = parser.parse_args()
    args.output.mkdir(parents=True)
    files = {"project.godot": ROOT / "tests/fixture_project.godot",
             "authority_prep/relay_session.gd": args.session,
             "objective/relay_objective.gd": args.objective,
             "authority/relay_objective_authority.gd": ROOT / "authority/relay_objective_authority.gd",
             "tests/relay_objective_authority_smoke.gd": ROOT / "tests/relay_objective_authority_smoke.gd",
             "tests/relay_objective_authority_smoke.tscn": ROOT / "tests/relay_objective_authority_smoke.tscn"}
    for source in ("scenes/relay_slice.tscn", "player/relay_player.tscn", "player/relay_player.gd"):
        files[source] = args.pilot / source
    with TemporaryDirectory(prefix="relay-g19-frozen-") as scratch:
        tmp = Path(scratch)
        project = tmp / "project"
        env = os.environ.copy()
        for name in ("HOME", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME"):
            directory = tmp / name
            directory.mkdir()
            env[name] = str(directory)
        hashes = {}
        for relative, source in files.items():
            dest = project / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
            hashes[relative] = hashlib.sha256(dest.read_bytes()).hexdigest()
        runs = {variant: execute(project, args.godot, env, variant, args.output, plant)
                for variant, plant in (("candidate", False), ("repeat", False), ("planted", True))}
        if runs["candidate"] != runs["repeat"]:
            raise RuntimeError("Independent frozen states are not byte-stable")
        evidence = {"task": "G19-frozen", "inputs": hashes, "runs": runs,
                    "candidate_replay_matches": True, "scope": "native Godot no-socket frozen authority, not a live match"}
        (args.output / "result.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
        result = runs["candidate"]["result"]
        print(json.dumps({"passed": len(result["checks"]), "positive_repeat_equal": True,
                          "negative_exit": runs["planted"]["exit"],
                          "recorded_award": result["measured"]["awards"][0], "output": str(args.output)}))


if __name__ == "__main__":
    main()
