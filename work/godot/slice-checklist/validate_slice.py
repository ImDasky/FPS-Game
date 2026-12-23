#!/usr/bin/env python3
"""G47: evidence-scoped checklist for exactly one Relay/G44 source candidate."""
from __future__ import annotations
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import sys

REVISION = "d5328dd44891cd542bb5f4b8fc8dabb9635ff074"
BASE = "f26b6b9681a9996dcc53e6bdb320de08df7e03d5"
ROOT = "evidence/root-g44-receiver.json"
PRODUCER = "evidence/G44-compact.json"
REVIEW = "evidence/g45-live-orders-audit.json"
CONTROL = "evidence/g45-controls-audit.json"
MANIFEST = "launcher/source_manifest.json"
PROJECT = "game/project.godot"
SCENE = "game/receiving/relay_game.tscn"
MAP = "game/scenes/relay_slice.tscn"
PINNED = {
    ROOT: "4e7a1b9460926f97f293b6eb7b05fbc354dcff11bd3ba0091177c9db50dacdb7",
    PRODUCER: "f236413ad017cb671ddaa82b890b4e35d5b3fccc1149b27f15c302cfcba9a5bf",
    REVIEW: "1f5ade01b2ca5dbffd2a14fc5f721ec661cd02739c209f67801e6073da10c8ab",
    CONTROL: "60243242b691282f22e995b2c8c4aca8c70371127558b097f7958d095802b4ab",
    MANIFEST: "4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0",
    PROJECT: "8069e6938be52056f49cccf5b2231a54a6840b8a76a169bb62da166dfd219a91",
    SCENE: "371c50665be1a3fde47e7e18c5b9f1b6a355c9271192780eaf06135771bc084f",
    MAP: "5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27",
}
MAIN = "res://receiving/relay_game.tscn"
SOURCE_MAP = "scenes/relay_slice.tscn"

class Rejected(ValueError):
    pass

def require(ok, why):
    if not ok:
        raise Rejected(why)

def canonical(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False)

def no_duplicate_keys(pairs):
    out = {}
    for key, item in pairs:
        require(key not in out, f"duplicate JSON key: {key}")
        out[key] = item
    return out

def parse(text):
    return json.loads(text, object_pairs_hook=no_duplicate_keys)

def sha(data):
    return hashlib.sha256(data.encode("utf-8")).hexdigest()

def lock(bundle):
    require(isinstance(bundle, dict) and set(bundle) == set(PINNED), "exact single-candidate evidence set required")
    for path, expected in PINNED.items():
        require(isinstance(bundle[path], str) and sha(bundle[path]) == expected, f"unreviewed or changed input: {path}")
    return {p: parse(bundle[p]) for p in (ROOT, PRODUCER, REVIEW, CONTROL, MANIFEST)}

def directory(root):
    root = root.resolve()
    data = {}
    for rel in PINNED:
        path = (root / rel).resolve()
        require(path.is_relative_to(root), f"evidence path escapes receiver: {rel}")
        data[rel] = path.read_bytes().decode("utf-8")
    return data

def two_ids(ids):
    return isinstance(ids, list) and len(ids) == 2 and all(type(i) is int and i > 1 for i in ids) and len(set(ids)) == 2

def rounds(rows, assignments, reviewer):
    require(len(rows) == 2 and [r["round_id"] for r in rows] == [1, 2], "exactly two ordered rounds required")
    for i, row in enumerate(rows):
        team = row["physical_owner_team"] if reviewer else row["winning_team"]
        peer = row["peer_id"] if reviewer else row["scoring_peer"]
        score = row["accepted_score_receipts"] if reviewer else row["score_receipts"]
        reset = row["accepted_checkpoint_receipts"] if reviewer else row["reset_receipts"]
        require(team == (2, 1)[i] and assignments.get(peer) == team, "round result disagrees with admitted team")
        require(score == reset == 2, "missing same-round peer score or reset receipt")
        if reviewer:
            require(row["native_hud_owner_matches"] == 2, "native HUD owner did not agree")
        else:
            require(row["reset_id"] == row["round_id"], "checkpoint did not advance with round")
    tick = "round_end_restore_frame" if reviewer else "pose_frame"
    require(0 < rows[0][tick] < rows[1][tick] and 0 < rows[0]["capture_tick"] < rows[1]["capture_tick"],
            "result or checkpoint records were replayed, unordered or absent")

def predicate_manifest(bundle, record):
    m = record[MANIFEST]
    files = {r["path"]: r["sha256"] for r in m["files"]}
    require(len(m["files"]) == len(files) == 18 and m["task"] == "G44" and m["default_scene"] == MAIN,
            "not the one reviewed G44 receiving manifest")
    require([p for p in files if p.startswith("scenes/") and p.endswith(".tscn")] == [SOURCE_MAP],
            "more than the single reviewed playable map")
    map_refs = re.findall(r'path="res://(scenes/[^"]+[.]tscn)"', bundle[SCENE])
    require(map_refs == [SOURCE_MAP] and f'run/main_scene="{MAIN}"' in bundle[PROJECT], "wrong default map receiver")
    for file in (PROJECT, SCENE, MAP):
        require(files[file.removeprefix("game/")] == PINNED[file], f"receiver manifest does not agree on {file}")

def predicate_root(record):
    r = record[ROOT]
    s = r["summary"]
    require(r["manifest_sha256"] == PINNED[MANIFEST] and r["exit_codes"] == [0, 0, 0] and s["main"] == MAIN,
            "root did not receive the pinned normal source run")
    binds = r["actual_binds"]
    require(len(binds) == 3 and [b["role"] for b in binds] == ["authority", "client", "client"]
            and len({b["pid"] for b in binds}) == len({b["bindings"][0][1] for b in binds}) == 3
            and all(len(b["bindings"]) == 1 and b["bindings"][0][0] == "127.0.0.1" for b in binds),
            "scope is exactly three separate IPv4-loopback processes")
    ids = s["observed_ids"]
    require(two_ids(ids) and s["same_enet_session"] is True and s["same_client_rosters_and_team_hud"] is True,
            "live two-client roster/HUD not verified")
    require(s["accepted_ready_order"] == sorted(ids) and s["teams_by_sorted_slot"] == [1, 2]
            and s["accepted_teams"] == {str(i): t for i, t in zip(sorted(ids), (1, 2))},
            "root's accepted seats do not match its ready order")
    require(s["lobby_revisions"] == [1, 2, 3, 4] and s["final_lobby_empty"] is True and s["third_round_started"] is False,
            "unexpected lobby/round teardown state")
    require(s["old_round_intents_discarded"] == s["old_round_results_ignored"] == 1 and s["within_round_old_intents_discarded"] == 2,
            "stale round/checkpoint records not observed")
    rounds(s["rounds"], {int(k): v for k, v in s["accepted_teams"].items()}, False)

def predicate_review(record):
    g44, g45, negative = record[PRODUCER], record[REVIEW], record[CONTROL]
    require(g44["candidate_manifest"] == g45["manifest"] == PINNED[MANIFEST] and g45["base_branch_revision"] == BASE,
            "producer and independent reviewer are not on one pinned candidate")
    for name, order, team_order in (("lower_ready", "lower-first", [1, 2]), ("higher_ready", "higher-first", [2, 1])):
        proof = g45[name]
        ids = proof["original_ready_ids"]
        require(two_ids(ids) and ids == sorted(ids, reverse=order == "higher-first"), "opposite ready order not actually exercised")
        require(proof["actual_ready_guard_both_rounds"] is True and proof["forced_native_ready_order"] == order
                and proof["teams_by_sorted_identity"] == team_order and proof["lobby_teardown"] is True
                and proof["lobby_revisions"] == [1, 2, 3, 4], "independent roster mapping disagrees")
        rounds(proof["full_rounds"], dict(zip(sorted(ids), team_order, strict=True)), True)
    original = g44["runs"]["G44-blocked-route.json"]
    plant = negative["collision_control"]
    require(original["facts"]["scoring_notifications"] == 0 and original["loopback_only"] is True
            and original["exit_codes"] == [0, 0, 0]
            and plant["both_clients_zero_score_and_no_reset"] is True
            and plant["left_encounter_grounded_contact_ticks_at_least"] >= 151
            and abs(plant["last_contact_z_m"] - original["facts"]["authority_stopped_z_m"]) <= .002
            and plant["only_remaining_client_received_normal_terminal_after_peer_left"] is True,
            "same-candidate collision negative scored, reset, or lost proper teardown")
    leave = negative["intermission"]
    require(leave["no_round_two_after_ordinary_leave"] is True and leave["real_hold_observed_seconds"] >= 3.0
            and "Score 0 : 1" in leave["same_HUD_history"] and "Next round canceled" in leave["same_HUD_history"],
            "ordinary departure did not retain the truthful result")

def checks(bundle, records):
    predicate_manifest(bundle, records)
    predicate_root(records)
    predicate_review(records)
    return {
        "schema": "g47.vertical-slice-checklist.v1",
        "review_revision": REVISION,
        "candidate_count": 1,
        "candidate": {"map": "Relay", "map_count": 1, "manifest_sha256": PINNED[MANIFEST],
                      "default_scene": MAIN, "candidate_scope": "Godot source, scripted native input, private IPv4 loopback, two clients"},
        "scope_verified": True,
        "full_vertical_slice_complete": False,
        "formal_approvals_created": False,
        "v7_gates_accepted_by_this_validator": [],
        "checks": [
            {"id": "default_map_and_source_identity", "status": "verified_support", "v7": ["F02", "N01", "M02"],
             "observed": "One immutable G44 manifest and one authored Relay receiver; host starts configured default."},
            {"id": "two_clients_and_team_lobby", "status": "verified_support", "v7": ["N02", "N05", "M12"],
             "observed": "Three actual loopback processes; both Ready orders agreed on accepted team, authored side and HUD owner."},
            {"id": "two_scored_rounds_and_checkpoint", "status": "verified_support", "v7": ["M04", "M06", "M07", "M12"],
             "observed": "Team 2 then Team 1, two peer score/reset receipts each, fresh round IDs and stale inputs/results ignored."},
            {"id": "blocked_route_and_ordinary_leave", "status": "verified_support", "v7": ["M03", "M04", "M06", "N04"],
             "observed": "Physical obstruction produced zero score and zero reset, normal terminal. Intermission departure preserved 0:1 and canceled round two."},
            {"id": "human_review", "status": "not_verified", "v7": ["F01", "M01", "M09", "M10", "S03"],
             "missing": "Human unaided route/cue and gameplay decisions; automated source evidence is not a signed receipt."},
            {"id": "graphical_review", "status": "not_verified", "v7": ["F06", "F08", "S01", "S03"],
             "missing": "Reviewed native graphical player-eye source for this pin; headless node/HUD observations are not pixels."},
            {"id": "shipping_match_win_rules", "status": "not_verified", "v7": ["F01", "M04", "M06", "M12"],
             "missing": "Per-round capture is proven; complete match result policy (timer, multi-round win/tie/end rules) not proven."},
            {"id": "capacity_and_performance", "status": "not_verified", "v7": ["F04", "N03", "N06", "N07", "M08", "M10", "S02"],
             "missing": "No 20-player Relay run or approved hardware/network/tick budgets; detached 20-seat lobby does not count."},
            {"id": "combat_and_respawn", "status": "not_verified", "v7": ["C01", "C06", "C10", "M05", "M06"],
             "missing": "No verified weapon, damage/death or safe respawn. Post-capture checkpoint is not a death respawn."},
            {"id": "exact_candidate_package", "status": "not_verified_by_these_receipts", "v7": ["F03", "S04"],
             "missing": "G44/G45 receipts are source only; older package or any future G46 release requires separate exact-pin evidence."},
        ],
        "input_sha256": PINNED.copy(),
    }

def approve_none(report, claimed):
    require(canonical(claimed) == canonical(report), "reported completion differs from evidence-derived checklist")

def verify(bundle):
    return checks(bundle, lock(bundle))

def self_test(bundle, report):
    passed = []
    def rejects(label, action):
        try:
            action()
        except Rejected:
            passed.append(label)
        else:
            raise Rejected(f"negative was not rejected: {label}")
    missing = bundle.copy()
    del missing[CONTROL]
    rejects("missing_independent_negative", lambda: verify(missing))
    drift = bundle.copy()
    drift[ROOT] = drift[ROOT].replace('"third_round_started": false', '"third_round_started": true')
    require(drift[ROOT] != bundle[ROOT], "optimistic-payload mutation ineffective")
    rejects("forged_root_receipt_byte", lambda: verify(drift))
    two = bundle.copy()
    two["evidence/other-map.json"] = "{}"
    rejects("second_unreviewed_candidate", lambda: verify(two))
    for label, mutate in [
        ("invented_human_approval", lambda c: c["checks"][4].update(status="verified_support")),
        ("invented_pixels", lambda c: c["checks"][5].update(status="verified_support")),
        ("invented_match_win_rules", lambda c: c["checks"][6].update(status="verified_support")),
        ("invented_20_player_capacity", lambda c: c["checks"][7].update(status="verified_support")),
        ("checkpoint_relabeled_as_death_respawn", lambda c: c["checks"][8].update(status="verified_support")),
        ("release_from_older_package", lambda c: c["checks"][9].update(status="verified_support")),
        ("false_full_slice_completion", lambda c: c.update(full_vertical_slice_complete=True)),
        ("minted_v7_approval", lambda c: c.update(v7_gates_accepted_by_this_validator=["F01", "M06"])),
    ]:
        changed = deepcopy(report)
        mutate(changed)
        rejects(label, lambda: approve_none(report, changed))
    # Exercise predicates behind the digest wall as well; not accepted inputs.
    for label, mutate in [
        ("same_team_labels_wrong_ready_order", lambda c: c[REVIEW]["higher_ready"].update(teams_by_sorted_identity=[1, 2])),
        ("missing_second_reset_receipt", lambda c: c[ROOT]["summary"]["rounds"][1].update(reset_receipts=1)),
        ("collision_negative_invents_reset", lambda c: c[CONTROL]["collision_control"].update(both_clients_zero_score_and_no_reset=False)),
    ]:
        records = lock(bundle)
        mutate(records)
        rejects(label, lambda: checks(bundle, records))
    approve_none(report, deepcopy(report))
    return passed

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--receiver", type=Path, help="read-only work/godot/relay-receiver at exact revision")
    group.add_argument("--bundle-stdin", action="store_true", help="stdin object of pinned relative path -> exact UTF-8 text")
    parser.add_argument("--check-report", type=Path, help="assert a saved claim exactly matches the derived report")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    try:
        data = parse(sys.stdin.read()) if args.bundle_stdin else directory(args.receiver)
        report = verify(data)
        if args.check_report:
            approve_none(report, parse(args.check_report.read_text(encoding="utf-8")))
        output = {"report": report, "negative_controls_rejected": self_test(data, report)} if args.self_test else report
        print(json.dumps(output, indent=2, allow_nan=False))
    except (Rejected, OSError, KeyError, IndexError, TypeError, ValueError) as err:
        print(json.dumps({"rejected": True, "reason": str(err), "formal_approvals_created": False}), file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
