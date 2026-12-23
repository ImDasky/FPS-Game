# G29 candidate: two rounds under one Godot pilot session

This candidate extends the one default-entry source receiver at `97372bca362328a010de239895db37ef713ea768`. That baseline and its separate blocked-route result are unchanged. Do not stage a second map or parallel demo. This project keeps the same graybox/authoritative collisions, G04 body, G21 view and opponent mesh, G12/G19 scorer, G23 result format, and **exact G24** movement/checkpoint adapter. No public host option.

## Reproduce

Linux; Python 3.10+ and official Godot 4.8:

```sh
# Candidate runtime staged from the 18 hash-locked inputs:
python3 launcher/launch_relay.py --project game --stage /tmp/relay-g29-stage
# Three real Godot processes, configured default res://receiving/relay_game.tscn
python3 launcher/launch_relay.py --project /tmp/relay-g29-stage --mode verify --report /tmp/relay-g29.json
# On a graphical Linux host, the same runtime without the optional scripted driver
python3 launcher/launch_relay.py --project /tmp/relay-g29-stage --mode play
```

The new scope is one additional round (two in total); **no arbitrary rematches**, additional mode, progression, map, character asset, weapon or connectivity feature. Play one normal local interaction, see the terminal score and checkpoint, then after a brief 1.8 s intermission the same participant pair receives a new round. Round scores reset; prior score isn't cumulative. The second terminal closes play until the windows close. A departure prevents re-opening that round automatically. Game-only file scope is in `launcher/source_manifest.json`. The launcher stages no test driver, private override or cache into a normal game.

## What is new

- Fresh per-round G08 session and G12/G19 scorer nodes. The shared round link scopes ready/session messages to its current monotonically increasing round; it replaces the unscoped one-round link in this candidate only.
- The objective wire retains the prior terminal frame and permits only authority to detach the ended scorer; the unchanged G23 receiver rules reject older frames. Capture ACK requires both the normal current round and exact current authority result. No client sends gameplay scores, bodies or positions.
- The same G24 movement adapter stays alive, retaining pose frames and input epochs across the teardown. Both old bodies and client views are removed. A new epoch is granted to each peer only as its fresh body registers. Normal input in the new round is not an old held sample.

## Actual source evidence

`evidence/root-rematch.json` records both real captures, positional trajectories, same three Linux loopback-only process bindings, client views, and cleanup. Initial passed run captured Team 2 with the left player's real route at tick 280, then Team 1 with the right player moving left around the stock screen and physically walking into the same authored EndCenter at tick 568. Both clients saw identical per-round neutral, holding, captured, and ended records. Each result has both exact score and checkpoint acknowledgments; poses return to the same two original feet transforms and velocity is zero. A normal old round-1 input consciously delayed by the optional autoload was ignored with both new bodies still neutral; the round-1 result was rejected before the same peer's legitimate round-2 receipt. No visual preview, human feel, packaged export, WAN, fairness, or 20-seat result follows from these two source-run rounds.

Baseline one-round source/project remains unedited. Independently review the staged candidate, and integrate only the authorised review branch.

The earlier single-round runtime and the exact composed no-score control belong to Git revision 97372bca. Use a clean checkout at that revision for replaying those older pinned receipts, not the new new receiver. The G29 native replay does not upgrade formal v7 approvals.

**Current source pin:** the independently tested G35 intermission correction preserves the first-round score and tells the remaining player that the next round was canceled. The manifest now selects that correction. The [Linux export tooling](../linux-export/README.md) distinguishes a normal release boot from the scripted release test; it contains separate evidence for both the pre-fix and exact current G35 source pin. Packaged graphical play and the packaged departure path remain unverified.

**Latest source (G44/G45, 18 files):** live accepted lobby team now owns Relay’s actual spawn marker, scoreboard and presentation, never numeric network slot. Both normal ready arrival orders, rematch, source intermission and collision-only no-score passed independently. This revision's Linux package must be separately retested. See [integration scope](G44-LIVE-SEATS.md) and [independent replays](g45/README.md). Use a worktree at f26b6b9 for exact older G35/Linux receipts, and 97372bca for original G25 controls. The current runtime is still the two-player objective pilot.

**Current source (G63, 19 files):** the real local Godot host now checks declared build and the loaded map before Ready. Stale build and wrong map each show a helpful native status and never create a seat/body; existing accepted seat and both normal two-round paths survived. Dot independently replayed exact source; see [G63 scope](g63/README.md). This is application-level compatibility, not security/authentication or a public endpoint. Previous G46 packages remain valid only for their old source pin while precise G68 verification runs.

G68 separately verified exact G63 Linux export: driver-free normal package starts real authority and two clients through ordinary compatibility, and a non-production diagnostic build completes both Ready orders and two rounds. Source mismatch controls, native headless package proof, and graphical/human evidence remain distinct. Availability/HUD prototypes under availability-probe do not change this receiver.
