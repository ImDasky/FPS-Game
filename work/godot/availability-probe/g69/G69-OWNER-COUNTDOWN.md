# G69: owner-only native availability countdown

Detached Godot source fixture. Starts two real G44 ENet localhost clients
and one actual authority under the separate G69 test scene. All 18 G44
runtime files and configured default scene remain byte-identical.
Unchanged G64/G65 fixtures exercise one abstract virtual tag. This is
native headless Label readback, not a screenshot, real input/playtest,
real weapon, public access, package, or integrated game result.

## Contract

The availability view already knows the immutable accepted team/seat and
the authority's logical return tick. The authority sends a small matching
60 Hz clock header. It follows the corresponding availability and separate
virtual-tag score on the same tested reliable transport. The widget consumes
only an already-approved projection at the matching tick of the current
round. It knows only its owner. While that owner's actor is unavailable:

    ticks_remaining = authoritative_return_tick - authoritative_tick
    display_seconds = ceil(ticks_remaining / authority_tick_hz)

The overlay appears only for positive validated remaining ticks. While
active/returned the same label is hidden and its text cleared. Neither
other players' clocks nor local wall time can resurrect the timer. Team,
camera, normal objective label and virtual-tag label stay in their
existing owners. This test does not define delayed-link recovery or
prediction; if a publication is stale or has a gap, the projection is
rejected rather than inventing a carry-forward respawn.

## Actual native readback

| Authority tick | Team 1 (unavailable owner) | Team 2 (other owner) |
| --- | --- | --- |
| 1, 29 | Countdown hidden; own camera current | Normal labels and own camera |
| 30, 40 | Team 1 · Respawn in 2s | No countdown, camera remains current |
| 41, 100 | Team 1 · Respawn in 1s | No countdown, camera remains current |
| 101, 102, 116 | Countdown hidden and text blank; original camera current | No countdown, same own camera |

Only Team 1 saw the timer (71 ticks), never as 0 s, across 116 accepted
logical ticks per client. Both cameras stay on the owned player when active,
and both normal HUD Label instance IDs remain unchanged. The two clients
retain separate objective Score 0 : 0 and virtual Tags 0 : 1 after the
single symbolic tag. Authority matched 18 independent HUD receipts in
addition to inherited availability/tag receipts. All processes exited 0.

Five local negative controls assert actual native label state remains
unchanged: an older clock, a past return time (which would be negative
without the guard), an incorrect team, an old pre-return snapshot replayed
after activation, and an old expiry relabeled as a current tick after
activation. These are deterministic view-model controls, not attempted
intrusions or unrelated real network traffic.

    python3 run_g69.py --report evidence/new-hud-proof.json

Native proof: evidence/G69-native-hud.json; compact readout:
evidence/G69-compact.json. A production UI and real packet-loss/stall
policy would be a separate design/review and packaged run. No default or
release files were modified.
