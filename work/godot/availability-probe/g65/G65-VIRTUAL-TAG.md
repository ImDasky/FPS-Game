# G65: symbolic authority tag -> temporary availability -> return

A detached Godot native test of the first symbolic game event path. It
uses the exact 18 G44 runtime files, copied unchanged, plus the exact
G50/G58/G64 authority/view/loopback test baseline. The configured default
and package are not changed. No weapons, ballistics, projectiles, aiming,
hit logic, damage, new map, player count, public network or human play
is supplied or implied.

The fixture's private authority clock selects one accepted Team 2 actor
and one accepted Team 1 actor in the same round. An abstract virtual
event with round ID, serial and the two actual actor epochs is committed
only on the authority physics tick. Clients cannot issue it. The event
marks only the Team 1 actor temporarily unavailable by calling the
existing G64 pause path, then increments a distinct virtual tag tally.
It does not alter G19's real objective scoring, spawn policy or teams.

- The legitimate event commits once at logical tick 30. The same event
  immediately repeated is ignored by serial. The old-round attempt is
  ignored before the valid event. A second serial that retains the
  old Team 1 actor epoch is also rejected **after** the valid authored
  respawn; the new actor remains available and the tag tally stays 0:1.
- The actual two real Godot localhost clients read their G58 actor state
  and their detached native tag Label together. Both saw Tags 0:1 while
  the target had no pose, and both observed the same original right
  marker (+0.6, 0, 9) and newer epoch 3 at return tick 101. The other
  actor's visibility, epoch and movement remained intact. Objective score
  remained 0:0.
- 71 unavailable ticks; 14 matching native availability receipts and
  12 matching client tag-label/score receipts across the tested fences.
  Actual old G24 movement from epoch 1 was discarded over normal localhost
  ENet; fresh input resumed movement after return. Both G08 actors were
  retired and all three programs exited 0.

Replay with native Godot 4.8 and Python 3 on Linux:

    python3 run_g65.py --report evidence/new-tag-proof.json

The exact pinned G64 launcher still independently checks both cameras,
seat membership, score routing, pose/epochs, 116 current state ticks and
socket binds before the new tag checks are evaluated. This is a bounded
logical-tick and receipt proof on one deterministic game-only sequence.
It does not validate a production input or hit path, reset/rejoin policy,
spectator experience, packaged behavior, frame timing, or network scale.
See evidence/G65-native-virtual-tag.json for the full native trace and
evidence/G65-compact.json for the compact readout.
