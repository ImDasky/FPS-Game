# G58: versioned native view state for a temporary absence

Detached prototype over the unchanged G50 local authority fixture and all
18 exact G44 runtime source files. No default scene, package, map, game mode,
real weapon, user-facing UI, remote branch or network implementation changed.
The two test SceneTree viewports use native Godot projection nodes; they are
not two connected clients or a graphical capture.

## The v1 contract

- Freeze one authoritative round and admitted lobby revision. Retain both
  peer IDs, teams and authored spawn markers for that round. A packet has
  schema=1, round_id, roster_revision, tick, seats and score. Both seats
  must be present at every expected logical tick even if their actors are not.
- Each seat row carries peer_id, team, actor epoch, kind, pose and return_tick.
  For present and returned, pose is a finite world position and return_tick
  is zero. For unavailable the pose is null, the last actor epoch is retained
  and return_tick is a fixed future logical tick. A missing roster row is
  not a means of withholding a pose.
- An unavailable actor cannot become present by sending a previous or even a
  higher-epoch ordinary pose. It must return explicitly at the agreed tick
  with a strictly newer epoch and the unchanged team's authored world feet
  marker (2 mm inclusive); regular same-epoch pose slices follow. All obsolete,
  malformed, sparse or future-gap packets fail without partial view/score
  update. There is no synthetic catch-up or passive actor visibility fallback.
- Score is a separate authority sample from G19 in the same envelope. Its
  round/tick and immutable seat teams must match the accepted projection.
  Outdated scores, score states claiming ineligible occupants, and phase/
  occupancy inconsistencies are rejected before any mutation. The client
  does not determine a winner. Its current score is still routed while its
  own actor/camera is unavailable.
- A persistent roster anchor is distinct from its actor presentation.
  The detached view hides the absent representation and clears only its own
  current camera. It exposes no actor pose for that seat, doesn't remove its
  roster entry or change team, and does not pause the other view. On a valid
  return it reuses the anchor, shows the actor at the authentic marker, and
  restores that seat's owned camera.

## Native observations

Godot 4.8 ran the original G50 authority and two independent SceneTree
projections using Godot Variant round-trip serialization (no sockets).
All 23 G58 checks and 23 unchanged G50 checks passed. The two views
each routed 116 matching current authority scores. Logical tick 29 showed
the real score-hold state; 30 through 100 retained two seats while the
unavailable Team 1 actor supplied no pose or score occupancy/hold.
At 101 epoch 1 gives way to epoch 3 at Team 1's authored StartRight
([0.60000002, 0, 9]); Team 2 keeps its original team, motion and presentation.
Both views independently rejected the same 16 invalid local copies
atomically, including higher-epoch ordinary pose, early/wrong-marker
return, stale/lost-frame versions, absent-body pose, and stale or logically
invalid score presented with a current tick.

    python3 run_g58.py --report evidence/new-replay.json

Compact proof: evidence/G58-native-availability.json. The runner verifies
the exact G44 runtime and G50 authority bytes both before and after the test.

## Before any runtime promotion

G44's existing pose stream still expects exactly two positional Vector3
entries. This detached explicit-row protocol does not replace that stream or
claim interoperability with it. A production proposal must define an
authoritative lifecycle wire and when logical ticks advance, serialize
absence/return using a matched delivery policy, decide how trustworthy
resynchronization behaves after a missed tick/return (the v1 test fails
closed), and prove scoped old-intent rejection and both clients' receipts
over actual loopback. It must not expose a new public listener, allocate
new map markers, substitute an observer for the user, or reinterpret the
fixture as packaged/human/rendered proof.
