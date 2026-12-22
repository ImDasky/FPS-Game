# Before the brick wall
## A source asset workshop for a 20-player FPS

**Production design study 01 · First-person masonry · 20 December 2026**

The test is whether a second artist can make a convincing chipped doorstep using the first artist’s source work, without painting over its mistakes or copying the original wall. The first author builds a usable chip shape and a way to place it. The next author tests where the method transfers and where a new material needs its own source.

This study expands the brick tasks B01–B08 from the pilot. Each row below describes something another person or tool can use. Keep steps inside one working file under one owner until a clean handoff is possible. The examples are proposed project choices. Only the layout arithmetic was tested.

## 1 · Work backward from a specific view

Start with a player leaning around a depot entrance. A gloved hand passes within half a meter of a worn door jamb. An opponent crosses the opening several meters away. The jamb is close enough for broken edges to matter, and the background must stay quiet as the opponent moves.

| Visible feature | Source it needs | Where to spend detail |
|---|---|---|
| Broken outer corner against open sky | A damaged corner profile, a small mesh variant and a collision comparison | Mesh where the outline actually changes |
| Shallow missing flakes on brick faces | A chip depth stamp, an edge band and a placement rule | Height and derived surface normal |
| Rough clay inside the break | Clean face and fresh fracture samples, each with color and surface response | A mask derived from the same chip |
| Faint grit in the clay | A fine detail sample of known physical extent | A separate detail layer if the main texture cannot hold it |
| Grime below the sill | Clean dirt sample plus a mask driven by the sill and water path | Building-specific layer, so every tile does not repeat a stain |
| Edge of the doorway used for aiming | Original gameplay plane, eye-height guide and reference shot traces | Collision and visibility remain under level-design control |

**First review decision.** Mark one chip in a usable reference. Identify which of these features it actually shows. If the chip is only visible in a reference close-up, estimate whether it can survive the intended texture resolution and camera distance before authoring it.

## 2 · Make the smallest useful set of sources

Use an existing licensed library item or built-in node when it passes the same checks. Capture or author the missing pieces. Record the origin and any restrictions. Treat single photographs as appearance references unless calibrated measurements support stronger claims. Mark invented depth or roughness as artist estimates.

| ID | Inputs | Reusable output | Reject or revise when |
|---|---|---|---|
| R1 | Intended camera and gameplay edge | A locked near, approach and across-door camera path, plus the target silhouette | The viewpoint hides the edge under review |
| R2 | Cleared overview and close-up sources | Crops labeled intact face, edge, fracture interior, mortar and contamination, with scale and uncertainty | Directional shadow is misread as pigment or missing material |
| R3 | R1, R2 | An art-direction sheet showing a preferred example, one too smooth and one too damaged, with reasons | The reviewer cannot name what separates the three |
| T1 | R1, world units | A test scene with a flat panel, a solid outside corner, a step, ruler, fixed exposure, neutral light and movable side light | Changing the material also changes the camera or exposure |
| T2 | T1 | A raised ridge, recessed trench and flat control in the actual import path | A deliberately inverted normal or incorrect scale goes undetected |
| L1 | R2, module grid | A dimension preset for unit pitch, joint width, bond, repeat and millimeters per texture pixel | The repeat fails to preserve the alternating courses |
| L2 | L1 | A repeating cell identifier and local coordinates per brick, including split bricks across texture boundaries | A brick that crosses a boundary is treated as two |
| L3 | L2 | Separate clay and mortar masks with a defined boundary convention | Gaps, overlap or disappearing joints appear after sampling |
| L4 | L3 | Distance inward from a clay edge and a separate corner region | A detail intended for the edge can land in the middle |
| S1 | R2, T1 | A clean fired-clay sample without joint, chip, directional shadow or grime | It visibly tiles or includes a second material |
| S2 | R2, T1 | A clean fracture-interior sample | The difference from intact clay comes solely from painted lighting |
| S3 | R2, T1 | A clean mortar sample and a separate joint cross-section | Mortar shading implies raised joints when the profile says recessed |
| D1 | R2, R3 | One asymmetric chip outline at physical scale | It reads as a circular brush dab or contains a shadow |
| D2 | D1, T2 | A grayscale depth stamp with a defined zero and a cross-section labeled in millimeters | Rotating the light turns the missing flake into a raised lump |
| D3 | D2 | A cut-region mask and transition band taken from the same depth stamp | The interior material extends beyond the cut |
| D4 | D1–D3 | Two further shapes built from distinct fracture examples | All three are recognizable rotations of the first |
| D5 | L2, L4, D4 | Seeded selection of eligible edge positions and stamp orientation | A seed change moves joints, creates mortar chips or coats every edge evenly |
| D6 | D5, S1–S3 | A clean, lightly chipped and heavily chipped specimen using the same underlying dimensions | A preset alters the scale, camera or lighting |
| P1 | D6, T2 | A reusable material graph with labeled controls and a clean default | It requires an invisible manual touch-up to generate the accepted version |
| P2 | P1, R1, R3 | A blind comparison on the wall, doorway and a new brick step | The second artist has to modify the shared source to make a normal variation |

Start B02 with approved L1–L4. B03 takes the joint profile from S3. B04 takes D1–D6. B05 derives normals from the assembled height. B06 and B07 use the same region masks with independently authored color and roughness responses. B08 packages P1 after checking P2. The original import, full-wall and player-visibility tests still apply.

## 3 · Inside one chip

The following is a concrete candidate recipe for D1–D5. These are working operations within one authoring session. The reusable stamp and the placement tool can be reviewed separately.

1. Trace the boundary of one missing flake from a scale-labeled reference. Keep the reference crop separate from usable texture data. Mark the intact edge, the outside of the brick and the fracture direction.
2. Establish local axes. One axis follows the edge. The other points inward. Choose a pivot on the original edge so different shapes can replace one another without changing the placement code.
3. Sculpt the profile in a neutral material. Preserve a recognizable planar break, a shallow shoulder and an irregular lip where supported by the reference. Do not add grit yet.
4. Store a linear depth field with zero meaning intact and one meaning the preset maximum cut. Store that maximum in millimeters. Make the signal reach zero at the stamp border wherever the cut must end.
5. Set the surface height to the intact height minus the scaled cut inside the permitted clay region. Use the deepest cut where stamps overlap for this prototype. Check that stacking two identical stamps cannot double the depth.
6. Derive a fracture interior and a feathered transition from the actual cut. Use them to blend the clean samples. Derive normals from the final height at the correct physical scale. Keep lighting and ambient shadows out of the base color.
7. Test a single isolated stamp under moving light, then against a straight edge and a corner. Inspect the depth cross-section and the channel overlays. A visible notch in the outer silhouette needs a geometry variant.
8. Once the stamp passes, make the placement rule. Choose from eligible locations using a repeatable seed, wrapped brick identity and independent variation controls. Bias damage using a deliberate history of contact. Let a protected wall remain mostly intact.
9. Review the distribution on a longer surface. Use an object-specific mask for damage caused by the doorway. A repeating material alone cannot know where carts hit a corner.

**The first publication contains** the editable stamp, pivot, orientation, physical dimensions, depth convention, source provenance, test renders, usage limits and revision. A generator using the stamp is a separate publication. An artist can replace either without recreating the other.

## 4 · A technical check before art production

Illustrative dimensions for a square test patch are 2,000 × 2,000 mm, 200 × 100 mm pitch including a 10 mm joint, 190 × 90 mm clay faces and a half-pitch offset on alternating rows. This gives ten columns and twenty courses. Use the dimensions of the selected reference in production.

At 2,048 pixels across, a 0.25 mm pore spans 0.256 pixels, a 2 mm nick spans 2.048 pixels and an 8 mm flake spans 8.192 pixels before filtering. The pore cannot resolve as an individual shape in this base map. Test a separate fine detail layer or represent its aggregate effect in roughness. Check again at gameplay distance.

For the straight rectangular prototype, compute the row by rounding y divided by course pitch down. Shift x by half a brick pitch on odd rows. Compute column and local coordinates from that shifted position. Wrap row and column IDs by the repeat counts. Inside each cell, the closest of the four side distances minus half the joint width gives the signed margin to the clay face. Positive values are inside clay. Define zero consistently. This simple margin measures inward edge distance, and needs a different formula for curved edges.

**Numerical checks performed.** The example passed 5,400 comparisons of IDs, local coordinates and margins after translation by one repeat. On the shifted course, samples 5 mm either side of the seam belonged to the same brick. A 2,000 mm repeat with an 80 mm course pitch failed as expected because 25 alternating courses do not close. A 1,920 mm repeat with 24 courses passed. These checks cover the proposed mathematical layout. They say nothing about the appearance of an actual texture, engine filtering or visual approval.

## 5 · How six workers would start

After the creative lead selects the doorway and desired condition, DOT can assign independent work to available workers. Each line has one owner.

| Worker | First output | Next useful handoff |
|---|---|---|
| 1 · Reference artist | R2, measured sources and uncertainty | R3 with the creative lead |
| 2 · Technical artist | T1 and T2 using the selected R1 views | Check the D2 relief without changing the source |
| 3 · Procedural artist | A layout implementation exercised with the numerical fixture | Bind to approved L1 and deliver L2–L4 |
| 4 · Material artist | Inventory existing clay and fracture samples | Deliver S1 and S2 after checking R2 and T1 |
| 5 · Surface artist | Inventory mortar profiles and source examples | Deliver S3, then review alignment of the finished joint |
| 6 · Sculptor | Identify candidate chip shapes from the chosen reference family | Deliver D1–D4 once R2 and R3 pass |

DOT reserves the final material graph for one integrator. Other workers publish read-only inputs. Give another artist the second-use test and reserve creative approval for a person. Unavailable tools or unrun checks leave a candidate pending. Lock accepted revisions, record consumers and retest affected uses when a source changes.

**Stop expanding the library** when these two uses pass. Add another source only when a named consumer needs it or a recorded defect demonstrates a gap. Keep an approved source limited to its tested domain. A ceramic edge fracture may need different shapes and profiles from fired clay.

## 6 · Repeat the method across departments

| Finished result | First reusable source | Tool or rule | First proof |
|---|---|---|---|
| Steel service door | Folded sheet profile, gasket section, hinge pivot and bare steel | Sweep profiles, place hinges and apply paint loss through a mask | Change the width without stretching the profile or moving the hinge axis |
| First-person glove | Hand proportions, joint axes, flexion poses, leather grain and seam profile | Hand rig, skinning weights and corrective shapes | Grip two differently sized props without finger collapse |
| Reload animation | Grip poses, contact markers, attachment sockets and ammo event timing | Pose library and object attachment transitions | Interrupt on either side of the ammo event and compare hands with inventory |
| Footsteps | Separate heel, toe, grit and gear recordings tagged by surface and weight | Foot-contact events, variation selection and room response | Cross a material boundary at two speeds without double triggers |
| Dust impact | Puff opacity profile, particle motion sample and surface tint | Reusable emitter oriented to the hit surface | Inspect impacts against light and dark walls during movement |

## Studio sources

- [Activision Shanghai and Infinity Ward on Dark Water](https://www.callofduty.com/blog/2022/08/call-of-duty-modern-warfare-II-dark-water-deep-dive.html) describes combining and refining scanned inputs for new textures.
- [The Division 2 material team](https://magazine.substance3d.com/the-division-2-how-to-leverage-the-entire-substance-toolset-for-aaa-game-production/) describes custom nodes, dependency validation, geometry-driven grime and intermediate maps for individual tiles.
- [CD Projekt Red on Cyberpunk 2077](https://www.adobe.com/products/substance3d/magazine/cyberpunk-2077-a-world-full-of-substance.html) describes reusable clean materials, microblend textures and custom generators.
- [Splash Damage on Gears Tactics](https://www.adobe.com/products/substance3d/magazine/destroyed-beauty-texturing-gears-tactics-with-splash-damage.html) describes a shared library of filters, patterns, brushes, materials and export settings.

These are precedents. The workshop IDs, dimensions, assignment order, proposed stamp workflow and acceptance checks are specific to this study.
