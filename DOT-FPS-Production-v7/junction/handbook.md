# 03.4 · Physical assembly, junctions and construction detailing

**Depot / GATE-03 · DOT production system v5 · Original game-art study for a 10v10 infantry pilot**

An artist can make a convincing brick and a convincing steel jamb independently. Place them next to one another and a third asset becomes necessary. It defines which edges stop, what bears on what, which gaps close, where water goes and what the player can pass through. Manufacture that interface before commissioning the full entrance.

**Look first.** Open [Junction-Lab-034.html](Junction-Lab-034.html). Select *Foot* and alternate between *Finished* and *Clay*. Trace the yellow guard down to the lower apron. In the section below, change 120 mm to 60 mm. A drop from the same point now misses the sill. The images show one built state. The moving diagrams are independent numerical experiments.

**Scope.** One permanently open doorway, an exterior right turn and a short interior dressing set. The 2,000 × 2,400 mm passage comes from the original pilot. The joint design, finish, history and tolerances are proposals. None has a production sign-off. The dimensions describe fictional game geometry. Do not use them to specify real construction.

## 01 · What to borrow from production practice

| Public evidence | How DOT should apply it here | Where that inference stops |
|---|---|---|
| [Adrian Björkerud of Embark on building tools for THE FINALS](https://www.sidefx.com/community/making-the-procedural-buildings-of-the-finals-using-houdini/) describes distinct render meshes, Boolean shapes and attachment sockets. Artists can also place modules manually. | Give the lining a visible section, the wall a separate cut specification and the fittings local coordinates. Keep a manual correction tied to the stock address that needed it. | This study computes rectangular cuts directly. It does not contain the studio tool, destructive simulation or any of its assets. |
| [Bethesda Game Studios, Fallout 4’s Modular Level Design, GDC](https://www.youtube.com/watch?v=QBAM27YbKZg) discusses developing a kit in concert with level production. | Test one contact on a route, then test its second use before approving a library. | Six lanes and the exact checkpoint count are project design choices. |
| [Epic’s static mesh pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine) covers pivots, sockets and collision import. [Epic’s collision reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/simple-versus-complex-collision-in-unreal-engine) distinguishes simple shapes and triangle queries. | Author a frozen proxy independently, define intended query channels, then read back the receiving build. | A Blender segment test does not establish engine collision, player traversal or networking. |
| [Steel Door Institute frame guidance](https://steeldoor.org/ansi-250-11/) distinguishes existing and new masonry. [SDI detail drawings](https://steeldoor.org/sdi-111/) show alternative profiles and fixing arrangements. | Classify the opening before drawing a joint. Keep a plate, a flexible joint and a shim distinct even if they project onto the same few pixels. | The fictional deep lining uses simplified solids. These links explain what to investigate. No product dimensions were certified. |
| [Building Science Corporation on water at openings](https://buildingscience.com/documents/information-sheets/pan-flashing-for-exterior-wall-openings) illustrates slopes, terminations and discharge. | Trace a source to the surface it can actually reach. Re-run the trace when a projection changes. | The example uses a vertical drop and a straight slope. Wind, fluid flow, waterproofing and capillarity are outside the model. |

Research links establish working principles. They do not fill a physical reference requirement automatically. The catalog still asks for attributable source material, compatible sections and review. This is our proposed process for an original shooter. It makes no claim to reproduce a proprietary studio pipeline.

## 02 · Build the inputs before the doorway

Every entry below is a small reusable asset. A producer should deliver the named input, its coordinate system, one failing variant and one consuming operation. Preserve separately what is observed, what is calculated and what is chosen for art direction.

| First thing to make | Exact contents | First consumer and rejection |
|---|---|---|
| Registered section | Paired front and side or rear evidence, handedness, shared landmarks, scale, uncertainty and explicit unknowns | Section author rejects a guessed back face passed off as measured |
| Clear prism | Two X limits, floor, head, depth, outward normal, eye and movement cases | Cutter rejects a trim change inside the passage |
| Cut schedule | Per-edge profile width, joint reserve and resulting rough limits | Brick generator rejects using the clear width as the rough width |
| Closing unit | Source cell, course parity, clipped interval, bed stop, return and exposed cut face | Bond review rejects a loose sliver or a continuous face through an opening |
| Corner edge | Two ordered boundary curves in world mm, material phase, normal directions and shared station IDs | Return review rejects a reversed frame or a single changed sample |
| Section profile | Local origin, interior face, reveal depth, lips, backs, stops and deliberate cavities | Lining tool rejects a screen-facing rectangle with no side profile |
| Seating strip | Named support, local plane, contact extent, finish and edge clearances | Fixing placement rejects a center on the face when the washer overhangs it |
| Gap stack | Face bead, backing, unfilled span, rear closure and discrete support zones | Cross-section review removes the front bead to expose impossible overlaps |
| Fixing stack | Host ID, axis, bearing circle, seat height, washer, head, recess, coating exclusion and removal state | Fitting review rejects a floating ring even when ambient shadow hides it |
| Grade section | Interior plane, apron level, shoulder, toe, bottom, thickness and screw sockets | Threshold author rejects a coplanar screw cap or an open foot |
| Discharge pair | Outlet anchor, enabled state, receiver bounds, first hit, exit and local deposition ownership | History transfer rejects an unchanged wet mark after emitter removal |
| Service endpoint | Support or penetration, route, clamp or weld eligibility, finish break, visible termination | Utility review removes the bracket and checks which marks survive |
| Inspection track | Fixed camera, light, stations, trace endpoints, response mask, expected result and defect copy | Independent reviewer verifies that a deliberate defect is detectable |

**A useful stopping rule for subdivision.** If an instruction can fail in two places owned by different inputs, split it. A request to “make believable hardware” leaves support, orientation, contact and wear unresolved. The first operation on a fastener can be as small as returning the host plane and the maximum supported radius. The next operation consumes that value. A producer should never need to invent an unseen substrate to finish a beauty pass.

## 03 · One fixed opening worked through

Use millimetres. The exterior elevation faces −Y. X runs right, Z runs up and the exterior wall reference plane is Y = 0. One Blender unit represents one metre. Convert at the scene boundary. Keep placement, unit scale and local handedness in the manifest.

| Quantity | Value | Consequence |
|---|---|---|
| Existing bay | 4,800 wide × 3,400 high × 220 deep | The original wall proxy spans Y = 0 to 220 |
| Clear passage | X = 1,400 to 3,400 and Z = 0 to 2,400 | The lining finishes at these planes |
| Reserve per left, right and head | 90 of lining plus 10 of joint | A cut of exactly 2,000 would lose 200 of clear width |
| Rough opening | X = 1,300 to 3,500 and Z = 0 to 2,500 | 2,200 × 2,500 before lining |
| Right return | 1,400 along +Y from X = 4,800 | Continue the same course grid over the turn |
| Threshold and apron | Top 0, exterior −18, toe −12 at Y = −120 | The sill drops 12 and retains 6 of thickness at its nose |
| Header outlets | X = 1,490 or 3,310 at Y = −84, Z = 2,486 | Only the left source is active in the rendered state |

**Work the geometry from the inside out.** Lock the passage in `tools/example/geometry.json`. Subtract the two reserves from the wall on the outside of that passage. Keep the threshold below the route. Continue the existing alternating bond across a single unfolded length of 6,200 mm. Use four patches for west pier, head, east pier and return. Identify stock before clipping. A unit cut by a patch boundary can appear in both files and still have one identity.

**Retain physical depth.** The brick generator evaluates the master at two samples per mm, transfers an intermediate two-mm height grid and builds the offline geometry at four-mm pitch. Fine response maps for masonry use one-mm pitch. The steel fields use half-mm pitch. Limit the broad relief at the bearing strip to seat the closure. Keep the rough body of the unit outside the strip. The original mandatory chip at `r015c004` survives. Color and small-scale weather outside reserved zones are evaluated separately. They are not used to certify depth.

**Turn the corner.** Keep the shared station order from floor to top. Match the boundary displacements, then construct the world positions using both face directions so a pushed-out corner has a single locus. Check in the reopened mesh. The two head contacts have 226 samples each. The right return has 851. A zero positional discrepancy says nothing about tangent handedness, lightmap continuity, filtering or how a mip seam looks in motion. Review those separately.

**Express the join in section.** At a jamb the lining spans 90 mm outwards from the passage. The first 12 mm of depth in the adjacent 10 mm joint carries the visible closure, followed by 20 mm of backing. Separate packers sit only at selected heights and a rear seal closes the far face. The guard at the foot stands farther out than the steel above it. For the pilot the low washer therefore bears at Y = −17, while the higher washers bear at −13. Reusing a fixed Y for all eight would detach or bury hardware.

**Stress the fit independently.** Let gap equal cut reserve minus lining width plus signed placement offset. In this synthetic exercise the cut varies by ±1.75, the lining by ±0.75 and the placement by ±1.25 mm. Eight endpoint combinations evaluated for both side signs give 16 trials. The resulting gap spans 6.25 to 13.75 mm against a proposed 6 to 14 mm interval. The remaining margin is 0.25 mm at each end. Increase placement allowance beyond 1.5 mm and the model fails. A real project needs its own basis. This endpoint test is sufficient for the linear expression only.

## 04 · Separate material, location and history

| Owning stage | Owns | May depend on | Must survive |
|---|---|---|---|
| 01 | Evidence, uncertainty, allowed use, independent origins | Named questions | Revision or rights withdrawal |
| 02 | Reusable edge, pore, chip, substrate and deposit primitives | Qualified measurements and exclusions | Change in host placement |
| 03 and 03.1 | Stock identity, local mass, course profile and broad relief | Primitive IDs, local scale and protected zones | Clay inspection and grazing light |
| 03.2 | Coating order, response, micro-normal and roughness | Surface state and material ownership | Relighting, filtering and receiver readback |
| 03.4 | Cuts, seats, attachments, contact limits and possible receiving surfaces | Clear prism, stock profiles and installed transforms | Independent opening and contact tests |
| 03.3 | Event order, travel, transfer, persistence and removal | Actual installed hosts and available routes | Source-off, intervention and second-site tests |

The numbers name chapters. They do not force a serial build. For instance the installed sill must exist before the final water landing can be approved. Site history can supply reusable transport code while the joint is prototyped. Final history evidence must use the accepted geometry.

**Counterfactual test.** For projection P, the nominal slope has Z = 12Y/P over −P ≤ Y ≤ 0. At Y = −84 the first receiving material changes at P = 84. The lab assigns an exact edge hit to the sill. In production, inspect a band on both sides of the edge for sensitivity.

| Single edit | First hit at the bare surface | Downstream response |
|---|---|---|
| P = 120 | Steel at Z = −8.4 | Transfer at the nose Y = −120 to the lower apron |
| P = 60 | Apron at Z = −18 | No sill contact from this outlet |
| P = 220 | Steel at about Z = −4.58 | Apron contact moves out to Y = −220 |
| Switch left to right | Steel at X = 3,310 | Retire the old active source and follow the new one |
| Seal both | No active drop | Remove current flow. Historical staining needs a separate persistence decision |

The delivered model includes a small contact bead above the left landing. A ray through the reopened visible scene hits that bead at about −8.11 mm. The analytic result for bare steel underneath is −8.4 mm. The difference is part of the art treatment. The right-hand test ray hits the bare sill. Only the nominal assembly is rendered. The route study does not simulate a fluid or reconstruct a historic leak.

## 05 · Direct DOT and up to six workers

Run the graph from a clean state. It has 310 pilot jobs, 915 distinct checkpoint definitions and 3,355 applications. This chapter contributes 22 jobs and 132 cards. The 64 open reference questions include eight for this interface. The supplied examples contain zero approvals. The graph is an offline scheduler. Connecting a model, code repository, lock service, reviewer identity system and game build farm remains external.

| Lane | At this gate | Allowed output scope | Must hand off |
|---|---|---|---|
| A | Freeze passage, author probes, run engine receiver | Baseline queries and separate cooked captures | Intended answers before B and C revise geometry |
| B | Manufacture cut units, lining, fasteners and sill | One component revision per assignment | Local axes, fit surfaces and profiles |
| C | Define cuts, turn, plinth, header and routes | Installation records and transforms | Boundary pairs, bearing and routing decisions |
| D | Close the joint and place services | Layer stack, attachments, eligibility masks | Which changes follow an attachment and which persist |
| E | Collect evidence, sweep tolerances, merge, reopen | Catalog, isolated build and measurements | Clean process results bound to the artifact |
| F | Challenge the brief, inspect, release for a use, test transfer | Challenge specimens and review record | Failure localization, decision, limits and rollback |

DOT owns dispatch, source reservations, input revisions and merges. One actor may work on only one card at a time. A lane label cannot prove independence. Assign a different person or worker to review each submission, and obtain explicit human decisions at brief, datum, inspection, decision, receiver and reuse. F cannot approve its own work. Limit simultaneous writers to disjoint outputs. Do not keep six workers busy by guessing prerequisites.

### Worked dispatch

After `gate.j_seat` and its predecessors have real receipts, B may get one of fastening or floor, while D can close the perimeter if rubber and polymer are ready. C may own the head if still pending. E waits for all tolerance inputs. A worker who needs to change the hole must return the obstruction to A and C. A merge-time scale adjustment would invalidate the evidence.

> **Example instruction to worker B · 03.4/floor/02**  
> Use only the pinned opening, approved seat and preceding grade schedule. Work in Y,Z millimetres at the left edge of the clear passage. Return a closed cross-section with the shoulder, toe, lower front and lower rear in winding order. Identify projection, toe elevation and positive minimum thickness. Attach one deliberately inverted profile as a separate reject. Do not alter the lining, add weather, generate the complete scene or approve the joint. If grade is missing, return the missing datum and stop this card.

For the fixture, the four vertices are (0, 0), (−120, −12), (−120, −18) and (0, −18). The next worker extrudes the profile across the passage. The review retrieves the measurement from the saved mesh. These values belong to this fixture only.

### How to merge and reopen

1. Pin the graybox, source observations, scale, generator code, stock presets, graph, budgets and renderer version. Hold any card whose inputs changed.
2. Merge components in world coordinates using their local frames. Record unsolved contacts. Keep attachment ancestry and collision proxies separate.
3. View the whole gate, then the washer, base, underside of the head and return in paired clay and finished views. Remove the covering layer in a test copy for a hidden contact. Check the additional rear camera in the Blender scene.
4. Open the saved assembly in a new process. Expose hidden proxies to inspect their evaluated world bounds, then hide them before tracing visible meshes. If the proxy participates in a visual test it can hide a hole.
5. Independently review the artifacts and negative controls. A provisional joint decision feeds K05 and the site host inventory. Routing feeds the site water step. The actual engine receiver waits for the site cook, and the site play review waits for the receiver. Transfer waits for the receiver and S05. S06 waits for transfer.
6. On a failure, revise the earliest wrong input and keep the bad copy. Reissue only affected packets against new pins. Invalidate descendants when the accepted interface changes. Carry explicit limitations to the next kit review.

## 06 · What this build actually demonstrated

| Test | Local result | What it does not establish |
|---|---|---|
| Reopened geometry | 51 named rectangular parts, eight washer locations and 30 packed maps. The four masonry patches contain 809 distinct stock addresses. | Component count is neither a unique brick count in the scene hierarchy nor a runtime budget |
| Contact | Four under-jamb probes hit the intended bases. Nine screw heads read 0.5 mm below the threshold. Nine centerline samples check apron, slope and floor. | Exhaustive solid intersection, lifetime behavior or constructability |
| Edge agreement | 1,303 paired boundary vertices across three joins. Maximum positional difference 0 mm at recorded precision | A watertight shell, tangent continuity or pixel-perfect appearance at every distance |
| Portal | 11 horizontal positions × 8 elevations × 3 directions × 2 travel senses. Of 528 segments, 252 were clear and 276 blocked. All matched the intended classification. | Swept shapes, identical impact depth, full-room visibility, replication or player readability |
| Route and fit | Five section controls and 16 signed fit trials | Fluid simulation, movement or a real construction tolerance |
| Review media | Five matched pairs from one Blender scene. Lab controls exercised with a scripted DOM stand-in. | A tested browser layout, an engine capture or multiplayer approval |

The finite rays run between Y = −60 and 280 mm. This tests the narrow region of the portal. It intentionally excludes most of the room and the outer end of the projecting sill. The 978,409 source mesh polygons include the surrounding study set and hidden proxies. No runtime cost can be inferred from that number.

**Defects kept as tests.** The original grade change exposed daylight under the feet. A continuous base now closes the 18 mm step under each side. The first threshold screw heads shared the top plane. The final version cuts separate pockets and sinks all nine. Both corrections have their own reopened checks. The review also caught a measurement problem when hidden proxies were evaluated without making them available to the dependency graph. The reader now switches their visibility explicitly.

**Remaining simplifications.** The open lining has no moving leaf. Its core is simplified. Some hardware, services, backing and hidden attachment details are represented only to the extent visible in this study. The context objects establish scale and lighting. They are outside the joint approval. The stock textures and generated chips are illustrative. No claims about construction compliance, finished game quality, engine performance or a 20-player match follow from this example.

## 07 · Carry the checks to other assets

| Failure pattern | Earliest owner | Repeat on the next family |
|---|---|---|
| JOIN-CLEAR · trim steals clearance | A sets a fixed datum before C cuts | Compare window sightlines, rail gaps, ladder access and vent openings |
| JOIN-BASE · object floats or a cap is proud | C owns bearing, B owns recesses | Probe a railing foot, cabinet base, stair nosing and equipment mounts |
| JOIN-EDGE · one corner separates | B and C share a boundary schedule | Match curb returns, coping, sheet folds, stair landings and interior corners |
| JOIN-STACK · two layers cannot fit together | D defines the stack, E varies independent terms | Sweep door gaskets, pipe collars, expansion covers and flange washers |
| JOIN-DRAIN · old wetness follows nothing | C determines intercepts, site history owns persistence | Shorten a canopy or disconnect a gutter and recompute reachable surfaces |
| JOIN-PORT · mounting changes leave orphan details | D owns children and persistence | Remove a conduit, plate, service box or sign and inspect the support |

The six rules are registered against the relevant gate tasks in `regressions.json`. When introducing a new assembly, bind the applicable rules to its new job IDs and create its own measured limits. These gate-specific tests do not automatically validate an unrelated mesh. Never make a hole, weld, crack, fastening or stain compulsory across all assets. A supported absence is valid work.

**Proposed next exercise · 03.5.** Fit a second bay with the return on the other side and a different wall depth. Alter one variable at a time. Reuse the profile definitions, rebuild the affected cuts and keep markings legible. Rerun placement, local shadows, both movement approaches and trace parity in the target build. Keep the original gate byte-stable throughout the second build. Do not issue kit-wide approval from this single scene.
