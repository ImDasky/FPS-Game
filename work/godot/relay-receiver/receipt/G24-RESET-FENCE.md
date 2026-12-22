# G24: result-to-checkpoint fence for the shared Relay match

**Scope:** one composed two-client Godot pilot, starting with G21's owned
camera/input, G23's exact captured-objective receipts, and original G08
seating/G13 placement. This is not a rematch, persistent score, game-mode
rewrite, prediction, or a two-player balance result.

Mount `movement_probe/relay_epoch_motion_link.gd` on the same `RelayMotion`
node path on the authority and both clients in the composed launcher. Use
the existing `player/relay_checkpoint.gd` and unchanged G04 body. Leave the
old G16 stand-alone motion probe in place; never mount both transport
implementations on the same live node. No default public listener is added.

## Shared host placement

1. G08's `player_spawned` callback adds the passive server-owned body, sets
   its assigned world feet transform, then registers it with motion and the
   existing G19 objective owner. This freezes the authored session marker as
   the seat's checkpoint. The server grants that seat a fresh input epoch.
   G21 waits for `has_local_input_epoch()` before sending sampled axes. The
   motion link derives the seat from the registered loopback RPC sender ID, never a
   client-supplied seat/pose. `send_local_axes` remains compatible.
2. After committing the capture and receiving both exact G23 result echoes, call the
   server-only `queue_round_checkpoint(score.round_id)` once. Keep calling
   `step_authority` on the next server physics tick. It applies original G13
   at both original feet markers, skips both selected bodies' normal
   movement for that tick, clears only those seats' cached commands and
   advances their epochs. Neither client can request a checkpoint or change
   objective state through this transport.
3. `reset_applied` emits the authoritative round/reset/frame and both
   positions/epochs. Both clients receive that exact pose frame before
   `reset_observed`. In the G21 callback, release held controls, neutralize
   the local look and cached axes, then read positions from the actual two
   replica anchors. Call `acknowledge_checkpoint(round_id, reset_id, actual)`
   after checking the local view is still owned. Do not pass `report.poses`
   back instead of reading the rendered scene tree anchors.
4. The authority keeps both bodies still and accepts no new motion until
   teardown. Treat `reset_confirmed` as the one two-receipt fence; log/reset
   only if sender set, round, reset ID, pose frame, epochs and both positions
   agree. Then use the original G08 end/empty-roster receipt flow. G19 has
   already committed the score and is not sampled again. Any `reset_fault` or
   missing second receipt keeps the gate unverified.

Client `reset_observed` report keys: `round_id`, `reset_id`, `frame`, `ids`,
`poses`, `local_epoch`, `previous_local_epoch`. Server reports use `round_id`,
`reset_id`, `frame`, `ids`, `poses`, `previous_epochs`, `epochs`,
`normal_movement_steps`; `reset_confirmed` includes `receipt_ids`.

## Exact integrated acceptance and failure controls

- An ordinary movement sample captured before the reset must retain its
  original epoch even when dispatched later: capture through
  `capture_local_intent(Vector2(0, 1))` in each client's active view and pass
  it unchanged to `send_captured_intent(sample)` just before that client's
  reset acknowledgement. Require two distinct `stale_intent_discarded`
  events with old/new epochs, no post-reset `intent_observed` for those
  samples, and both authority cache values still zero at the receipt fence.
  Do not inject near a public service or change simulation based on this
  diagnostic input sample.
- A transmission to the wrong frame/pose, a duplicate receipt, or a missing
  second receipt must not complete. Keep original G08 teardown singular and
  gated. Compare the actual observed reset anchors and proof of two senders
  against `reset_applied`, not only a callback count.
- Require **no ordinary movement step on the reset physics tick** and hold
  the pose through acknowledgement. The inherited G20 isolated test
  demonstrates why retaining old intent or clearing a cache for the wrong
  owner is a failing control. G24 clears exactly the two selected/registered
  seats; the reset's pose/velocity must remain neutral while the host
  awaits receipts. No stale-input acceptance should be hidden by the hold.
- A blocked G23 route must still give no award and no checkpoint: there is
  no two-result receipt fence to call. Keep that control in the same launch
  harness. Do not report a second round simply because both return to spawn.

Receiving host status: adapter and pinned G13 source Godot 4.8 parser pass.
Execution of the three-process shared launcher and independent receipt are
separate from parse checks; claim live proof only from its actual result.

