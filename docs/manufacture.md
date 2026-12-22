# From one physical feature to a playable encounter

**Acceptance question.** At the intended distance, can a player recognise what the object is, what happened to it and how it affects the route? Make a failure visible before attempting a family of variants. Retain the rejected piece, the unchanged reference and the proposed replacement.

| Deliberate flat failure | Physical masonry under the same light |
|---|---|
| ![Old clay control](../DOT-FPS-Production-v7/examples/old-clay.png) | ![New clay control](../DOT-FPS-Production-v7/examples/relief-clay.png) |
| ![Raking light on the chipped face](../DOT-FPS-Production-v7/examples/relief-clay-raking.png) | ![Finished brick](../DOT-FPS-Production-v7/examples/relief-main.png) |

## Reproduce the control first

Install [the project tools](setup.md) and hydrate the inputs. The rehearsal copies the generator, primitive dependencies and opening records into an unused folder. The output path must be new. From the project root run

```sh
git lfs pull --include="DOT-FPS-Production-v7/**"
.venv/bin/python -B collaboration/rehearse.py .scratch/brick-01
```

For the packed master, old boxes and transfer renders, add `--blender /absolute/path/to/blender` and change the destination to `.scratch/brick-02`. Use version 4.3.2. The comparison intentionally exits nonzero on **any** changed reference hash. Read comparison.json even if the generator completed. The [original instructions](../DOT-FPS-Production-v7/brick/README.md) explain each manual command. In a copy, pass a separate preset to skin.py with `--preset` and use a new directory per experiment. The transfer script expects the default grid size. Never extrapolate its error report to a different sampling grid.

### What the brick system does

1. **Anchor the patch.** [Geometry](../DOT-FPS-Production-v7/tools/example/geometry.json) supplies stable host IDs, opening bounds and damage anchors. [Preset](../DOT-FPS-Production-v7/brick/preset.json) places a 1,200 × 900 mm patch at X 200 and Z 1,200 mm. The retained record includes 58 host cells, 12 events and one pinned event. Preserve identity and exclusions when changing stock.
2. **Separate stock from damage.** [Primitive manufacture](../DOT-FPS-Production-v7/primitives/make.py) supplies the chip operation. [Surface manufacture](../DOT-FPS-Production-v7/brick/skin.py) uses deterministic fields, different face seating and slope, rounded and cut profiles, worn edges, nearby mortar and the inherited events. The stock and joint seeds are 137 and 22. A 4 mm cut preset is specific to this trial.
3. **Keep distinct physical scales.** Sample four times per mm for a 4,801 × 3,601 field. Transfer broad relief to a 1 mm grid of 1,201 × 901 vertices, or 1,080,000 quads. The little-endian mesh file starts with two unsigned 32-bit dimensions and then float32 heights. [Mesh assembly](../DOT-FPS-Production-v7/brick/mesh.py) converts mm to metres, putting positive relief toward negative Y. Colour uses sRGB. Roughness and residual bump are data. Keep the generator's lossless maps intact because the transfer decoder expects their original format.
4. **Measure the actual shape.** [Diagnostics](../DOT-FPS-Production-v7/brick/diagnose.py) read heights without RGB or bump. They check the host set, anchors, pin, opening clearance and finite values. The [control report](../DOT-FPS-Production-v7/examples/brick-diagnostics.json) has a whole-patch P05 of −6.1673 mm and P95 of +3.2195 mm. Interior sampling starts 12 mm inside each visible rectangle. Use these as evidence for this clay lot only.
5. **Change one variable per capture.** [Views](../DOT-FPS-Production-v7/brick/views.py) hold camera and sun constant for the old and revised patch, then reverse light, rake across the face and restore materials. The normal camera is at (1.313, −1.22, 1.776) m with a 61 mm lens. Check the same feature at the actual player field of view separately. Inspect tile repetition across a long run as well as a close crop.
6. **Test what survives export.** [Transfer](../DOT-FPS-Production-v7/brick/transfer.py) fits a reduced triangulated surface, refines residual peaks and projects tangent-space detail. Reopen the GLB and compare scale, vertex and triangle counts, maps and errors. This is a single-sided patch. Build a real return at an opening. A shot through the back, an exposed corner or a broken edge needs separate geometry and collision tests.

### Rehearsal result from this import

Python 3.12, NumPy 2.5.5, SciPy 1.18.1 and Pillow 13.0.0 on this Mac reproduced the height mesh, model and diagnostics byte for byte. The GLB differed. The reason for the triangulation difference is unconfirmed. The archived GLB remains the control.

| Measurement | [Archived](../DOT-FPS-Production-v7/examples/result.json) | [Rehearsal](evidence/brick-transfer-macos.json) |
|---|---:|---:|
| Vertices | 14,470 | 14,476 |
| Triangles | 28,508 | 28,515 |
| Median absolute height error, mm | 0.2456 | 0.2440 |
| P95 error, mm | 0.9507 | 0.9541 |
| Maximum error, mm | 2.5958 | 2.5976 |

[Four digest checks](evidence/brick-comparison.json) · [Reopened GLB render](evidence/brick-reload.png). Blender 4.3.2 reopened the rehearsal at 1.2 × 0.9 m with the expected maps and its own recorded counts. A successful reload does not resolve the byte difference. Keep the generated copy separate, record library and platform versions and inspect transfer changes independently. No game performance conclusion follows.

## Reuse the method across stock and scale

| Stage and authoritative detail | Deliverable | Reject or hold if… |
|---|---|---|
| [01 · Reference](../DOT-FPS-Production-v7/documentation/FPS-Reference-01.md) | Named consumer, intended distance, source lineage, allowed use, scale, paired light directions and reserved comparison | Permission, scale, lighting or the held-out view is unknown |
| [02 · Primitive](../DOT-FPS-Production-v7/documentation/FPS-Primitives-02.md) | A dimensioned section, axis, pivot, sign, exclusion and intact equivalent | A cut adds material or enters a protected area |
| [03 · Generator](../DOT-FPS-Production-v7/documentation/FPS-Procedural-Tools-03.md) | Stable IDs and deterministic ranges for stock, placement, wear and finish | A local change moves an unrelated neighbour or breaks an opening |
| [03.1 · Form](../DOT-FPS-Production-v7/Physical-Surfaces-031.md) | Geometry-only depth and registered clay, opposite light and oblique captures | Colour hides the same flat profile as the failure |
| [03.2 · Response](../DOT-FPS-Production-v7/Material-Response-032.md) | Unlit pigment, highlight travel, roughness, residual grain, clean and dirty versions | A painted highlight stays fixed as the light moves |
| [03.3 · History](../DOT-FPS-Production-v7/Environmental-History-033.md) | Trace a leak, wheel or impact across all affected surfaces | Water crosses a barrier or wear appears on a protected face |
| [03.4 · Assembly](../DOT-FPS-Production-v7/Physical-Assembly-034.md) | Opening, returns, bearing surfaces, fixings, gap stack and grade in section | A floating washer, paper-thin reveal or obstructing trim survives inspection |
| [03.5 · Kit and placement](../DOT-FPS-Production-v7/Modular-Architecture-035.md) | Alternate placement, preserved clear volumes, endpoints from both sides and an intentionally blocked route | The detector misses the known failure or the second layout merely repeats the first |
| [Transfer and match](../DOT-FPS-Production-v7/pilot.json) | Cooked import, material and collision readback, movement, visibility, profiling and a tested objective loop | The only evidence is a Blender view, an unmeasured budget or a single approach |

### Apply this at Relay 05

Use [one fitted screen](../Range/contact/Relay.blend) to read the evidence in [the interactive review](../Range/Review.html). [Form](../Range/contact/form.py) generates the concrete, timber and rut. [Lab](../Range/contact/lab.py) borrows the original brick rig. [Crossing](../Range/contact/crossing.py) adds bearing shoes, returns, local terrain grading and rooted foliage. [Probes](../Range/contact/probe.py) check the saved assembly. Use a copy of Range with its Workshop and v7 dependencies in the same relative positions. Some commands overwrite previous outputs. See [the exact build sequence](../Range/README.md).

- On a façade, cut one opening, fit the reveal and sill, anchor the fasteners and compare the near and far panes from a moving viewpoint. Suppress reflections for a control. Preserve the view through the opening.
- In an interior, detail a single work surface or piece of equipment. Check thickness, support, contact wear, light sources and both sides of a low silhouette before populating a room.
- In terrain, shape the receiving ground first. Show the compacted interior of a tread against loose shoulders and vary the transition into adjoining grade. Retain the failed rectangular fit.
- For foliage, sample actual terrain triangles, place the root, form the stem and leaf fold, and inspect with backlight. Check repeat rhythm, wind, distance transitions and player visibility. A buried origin alone cannot prove good contact.
- At a gameplay boundary, test the clean layout, the decorated one and an intentional obstruction. The current 1.63 and 1.02 m sightlines are provisional. Their result does not prove capsule movement, bullet resistance, visibility in motion or balance.

No branch advances automatically. DOT must verify the input revision, review independence and required human decisions. Keep a separate record of the originating failure, what changed and what remains unverified.
