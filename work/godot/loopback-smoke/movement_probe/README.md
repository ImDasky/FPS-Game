# G16: one client controls one authority-owned pilot body

`relay_motion_link.gd` is a small same-host pilot component. Server code registers a **unique** real G04 body per admitted G08 peer ID, drives `step_authority(delta)` once each physics tick, and removes its input cache with `unregister_body`. Clients send only normalized local axes via `send_local_axes(Vector2)`; the server takes the actual Godot sender ID rather than accepting a claimed target or pose. The fixture sends reliable snapshots every third physics tick; each client applies them to passive transform markers. There is no prediction or smoothing.

Linux smoke, from the G05/G08/G16 harness parent:

```sh
python3 run_movement.py --pilot /path/to/G07 --report /tmp/G16.json
```

One real headless authority and two real headless client processes explicitly bind separate loopback ports. The lower peer ID presses forward and releases; the higher peer ID then presses right and releases. Both real source-composed G04 controllers run on the unchanged G03 surface. The oracle compares server input receipts, directional motion and stationary partners across both intervals, IDs, contact, final client view positions, and orderly teardown. An offline test alters only the held participant's recorded position and must fail validation. Exact travel can differ slightly between runs because command receipt is asynchronous; endpoints, direction, and stationarity are measured per run.

G13 checkpoint integration is intentionally out of this proof. Its owner must clear the held input with `clear_input_for(peer_id)`, apply the approved checkpoint, and skip ordinary simulation **of that body only** on that exact physics tick. This component does not yet implement stale-input sequencing across respawns. This is not a packaged game, rendered or human session, 20-seat load test, production protocol, or promotion of a planner gate.
