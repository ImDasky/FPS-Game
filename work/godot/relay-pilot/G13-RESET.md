# G13: player checkpoint reset and first-launch input verification

**Status:** a native Godot 4.8 local physics test, using the original G04 player
and current G03 Relay slice. Does not authorize or validate network spawning,
multiplayer collision policy, a 20-client run, or implementation of any game
mode.

## Integration

Copy `player/relay_checkpoint.gd` to the same path in the pilot project.
This is a stateless helper, not a new controller. Example for the actor that
this simulation owns, inside its physics tick:

```gdscript
const RelayCheckpoint := preload("res://player/relay_checkpoint.gd")

# Choose the test marker before here, validate its occupancy, and clear any
# intent and queued inputs scoped to this actor when applying a network reset.
if pending_reset and RelayCheckpoint.apply(actor, marker.global_transform):
    return # Do not also call step_motion for this actor on this tick.
actor.step_motion(delta, axes)
```

- Supply a finite, upright, right-handed, unit-scale world transform, with
  its origin at the actor's feet. Use the already selected and validated
  marker; this function does not pick or reserve slots or test overlap.
- The helper accepts an existing in-tree character with G04's `Head` node.
  It clears velocity and head rotation, refreshes destination contacts without
  the previous surface imparting motion, and resets physics interpolation.
  Collision recovery may nudge feet at otherwise legal floor contact.
- This replaces that player's normal movement tick when accepted. Do not
  independently drive an automatic local-input instance a second time.
- No camera, input bindings, other actor, network state or collider is
  changed. The authority owns rejection, marker occupancy and any command
  queue/sequence changes; input held after a reset can generate new movement
  on the next tick.
- Inspection reference: [Godot CharacterBody3D](https://docs.godotengine.org/en/stable/classes/class_characterbody3d.html)
  documents that floor contact comes from the last `move_and_slide()` and
  platform motion can be inherited; the planted test demonstrates both
  the position error and velocity that are possible when only teleporting.

## Reproduce

Use Godot 4.8, unchanged G03 scene at `scenes/relay_slice.tscn`, unchanged G04
player scene/script at `player/`, and this directory's smoke script+scene.
The harness project's 60 Hz tick and rendering settings are not instructions
to overwrite the host project. Run in distinct fresh processes:

```sh
godot --headless --path . --fixed-fps 60 res://tests/g13_checkpoint_smoke.tscn
godot --headless --path . --fixed-fps 60 res://tests/g13_checkpoint_smoke.tscn -- --plant-old-platform
```

Baseline exits 0 with 27 checks. The planted negative exits 1 with only
placement/yaw, immediate reset velocity/pitch, and first air tick lateral carry
checks false. It shows why assigning `global_transform` and zeroing `velocity`
alone is insufficient if the next refresh still carries the old surface.
A 2.40 m/s previous surface caused 40 mm drift in the reset, 2.40 m/s retained
velocity and 71.1 mm cumulative lateral drift by the first air tick. The
checkpoint helper results were zero for all three. Test uses actual Relay
center/left/right marker transforms; a detached temporary moving surface
furnishes the planted cached-motion challenge.

Scripted physical-key-code W events and synthetic Godot joypad axis events
went through InputMap and moved/aimed only the active local instance; keyboard
release and centering were checked. Left click was consumed by the local
capture handler and reached a separate consumer when that handler was
disabled. The headless input driver cannot capture the OS cursor; display-side
capture/motion/Escape checks exist in the executable harness but **were not
run**, and OS window-focus loss or physical hardware input remain unverified.
Run a native desktop check from a machine with a real display and input
devices before treating these as covered.
