# Drain Steps Formed Runoff Edge v1

One editable original, dry concrete side repair. The protected tread is unchanged. The artifact is a modeled bevel and one localized lower lip cutback, not a painted dark stripe, water effect, new walking plane, or gameplay asset. The separate gritty shoulder kit is not included.

## Placement

Open **Blender/Drain Steps Formed Runoff Edge v1.blend**. Move its SIDE-ANCHOR as one rigid piece. The local origin is on the existing vertical cheek face at the midpoint. At one unit = one metre, local **+X is outward, +Y runs along the step away from the transverse joint, +Z is up**. The joint-fed worn end is local −Y. The XYZ package envelope is **29.0 × 558.0 × 49.9 mm** (includes the keyed backing). The original dry paste, scoured face and arris materials are retained in the editable master. No textures or linked source project files are needed.

In Godot either drag the GLB directly, or copy **Godot/kits/drain_steps_formed_runoff_edge_v1** under **res://kits** and instantiate its optional wrapper. Keep unit scale. Turn off mesh compression and generated LODs for the exact tested geometry. The optional Relay Fit A sample places the same mesh at **(2.859000, -0.031469, 7.245) m** in Godot, identity orientation. The package does not include the stock apron or change a default scene.

## Stock fit and limitations

The one tested site is the east vertical cheek of the existing fourth Drain Steps row, adjacent to its original transverse drainage joint. In that fit:

- The backing recess is **5.7 mm** behind the cheek, with the trim remaining **19.3 mm** below the unchanged walkable slab plane.
- The module leaves **32.0 mm** between installation and the original opening and its nearest exposed bottom is **6.0 mm** above the original soil.
- The dry modeled worn throat **9.1 mm** cutback is a synthetic abrasion from joint-fed splash and grit on the lower arris. Geometry and moving shadows, not pigment or a wetness model, distinguish it from the flattened control.

No collision or navigation is included. Preserve original planting, host, tread, and outboard clearance. Another site needs its own physical support, drain keepout, and actual visibility check. Do not force this mesh onto a walking surface or flatten terrain to fit.

## Verification

There are nine actual Blender stills: stock/candidate at the original eye height, stock/flat/candidate at a grazing angle, and same-pigment flat/formed clay under two illumination directions. Gray clay keeps the dimensional throat and the two keys change its shadows with an identical formed silhouette. The native Godot 4.8 import and placement checks verify renderer mesh arrays and that no physics/navigation nodes are carried. They are not a Godot screen capture, build/live multiplayer test, or runtime performance proof.
