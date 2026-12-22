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

## 08 · What stage 01 must supply

| Catalog ID | Decision | Minimum origins | Evidence to collect |
|---|---|---|---|
| JOIN.SECTION | Which surfaces bound the clear and rough openings? | 2 | Pair a dimensioned section and independent reverse face. Record floor, return depth and both frames. |
| JOIN.BOND | Which courses stop or turn at the opening? | 1 | Pair even and odd course ends. Identify cuts and the rear termination of mortar. |
| JOIN.TURN | How does the bond and exposed edge continue around the corner? | 1 | Register both elevations with a shared vertical landmark and the direction of the turn. |
| JOIN.FOOT | How are the frame feet and threshold seated? | 1 | Show the base, apron, floor datum and witness under the jamb. |
| JOIN.SEAL | What closes the perimeter gap? | 1 | Identify flexible closure, backing, finish and any deliberate void in section. |
| JOIN.STUD | What physically supports a visible head or washer? | 1 | Identify host plane, bearing radius and supported fixing type. |
| JOIN.DRAIN | Where do the outlet, sill and apron meet? | 2 | Match a vertical section and a separate wet or dry control. Locate the first intercept. |
| JOIN.SERVICE | Which brackets, welds and penetrations actually belong? | 1 | Document the attachment method and either a through route or surface-only endpoint. |

## 09 · The 132 work cards

Use the ID of the prerequisite row to locate its files. Each line in the table is one dispatch. Work left to right within the row and top to bottom within the table. Advance only after the evidence is returned. The stage list is a directory. Only the resolved dependency list determines when a stage may start.

### 01 · Collect matching section evidence

**gate.j_survey** · Lane E · Independent review

Requires F05, F06, K01.

**Files**  index · witnesses · rights

**Challenge**  A front photograph is the only evidence for a hidden return.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/survey/01` | Identify the system | Choose an existing-wall lining, built-in frame or other explicit construction family. Separate incomparable examples. | Family and exclusion note |
| `03.4/survey/02` | Locate the landmarks | Give the head, both jambs, threshold, exposed corner and reverse face persistent IDs. | Annotated location key |
| `03.4/survey/03` | Pair the faces | Register a front view against a side or rear view using three visible landmarks. Preserve unknown depth. | Registration residual |
| `03.4/survey/04` | Recover a section | Trace only visible or dimensioned edges. Distinguish solid material, folds, air, backing and a cut surface. | Section with unknowns |
| `03.4/survey/05` | Reserve a challenge | Set aside a dry opening or a second variant from an independent origin for the transfer test. | Holdout identity |
| `03.4/survey/06` | Check permissible use | Record revision, author, allowed operations and provenance for each observation. Keep technical examples separate. | Rights and scope |

### 02 · Qualify the proposed construction

**gate.j_brief** · Lane F · Human approval and independent review

Requires gate.j_survey.

**Files**  review · alternatives · exclusions

**Challenge**  A rendered game sample is cited as measured hardware.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/brief/01` | Review origin | Resolve every crop to its source. Exclude uncalibrated perspective dimensions from measured claims. | Origin table |
| `03.4/brief/02` | Review scale | Locate the physical scale or stated dimension, uncertainty and orientation for each section. | Scale ledger |
| `03.4/brief/03` | Check compatibility | Compare opening type, substrate, fixing method, finish and installation assumptions across views. | Compatibility matrix |
| `03.4/brief/04` | Run the alternative | Explain how the same front view could arise from a different unseen joint and locate decisive evidence. | Competing interpretation |
| `03.4/brief/05` | Declare the fiction | Separate art-directed adjustments, construction analogues and gameplay dimensions. Resolve conflicting claims. | Design differences |
| `03.4/brief/06` | Release the narrow scope | Identify applicable faces, allowed modifications and features that must remain unbuilt pending evidence. | Signed scope |

### 03 · Freeze the clear opening and origin

**gate.j_datum** · Lane A · Human approval and independent review

Requires gate.j_brief, P01.

**Files**  datum · proxy · routes

**Challenge**  A trim operation quietly steals part of the route.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/datum/01` | Freeze axes | Bind one origin, positive up, outward direction, unit convention and pivot to the approved bay. | Frame matrix |
| `03.4/datum/02` | Measure the passage | Sample left, right and underside at both wall planes and retain the smallest free rectangle. | Opening gauge |
| `03.4/datum/03` | Freeze the surfaces | Record floor datum, reveal depth and the first permissible change outside the clear prism. | Datum section |
| `03.4/datum/04` | Separate visual limits | Name protected presentation zones, permitted construction pieces and hard traversal exclusions separately. | Exclusion masks |
| `03.4/datum/05` | Record the query plan | Specify entry and exit segments, capsule, camera and trace responses with build and route IDs. | Query manifest |
| `03.4/datum/06` | Inject a violation | Move one jamb inward by a known amount. Require detection before making details. | Bad opening |

### 04 · Derive a masonry cut from the frame

**gate.j_cut** · Lane C · Independent review

Requires gate.j_datum.

**Files**  cut · reserve · altered

**Challenge**  A nominal-size hole is used both for the frame and for clear passage.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/cut/01` | Select the side section | Give the lining its own width and installation gap. Record which side of the datum owns each. | Signed dimension chain |
| `03.4/cut/02` | Solve horizontal cuts | Subtract the complete left stack and add the complete right stack to the fixed clear edges. | Two cut planes |
| `03.4/cut/03` | Solve the head | Add the head stack above the protected height. Account for the floor reference exactly once. | Underside check |
| `03.4/cut/04` | Bind the cutter | Limit the removal to the receiving wall. Preserve adjacent returns, rear supports and unrelated elements. | Target list |
| `03.4/cut/05` | Compare the master | Overlay original and new sections. The difference must be attributable to the approved frame stack. | Difference volume |
| `03.4/cut/06` | Reject compensation | Attempt a wider section in the same hole. Hold the revision if the stated gap is consumed. | Failed fit |

### 05 · Terminate masonry and bed joints

**gate.j_bond** · Lane B · Independent review

Requires gate.j_cut, brick.decision.

**Files**  units · residues · section

**Challenge**  Half units become thin floating faces after cutting.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/bond/01` | Project the courses | Reconstruct row elevations and lap from the versioned existing bond. Keep original addresses. | Course lines |
| `03.4/bond/02` | Classify each cell | Tag unchanged, shortened, removed, new or wrapping units. Preserve the old parent when a cell splits. | Cell delta |
| `03.4/bond/03` | Check closure dimensions | Measure remaining face and return at each saw cut. Flag implausibly thin remnants for an authored closer. | Minimum remnant |
| `03.4/bond/04` | Finish the bed | Carry the joint to its actual stop and close the gap behind chipped arrises. | Transverse section |
| `03.4/bond/05` | Rebind local damage | Reject a chip whose support was removed. Retain unaffected anchors and prohibit new wear in quiet zones. | Pin comparison |
| `03.4/bond/06` | Relight the reveal | Remove the finish and move a grazing key across the cut. Inspect the lower and upper arrises separately. | Clay pair |

### 06 · Fold a continuous 90 degree return

**gate.j_turn** · Lane C · Independent review

Requires gate.j_bond, K03.

**Files**  edge · basis · reverse

**Challenge**  A flat texture wraps round two separated meshes.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/turn/01` | Assign the corner owner | Select the long face, short face and corner unit for even and odd courses. | Alternating corner schedule |
| `03.4/turn/02` | Set the frame | Transform the developed axis onto the receiving plane. Confirm perpendicular directions and outward normals. | Two oriented frames |
| `03.4/turn/03` | Share boundary depth | Give every matching sample one source and carry it to the other side in world space. | Paired vertex list |
| `03.4/turn/04` | Test registration | Compare bed elevation, material phase, bevel and tangent handedness under raking light. | Profiles and close view |
| `03.4/turn/05` | Reverse the assembly | Build the opposite turn from local inputs. Check winding, flow direction, lettering and support offsets. | Opposite-hand control |
| `03.4/turn/06` | Open the seam | Offset one boundary vertex. Require the world-space pairing test to localize the break. | Measured negative |

### 07 · Build the lining from sections

**gate.j_frame** · Lane B · Independent review

Requires gate.j_cut, metal.decision.

**Files**  profile · returns · split

**Challenge**  A single flat plate stands in for a deep reveal.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/frame/01` | Trace the visible shape | Choose outer face, reveal, folded edge and rear termination from the scoped reference. | Closed profile |
| `03.4/frame/02` | Give thickness an owner | Mark solid gameplay proxy, shell, relief and hidden simplifications on separate layers. | Construction legend |
| `03.4/frame/03` | Sweep a side | Extrude one signed jamb profile without changing the innermost clear edge. | Left member |
| `03.4/frame/04` | Build the partner | Reconstruct the far hand from its own section and preserve handed details. Verify positive transform determinant. | Right member |
| `03.4/frame/05` | Close the header | Define which cut owns each top corner. Terminate the jambs and avoid coincident overlapping faces. | Head cut |
| `03.4/frame/06` | Inspect reflected edges | Rotate a long light across the returns. Test an inverted bevel and a doubled normal seam. | Highlight pair |

### 08 · Seat the frame and close its foot

**gate.j_seat** · Lane C · Independent review

Requires gate.j_frame, gate.j_bond, concrete.decision.

**Files**  bearing · support · gap

**Challenge**  The view shows daylight under the jamb.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/seat/01` | Locate grade | Reconcile interior and exterior finished surfaces with the floor origin and actual sill level. | Two grade planes |
| `03.4/seat/02` | Create the support | Build an explicit piece between the existing grade and the bottom of each jamb. Name its bearing surface. | Support solid |
| `03.4/seat/03` | Place packing | Seat each local spacer between eligible faces. Match the fixing height and avoid the sealing volume. | Shim stations |
| `03.4/seat/04` | Close the back | Inspect the reverse foot, wall return and underside from below the standing eye line. | Reverse section |
| `03.4/seat/05` | Probe the opening base | Trace just above exterior grade through both feet and compare against a missing-support control. | Four hit records |
| `03.4/seat/06` | Check movement authority | Report visible slopes or transitions absent from the current collision definition to gameplay. | Mismatch ledger |

### 09 · Make gap, backing and flexible closure

**gate.j_seal** · Lane D · Independent review

Requires gate.j_seat, rubber.decision, polymer.decision.

**Files**  layers · cutaway · response

**Challenge**  The same dark line is painted on every mesh edge.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/seal/01` | Name both substrates | Bind the two receiving faces and trace the actual gap along the installation. | Gap samples |
| `03.4/seal/02` | Separate backing | Create the rear backing extent and preserve the designed air space. Keep it behind the visible face. | Depth intervals |
| `03.4/seal/03` | Place the bead | Resolve width, termination, front recession and edge shape. Do not cover outlets or bridge voids. | Bead profile |
| `03.4/seal/04` | Resolve three-way corners | Name the owner at head-to-jamb transitions and stop the second strip on the first. | Closed corner |
| `03.4/seal/05` | Test optical separation | Check the rubber stop, bead, backing and exposed steel under two keys and a neutral override. | Lobe witness |
| `03.4/seal/06` | Remove the closure | Expose the underlying section. Verify there is an intended interface to receive the bead. | Open control |

### 10 · Make one complete fastening stack

**gate.j_fasten** · Lane B · Independent review

Requires gate.j_seat.

**Files**  fixings · axis · removed

**Challenge**  A floating washer casts a plausible shadow.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/fasten/01` | Define a host socket | Record host ID, local point, outward unit normal and seat radius. | Anchor frame |
| `03.4/fasten/02` | Fit the contact disk | Test full bearing area against face margins and nearby edges before copying anything. | Minimum inset |
| `03.4/fasten/03` | Place the washer | Seat its rear plane against the actual painted face or thicker protective plate. | Signed contact |
| `03.4/fasten/04` | Fit head and recess | Build head flats, profile and visible recess in the local frame. Mark hidden shaft simplification. | Cut and oblique view |
| `03.4/fasten/05` | Resolve localized wear | Drive rubbed paint, exposed substrate and possible oxide from the supported contact. Preserve unaffected finish. | Per-fixing masks |
| `03.4/fasten/06` | Change one socket | Move one position or delete its host. Verify washer, head and local changes move or retire together. | Child delta |

### 11 · Construct flashing, outlets and ends

**gate.j_header** · Lane C · Independent review

Requires gate.j_frame.

**Files**  profile · ports · end_test

**Challenge**  A projection hides a gap while discharging through a wall.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/header/01` | Find the collecting face | Name the wall boundary, visible lip, attachment line and top of the clear prism. | Head section |
| `03.4/header/02` | Form the fold | Build the projecting bed and its downturned edge. Inspect reflected highlights and thickness from below. | Fold profile |
| `03.4/header/03` | Resolve both ends | Place end stops or authored terminations. Inspect the corner from the rear and below. | End sections |
| `03.4/header/04` | Place the two ports | Give outlet mouths independent origins, active states and axes. Retain sealed alternatives. | Port list |
| `03.4/header/05` | Test attachment | Verify the visible assembly sits on a named support. Flag hidden fixings simplified by the render model. | Support evidence |
| `03.4/header/06` | Block the active mouth | Close the source and require the dependent transfer to disappear without moving the frame. | Sealed control |

### 12 · Build the threshold and projecting sill

**gate.j_floor** · Lane B · Independent review

Requires gate.j_seat.

**Files**  wedge · slopes · stations

**Challenge**  Tread detail creates a visible lip inside the aperture.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/floor/01` | Set both datums | Locate interior grade, exterior grade and the threshold top. Preserve the approved passage. | Grade schedule |
| `03.4/floor/02` | Define projection | Choose nose distance and toe elevation independently. Keep positive thickness at the thin end. | Closed cross-section |
| `03.4/floor/03` | Form the solid | Extrude to both clear jamb edges. Check normals, end closures and intersections with the apron. | Wedge solid |
| `03.4/floor/04` | Place surface details | Seat protective tread strips and screw heads. Classify modeled details and cosmetic marks separately. | Local profile |
| `03.4/floor/05` | Read the grade | Probe the tread, toe, receiving apron and flush transition along one measured track. | Profile samples |
| `03.4/floor/06` | Invert the slope | Raise the toe above the shoulder. Require the direction and clearance tests to reject it. | Bad profile |

### 13 · Resolve welded pieces and penetrations

**gate.j_utility** · Lane D · Independent review

Requires gate.j_frame, gate.j_seal.

**Files**  attachments · masks · exceptions

**Challenge**  Conduits end in midair and bright welds surround removable parts.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/utility/01` | Classify the join | Choose welded, clamped, bolted, gasketed or a permitted blank. State what can move. | Joining method |
| `03.4/utility/02` | Prove actual contact | Fit the pipe, flange or bracket to the local support and check separation behind its visible face. | Section witness |
| `03.4/utility/03` | Prepare a penetration | Where the design calls for a through-hole, assign a cutter and backing. Otherwise prove the surface-only mount. | Through or surface record |
| `03.4/utility/04` | Place the seam | Restrict any weld to eligible edges. Describe start, stop and roughness variation with a no-weld control. | Seam path |
| `03.4/utility/05` | Check connected endpoints | Identify each visible run, terminal, service loop or documented off-frame continuation. | Endpoint audit |
| `03.4/utility/06` | Test removal | Remove the utility and identify what persists on its support. Keep quiet zones unchanged. | Removal comparison |

### 14 · Stress independent tolerance limits

**gate.j_tolerance** · Lane E · Independent review

Requires gate.j_seat, gate.j_seal, gate.j_fasten, gate.j_floor, gate.j_header.

**Files**  envelope · sweep · reject

**Challenge**  All parts fit only when every error cancels.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/tolerance/01` | Name the independent terms | Separate cut error, lining width and placement offset. Do not derive all three from the same final mesh. | Tolerance model |
| `03.4/tolerance/02` | Predeclare the bounds | Choose a minimum and maximum acceptable gap from the approved project decision. | Gap envelope |
| `03.4/tolerance/03` | Calculate worst cases | Enumerate signed endpoints for the independent linear terms and both sides. | Corner values |
| `03.4/tolerance/04` | Separate nonlinear effects | Test warp, rotation or curved contact with direct samples. Do not infer these cases from a linear sum. | Nonlinear scope |
| `03.4/tolerance/05` | Fail a limit | Enlarge only one error allowance until a bound is violated. Record which side fails first. | Boundary control |
| `03.4/tolerance/06` | Return the correction | Assign the issue to the cut, profile or assembly owner. Do not resize the clear rectangle. | Owner and rerun |

### 15 · Test first contact and discharge

**gate.j_route** · Lane C · Independent review

Requires gate.j_floor, gate.j_header.

**Files**  paths · receivers · ablation

**Challenge**  Water is painted on the same surface after its donor moves.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/route/01` | Resolve incoming direction | Use the actual outlet position, nominated gravity and active state. Record the coordinate convention. | Source ray |
| `03.4/route/02` | Trace the first receiver | Intersect eligible upper faces, including thin cover layers. Preserve a miss as a separate outcome. | First hit |
| `03.4/route/03` | Follow the surface | Trace the outgoing route to its edge, name the receiving substrate and record discontinuities. | Drop and landing |
| `03.4/route/04` | Move the projection | Shorten the sill past the path and test a longer variant. Recompute the first receiver and next exit. | Short and long controls |
| `03.4/route/05` | Switch the outlet | Disable A and enable B. Confirm the first landing moves to the opposite side. | Swapped landing |
| `03.4/route/06` | Feed history | Give 03.3 the emitter, receiver IDs, exclusions, footprint and the sealed state. Preserve earlier episodes independently. | Port handoff |

### 16 · Merge independently owned parts

**gate.j_assemble** · Lane E · Independent review

Requires gate.j_turn, gate.j_tolerance, gate.j_route, gate.j_utility, K02, K04.

**Files**  model · ledger · hashes

**Challenge**  A final transform compensates for inconsistent units.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/assemble/01` | Lock the inputs | Record one version per source. Reject unreviewed substitutions or a changed world basis. | Assembly manifest |
| `03.4/assemble/02` | Place in order | Load support, cutter, liner, backing, closure, attachments, threshold and presentation in dependency order. | Placement record |
| `03.4/assemble/03` | Test interference | Separate shared boundaries, intentional embeddings and forbidden intersections by contact pair. | Fit report |
| `03.4/assemble/04` | Conserve identity | Compare retained physical IDs, local anchors and all explicitly suppressed changes. | Unchanged list |
| `03.4/assemble/05` | Rebuild twice | Reorder independent work and compare stable geometry and child addresses after a clean rebuild. | Determinism test |
| `03.4/assemble/06` | Package distinct layers | Keep visual objects, cutter definitions, sockets, history ports and gameplay proxies recoverable separately. | Output map |

### 17 · Review the physical junction

**gate.j_inspect** · Lane F · Human approval and independent review

Requires gate.j_assemble.

**Files**  clay · finished · failure

**Challenge**  Contact shadows make a detached piece look seated.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/inspect/01` | Register two states | Use the identical camera and key for neutral geometry and completed materials. Disable baked contact from the neutral state. | Registered pair |
| `03.4/inspect/02` | Inspect the jamb | Check the fixing silhouette, seal and mortar head-on and from the reverse side. | Jamb evidence |
| `03.4/inspect/03` | Inspect the threshold | Place a camera near grade. Look under the protective foot and across the sill nose. | Toe evidence |
| `03.4/inspect/04` | Inspect the return | Follow the contact line through a course break and a crossing unit. Rotate the key to check depth. | Corner evidence |
| `03.4/inspect/05` | Inspect the crown | Look up along the underside, verify the port and check that the cap terminates deliberately. | Crown evidence |
| `03.4/inspect/06` | Review a known failure | Randomize a failed plate among candidates. Reject it and name the responsible source before release. | Blind verdict |

### 18 · Protect the portal query envelope

**gate.j_query** · Lane A · Independent review

Requires gate.j_assemble.

**Files**  rays · shapes · difference

**Challenge**  A visually wider hole conceals a blocking collision box.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/query/01` | Extract the reference | Read the approved collision slabs independently from the generated trim. | Baseline |
| `03.4/query/02` | Freeze a segment set | Pick near-edge positions, interior points, head clearances and approach slopes before reading the result. | Signed query set |
| `03.4/query/03` | Shoot both ways | Run the same finite segments in both directions and record first hit or miss. Bound the comparison to the junction. | Paired hits |
| `03.4/query/04` | Compare envelopes | Separate a change in blocked status from a shift of first-hit distance. Keep both observations. | Classification and distances |
| `03.4/query/05` | Challenge a false opening | Remove a support from a test copy and demand the planned witness hits the defect. | Negative result |
| `03.4/query/06` | Specify traversal | Register poses, capsule dimensions, camera, movement speed and step behaviour for cooked tests. | Engine case list |

### 19 · Read back an independent build

**gate.j_reopen** · Lane E · Independent review

Requires gate.j_inspect, gate.j_query.

**Files**  readback · source · opened

**Challenge**  The source is correct but the saved object has a different pivot.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/reopen/01` | Save the real artifact | Pin the delivered file, its construction manifest and material inventory. | Artifact digests |
| `03.4/reopen/02` | Start a clean reader | Use a new process. Evaluate modifiers, parents and object transforms. Include hidden proxies for measurement. | Readback environment |
| `03.4/reopen/03` | Read the meshes | Measure actual world-space bounds, seam pairs, washer seating and support probes. | Mesh records |
| `03.4/reopen/04` | Exclude proxy geometry | Hide the query proxies during visual traces. Confirm the visible assembly alone gives the reported results. | Visibility manifest |
| `03.4/reopen/05` | Test the inverse error | Read a proxy in local space and demand the resulting transform error is caught. | Failure record |
| `03.4/reopen/06` | Bind the output | Link measurements to the exact artifact, renderer, units and revision used. | Reopen report |

### 20 · Release a specific joint to the kit

**gate.j_decision** · Lane F · Human approval and independent review

Requires gate.j_reopen.

**Files**  review · limits · rollback

**Challenge**  A photogenic front view releases an untested family.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/decision/01` | Check every interface | Cross-reference contact claims with sections, source changes and actual measurement files. | Coverage table |
| `03.4/decision/02` | Review unknowns | Retain simplified backs, hidden hardware and unresolved material choices explicitly. | Exception list |
| `03.4/decision/03` | Set permitted use | Limit approval to the tested hand, receiver, opening, camera range and material set. | Use statement |
| `03.4/decision/04` | Define the next consumer | Bind the modular fit review and environmental history intake to the proposed assembly revision. | Downstream IDs |
| `03.4/decision/05` | Record a rollback | Name a previous stable kit revision, the assets to remove and tests to run when rolling back. | Rollback procedure |
| `03.4/decision/06` | Request a human verdict | Present the holds, negative controls and matching close-ups to a separate owner. | Signed disposition |

### 21 · Verify the cooked game encounter

**gate.j_receiver** · Lane A · Human approval and independent review

Requires gate.j_decision, site.h_cook.

**Files**  runtime · cases · capture

**Challenge**  The render works while movement catches on a cosmetic rib.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/receiver/01` | Load the intended build | Reopen a cooked build and verify actual scales, collision responses and material bindings. | Build manifest |
| `03.4/receiver/02` | Run the capsule | Traverse both ways at walk, crouch and sprint. Compare contact timings and step height against the baseline. | Movement comparisons |
| `03.4/receiver/03` | Run the camera | Test intended eye heights and peeks from both sides. Include first-person equipment clearance. | Pose evidence |
| `03.4/receiver/04` | Run the traces | Compare movement collision, game trace responses and visible portal edges using the actual configured channels. | Query receipts |
| `03.4/receiver/05` | Check load and clients | Measure the target quality tier on both entry routes and compare the authoritative and client results. | Performance and parity |
| `03.4/receiver/06` | Fail a cooked override | Change one collision response in an isolated copy and verify the comparison catches it. | Regression capture |

### 22 · Transfer one junction to a second site

**gate.j_reuse** · Lane F · Human approval and independent review

Requires gate.j_receiver, S05.

**Files**  transfer · heldout · verdict

**Challenge**  Only the first hand and aperture work.

| Card | Operation | Instruction | Evidence |
|---|---|---|---|
| `03.4/reuse/01` | Choose a holdout | Use a second location with an independent reference and a different adjacent condition. | New site record |
| `03.4/reuse/02` | Flip the hand | Rebuild a left or right return from signed local frames. Preserve readable text and correct query orientation. | Mirrored trial |
| `03.4/reuse/03` | Change one dimension | Adjust the approved test opening or wall depth in the second fixture only. Regenerate the section. | Changed part set |
| `03.4/reuse/04` | Move the service | Re-anchor the outlet and recompute affected routing, contamination and support relationships. | Dependency change |
| `03.4/reuse/05` | Recheck the original | Compare the first site before and after the trial. Keep inherited IDs and first-site output identical. | Isolation witness |
| `03.4/reuse/06` | Decide transfer scope | Separate reusable sections from unique local corrections. Record follow-up defects for the next production branch. | Acceptance scope |

## 10 · Evidence contracts and reproducibility

### Read the package

Open the standalone viewer locally with JavaScript enabled. The two controls work on section calculations. Use the original PNG files in `junction/lab/plates` for close inspection. The packed Blender project is supplied separately as **Gate-03-Assembly.blend**. Place a working copy beside the extracted v5 folder to use the example command below. The archive contains the generators, plans, evidence and plates. No Blender installation is needed for the scheduler or the stored evidence checks.

Run these commands from the extracted v5 root in a clean Python environment. The full verification runs four suites in separate processes. `--inspect` describes a row without issuing an approval or bypassing dependencies.

```sh
python -m pip install -r requirements.txt
python verify.py
python junction/audit.py
python dot.py --inspect gate.j_floor
python dot.py --next
```

To measure the delivered scene again, use Blender 4.3.2 with its Python runtime. Leave the distributed snapshots intact. The second command compares the measured results to the model, verifies the scene digest in the report and prints whether the original bytes and original readback were reproduced. A rebuilt scene may have a new digest even when the contact checks still pass.

```sh
blender -b ../Gate-03-Assembly.blend -t 4 --python-exit-code 1 -P junction/lab/readback.py -- fresh-readback.json
python junction/recheck_scene.py ../Gate-03-Assembly.blend fresh-readback.json
```

### File contract

Use the project README for the general receipt schema, evidence directory, review roles and immutable input pins. `junction/forms` contains deliberately incomplete JSON shapes. The files in `junction/lab/data` are fixtures. Copying one does not create an accepted task. All 03.4 cards require a pass including an explicit absence test where appropriate.

| File label | Typed checks and review obligations |
|---|---|
| observation-extra | Add the eight fields to the normal stage 01 observation. Give distinct host and guest, distinct control and state, and an attribution of observed, specified, measured or documented_absence. Use the accepted kind and origin count from the catalog. Source rights remain separate. |
| datum | Match the bay, clear triplet, proxy depth interval, mm units, +Z up, −Y out and SHA-256 of the supplied graybox JSON. Enter project-approved nonnegative limits for contact, seam, trace distance, GPU time and resident memory before evaluation. |
| cut | L, R and H each contain lining width then reserved gap. The rough triplet gives left X, right X and head Z. The checker recomputes these and rejects invalid limits. |
| edge | Supply a NumPy NPZ archive of finite floating arrays. Use a and b of shape N × 3 in ordered world mm, stations of length N increasing, and axis_a and axis_b as unit 3-vectors. The expected turn is +X to +Y with cross product +Z. N must be at least three. Compare every position with seam_mm. This contract is for this hand. |
| fixings | A list with distinct IDs, named hosts, seat and back on a shared axis, radius and available margin. The checker requires at least two, fit within contact_mm and full radial support. Review completeness against the eight intended positions and the actual mesh. |
| envelope and sweep | Provide one record per L, R and H with nominal cut reserve, liner, gap, zero offset, limits and allowances. The validator checks the cut binding and recomputes trials, min and max. |
| paths | Include normal, short, long, swap and sealed. Each active entry gives source, first receiver, world hit, world foot and drop. Sealed must be empty. The checker tests receiver classes and selected changes. Independently check geometry and persistence. |
| clay and finished | Supply matched image files. A detectable change is tested. Matching camera, exposure, meaningful relief and a usable failure control require review. |
| rays | Use the ordered probes array in the fixture readback as the format. Each entry holds a, b and first. The last is null or a pair of object name and world hit. The checker tests endpoints, on-segment hits and expected clear or blocked classifications. |
| readback and source | Bind source and construction to the delivered file and the model submitted at assembly. Repeat the query probes and at least three edge errors. The separate fixture audit checks more fields, including support and recessed fasteners. |
| runtime | Match the site cook build and platform and hash the reopened source in artifact_sha256. Supply measured cost and trace limits, ten unique direction and mode combinations, parity results and capture identifiers. Independently inspect actual logs, traversal, configured collision and both clients. |

Other evidence slots are reviewed artifacts. The planner checks the files and hashes. It cannot establish that a claimed observation, screenshot, human decision or client measurement is authentic. Any unresolved control, changed host or missing receiving build stays on hold.

### Rebuild in a disposable working copy

The pressure on disk and memory is greatest during stock manufacture. Use a fresh work directory for every changed input. The stock tool caches intermediate source panels beside the data directory. The commands below reproduce the fixed nominal fixture. The scene reads the construction model and drain registration from `junction/lab/data`, while generated textures and depth enter from `work/data`. The reader expects the original panel shapes. A new layout requires new registration, probes and independent expected results.

```sh
python -B junction/model.py
python -B junction/lab/stock.py work/data
python -B junction/lab/coating.py work/data
blender -b --factory-startup -t 8 --python-exit-code 1 -P junction/lab/scene.py -- work/data renders 1680 48 save gate.lit jamb.lit toe.lit corner.lit head.lit gate.clay jamb.clay toe.clay corner.clay head.clay
blender -b renders/Gate-03-Assembly.blend -t 4 --python-exit-code 1 -P junction/lab/readback.py -- work/readback.json
python junction/recheck_scene.py renders/Gate-03-Assembly.blend work/readback.json
```

End the scene command after `save` to skip rendering. Keep the original plates and readback with their source. Publish a new set only after review. The original images used Cycles, 48 samples for the finished entrance, 30 for the finished details and 20 for clay. The entrance is 1,680 × 1,050. The four detail views are 1,360 × 850.

To regenerate the guides, forms and plans in a working copy, run the following in order. The last two commands rebuild the viewer and board from the reviewed plates at the original paths. Copy any newly reviewed plates there first. These commands also need ImageMagick 7, Bash and the DejaVu fonts.

```sh
python -B response/export.py
python -B history/export.py
python -B junction/export.py
python -B junction/view.py
bash junction/board.sh
```

Edit `junction/steps.txt` to revise the work cards. The integrated planner reads these definitions directly. Store actual external input revisions and toolchain digests in run state. Never edit a signed manifest to make a changed file appear current.
