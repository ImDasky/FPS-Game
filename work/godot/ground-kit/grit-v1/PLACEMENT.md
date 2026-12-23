# Drain Steps Dry Grit v1

**Two ways to use one original asset.** The editable Blender master contains 51 individually selectable, ID-stable grains. The portable Godot mesh has 1,710 triangles and three dry nonmetal materials. No painted height, normal, opacity or site UV textures, no collision or navigation nodes, and no changes to the source terrain, planting or walking slab.

## Blender

Open **Blender/Drain Steps Dry Grit v1.blend**. Move or rotate the EDGE_ANCHOR as one rigid assembly. You can edit or reseat an individual grain on a different receiver; that creates a new fit, outside this kit's verification. At 1.0 unit = 1 metre, **+X faces out from the walkway, +Y runs along its edge, +Z is up**. The origin lives on the inboard long edge. Local Z = 0 is a placement datum, not a raised foot or modeled foundation. Footprint is **141.4 × 780.4 mm** across and along the edge. The 60.8 mm local height box includes the original terrain's tilt and embeds the grains; in the demonstration, actual visible peaks were only 4.3–16.9 mm.

## Godot

Either drag the GLB into your own scene, or copy the complete **Godot/kits/drain_steps_dry_grit_v1** folder to **res://kits/drain_steps_dry_grit_v1** and place **drain_steps_dry_grit_v1.tscn**. The asset does not activate itself. Godot's coordinates are **X, Z, −Y** relative to the stated Blender axes. Keep rigid unit scale. In import settings disable mesh compression and generated LODs; the native verification also disabled generated shadow mesh, preserving indexed render arrays without proxies. **relay_fit_a_opt_in_example.tscn** adds this exact visual asset at the known Relay demonstration transform (3.064, -0.084356, 9.520) metres, with identity basis. It does not include, load or change Relay's original stock ground. Only instantiate it into the matching existing Relay receiver.

Check visible undercut, the surrounding slope, and untouched walking surface before keeping any manual placement. At native original Relay Fit A the visual begins **206.6 mm** outside the cast walking slab, with bases ≈4.0 mm below the old earth at the sampled peg rings. This is an authored, original dry mineral finish, not measured photogrammetry or a wet coating.

## What the matched proof shows

**Proof/01–05** contain actual Blender stock/placed eye-level imagery, the deliberately flattened control, gray-clay physical geometry and a reverse-key gray-clay capture. The surface shapes remain visible with texture and normal maps disabled; the same shapes cast a different shadow under the opposite key. The recovered asset's visible footprint matched the prior Relay study exactly. The Godot 4.8 receipt is actual imported geometry and placement, not a rendered Godot frame, collision run, or hardware benchmark.

**Only Fit A is verified.** A second stock apron region failed all 100 bounded rigid placement tests. In the photographed rejected example, some bases intersected earth by 16.5 mm while others floated by 10.5 mm. **Proof/06–09** and the dimensioned sections retain that negative. It is deliberately not an engine fixture or a recommendation to modify that slope. For a different receiver, inspect and reseat individual grains, or hold the full assembly; do not flatten ground, move planting, or change collisions to make it fit.
