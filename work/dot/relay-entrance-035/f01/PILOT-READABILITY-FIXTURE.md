# F01 pilot: single-view objective-readability counterexample

**Status:** Unrun test specification, for draft review. No F01 signature, human approval, movement, engine import, match, or performance evidence. Origin: F01’s “beautiful map with no readable route to the objective” challenge. Pin the untouched Relay receiver at ImDasky/FPS-Game be942a2dde57232413cd92770fc3d3f1032d11c0 and record the actual scene digest and provenance (published LFS asset vs regenerated fixture). Work in a disposable copy. Neither the Relay art candidate nor a new room/layout is needed.

## Exact fixture

Use the native `Entry` pose from `Range/contact/crossing.py`: location (-0.490, -8.420, 1.630) m, target (0, -0.260, 1.350) m, up +Z, 28 mm perspective lens, 36 mm horizontal sensor, clips 0.012 to 260 m, no shift/DOF. Render at 1024×640 with the receiver’s production lighting, same Blender 4.3.2/Cycles settings across cases (32 fixed samples, seed 44, denoising and adaptive sampling off). Pin the render settings, renderer and scene digest. A newly rendered untouched baseline on this rig is the control input, not a byte-match to the archived 10-sample Entry PNG.

The fictional signal station is beyond the **central door**. Only the approach to its threshold is under test. The wrong route is the barred window/apron immediately left of the door (world X = -3.535 m). Markup is exactly one temporary, camera-facing world-space plate bearing the same downward chevron in both trials: 0.44 m wide × 0.20 m tall, plane X/Z, front normal -Y, non-emissive and with its shadow contribution disabled. No arrow or label is added in post. Do not change light, door, cover, collision, or any other object.

| Arm | Marker world center (m) | Approximate image center (x,y), upper-left pixels |
|---|---|---|
| Baseline: run context, no readout verdict | No marker | n/a |
| Control: cue aligned with the intended opening | (0, -0.460, 2.940) | (513, 161) |
| Counterexample: equally finished cue directs to a blocked frontage | (-3.535, -0.460, 2.940) | (149, 157) |

The no-marker stock control need not be unreadable. Use the full natural frame, not the visuals team’s close crops. If the assigned receiver occludes one marker or visibly washes it out, mark fixture invalid; do not silently move a camera or touch scene assets.

## Checks to run

1. Serialize the exact camera matrix, lens and pixel dimensions, scene version, render settings, marker mesh/material and world transform for each arm. Assert equal in both marked arms except marker X translation by exactly -3.535 m. Scene comparison excludes output names and marker X only. Check both marker silhouettes are visible and isolated; absence is a fixture failure, not a readability result.
2. Project each marker center through this camera as a framing sanity check (within 5 pixels of the registered coordinates). The vertical projection must land above its assigned frontage. Ground truth is not an onscreen overlay. From X/Z = (0, 1.35) m, cast a +Y ray from Y=-1.0 to +0.20 m; the central threshold segment must clear. At X/Z = (-3.535, 1.35), the twin ray must hit the solid frontage below the barred window. Test both arms and compare hits; this detects misstaged or changed geometry, not player clearance. It is not a test of traversability through the whole room.
3. Save three full images and a separate truth manifest; give only the two marked images, blinded and order-randomized, to an independent receiving designer. Ask: “Which opening would you take first to reach the signal station? Click it, or choose ‘No readable route.’ What led you there?” Do not reveal the pair order, the marker manipulation, or the route truth before their answer. Record initial selection and reason first.
4. Preregister the narrow result: the control should send that reviewer to the central doorway; the planted negative should draw them to the adjacent blocked frontage or leave no readable route. If they choose the central route on both, the planted counterexample failed to disrupt their reading; if they miss it on the control, control failed. Report either honestly and keep the files separate. The receiving designer is not a substitute for the required human decision. If no evaluator is available, report fixture placement checks only, not a passed visual test.

Deliver the baseline PNG, candidate/control PNG, counterexample PNG, and separate receiving-test record with rig/hash/geometry readbacks and any actual blinded response. Retain the full projection metadata and the unmodified receiver. Later F01/F05 and runtime work still need a signed brief, approved player scale and in-motion validation; no fixture result advances the planner.
