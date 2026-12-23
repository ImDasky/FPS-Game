# G64: two native clients receive and acknowledge temporary availability

Isolated source fixture only. This executes a dedicated Relay test scene,
not the configured receiver, while checking that the 18 G44 runtime files
and its configured default scene stay byte-identical. It mounts the exact
G50 eligibility projection and G58 v1 native view as test-only resources.
Actual G44/G38/G41 readiness, roster and G08 actor lifecycle, G19/G12 scoring,
G13 position reset and G24 command epochs all execute in three real Godot
processes over independently audited, ordinary IPv4 loopback ENet sockets.
No external address, higher player capacity, combat, damage, weapon,
public host, signed acceptance, rendering, package, or reconnect claim.

## Native evidence

- The ordinary lower-ID peer sends Ready first and is accepted Team 1, so
  numerical slot 0 receives Team 1's original right marker. Team 2 remains
  at its original left side. Both inspect the same authority roster and
  hold stable native roster anchors throughout the test.
- A deterministic setup places the target in the actual scoring zone;
  it holds for 12 native ticks before the test authority's only abstract
  unavailable event. Nothing on a client can issue that event. At tick 30
  the authority revokes that actor's G24 movement registration, cached
  motion, collision, presentation and scoring eligibility. At ticks
  30 through 100 the target seat is still present and team unchanged,
  but its actor has no published pose, its camera is off locally, and
  it contributes no occupancy or score. The other seat retains its camera,
  accepted team, epoch and movement.
- At logical tick 101 G13 restores the original marker at (+0.6,0,9)
  with zero velocity/command, and G24 grants that peer epoch 3 instead
  of epoch 1. Both clients read their actual returned view and acknowledge
  matching epoch, team, pose and current score. An ordinary held pre-pause
  epoch-1 sample is sent over that same real connection and rejected by
  the unchanged G24 authority. New current-epoch input moves the right-side
  body to z=8.7733; the other actor continues to z=6.3466 on epoch 2.
- 116 complete native state ticks, of which 71 have no target pose. Each
  client echoes its scene-tree-derived view at ticks 1, 29, 30, 100, 101,
  105 and 116. The actual authority matches both senders on all seven
  fences (14 receipts), no score is awarded, and normal G08 teardown
  yields an empty terminal roster. All three processes cleanly exit 0.

Test receipt fences deliberately hold the logical clock until both expected
echoes arrive, after each protected frame is sent. This proves consistency
and actual private-wire delivery for the controlled run, not an assessment
of runtime latency, jitter, loss recovery or production synchronization.
The ordinary default still uses its prior position stream. A reviewed
production implementation must choose its real scheduling, retry/resync
and timeout/abort policies and be tested there separately.

    python3 run_g64.py --report evidence/new-live-availability.json

Replay on Linux with native Godot 4.8 and Python 3, permissions for three
localhost-only UDP sockets, and original input pins already staged in this
detached folder. The launcher refuses held or non-loopback sockets before
allowing either normal Ready. Native evidence:
evidence/G64-native-availability.json; compact readout:
evidence/G64-compact.json.
