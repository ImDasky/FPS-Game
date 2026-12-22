# G45 · Independent live G44 accepted-seat review

The actual review branch at `f26b6b9681a9996dcc53e6bdb320de08df7e03d5` contained the isolated previous 16-file default receiver and G38/G41 source proofs. All 16 pinned G35 baseline file contents matched that Git tree. Candidate `4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0` changes only the receiving script and the lobby ready/state wire, adds the byte-identical G38 ledger and the G41 handoff plus two authority-only accessors. Native scene, markers, player, score, checkpoint, original geometry and render assets did not change.

Replay the two normal arms sequentially from a fresh exact G44 source/launcher copy, followed by departure and collision controls in disposable worlds.

```sh
python3 -B LAUNCHER/launch_relay.py --project GAME --mode verify --ready-order lower-first --report /tmp/g45-lower.json
python3 -B LAUNCHER/launch_relay.py --project GAME --mode verify --ready-order higher-first --report /tmp/g45-higher.json
python3 -B review_live_seats.py --lower /tmp/g45-lower.json --higher /tmp/g45-higher.json --project GAME --manifest LAUNCHER/source_manifest.json --baseline BASELINE_GAME
python3 -B intermission_departure.py --project GAME --launcher LAUNCHER --report /tmp/g45-departure.json
python3 -B BLOCKED_QA/run_blocked.py --project GAME --launcher LAUNCHER --report /tmp/g45-blocked.json
python3 -B review_negative_arms.py --leave /tmp/g45-departure.json --blocked /tmp/g45-blocked.json
```

One private Godot authority and two ordinary ENet clients per arm, all loopback, no explicit alternate main scene. Exact Ready order flips sorted slot teams between [1,2] and [2,1]; both preserve Team 1/right and Team 2/left. Both real source sessions score through actual route movement in both rounds and reset/teardown properly. Staged diagnostics drive native input; receiving roster, actual camera and HUD are readbacks, not pixel or human evidence. Lower-first departure verifies the true survivor's team and corrected historical-score/cancellation text, with no second match opened. The separate collision-only control leaves normal played rosters in place but blocks scoring; it is not added to the game. An offline corrupted remote-team receipt fails independent verification.

The compact `g45-live-orders-audit.json` and `g45-controls-audit.json` pin the raw joined/leave/blocked reports. This candidate is source-only. Previous packaged evidence applies only to its previous source pin and is not carried forward. This does not prove a third round, 20-player play, a LAN/WAN release, physical keyboard/graphics, or v7 acceptance.
