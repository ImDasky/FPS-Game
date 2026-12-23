# G98 — reusable Godot server-owned health state

The reusable script is `module/relay_health_state.gd`. It extends Godot Node, uses only authority-owned data, has no RPCs or fixture dependencies, and has no reference to a scene, player body, timer, objective, controller, or any source of physical events. G93's private receiver/HUD adapter consumes it from the real G81 authority in the disposable replay. All 22 G81 game files are unchanged; nothing was promoted, packaged, or pushed.

## Integration contract

Mount one state owner on the local Godot simulation authority. It accepts only local authority calls, not a remote client's message:

1. Bind the real admission via `open_round(round_id, seats)`, where each authoritative row is `{peer: int, team: int, epoch: int}`. All rows are validated before any generation is committed. Snapshots are detached copies; numeric peer order is not team assignment.
2. Supply a symbolic `apply_symbol({round, peer, epoch, serial, units}, reserve_zero)`. The event identity follows an admitted actor life, not an arbitrary sender. Nonzero meter reductions require no availability action. To commit a zero value, the synchronous caller must reserve the existing authoritative availability effect using the validated envelope and return boolean true. A missing or refusing reservation leaves meter value and sequence unchanged. A zeroed actor rejects more events while waiting.
3. Invoke `confirm_authored_return(round, peer, retired_epoch, fresh_epoch)` only after the caller sees the originally assigned body physically return at the authored marker under the new motion epoch. The module restores full health and resets that life sequence once. The physical actor, timing, availability protocol, and objective stay outside the module.
4. At ordinary session end call `seal_round(round)`; the next actual admitted round creates full, revision-1 states under fresh epochs. Old envelopes cannot overwrite them. The adapter forwards only owned revisioned state to the owner's existing diagnostic HUD.

## Native evidence

One real two-client Godot loopback match follows the target's visible meter through **100→60→0→100→60→100**. A refused zero reservation writes nothing. The single accepted zero enters G81's already implemented authority-only absence/return, uses the same authored body/marker and a fresh epoch, and neither a duplicate nor further symbol can extend/repeat it. A current life may take a new symbolic reduction; the acquired 60 remains at the real Round 1 capture and checkpoint, before the fresh Round 2 meter resets to 100. The other player's health remains full. Exact old accepted Round 1 and retired-epoch inputs neither write state nor trigger anything. Both ordinary objective scores and their two real score/reset acknowledgments complete unchanged.

```sh
python godot-player/g98/verify_replay.py --out /tmp/g98-native-module.json
```

The first dry run missed the ordinary second capture after native movement braked past the existing score zone; the identical ordinary verifier then passed without changing the level, physics, scoring, or verification tolerance. Raw failure logs are separate from the passed final replay.

No weapon, detection, hit or aiming behavior, source of injury, public network, human playtesting, or production/package integration is part of this proof.
