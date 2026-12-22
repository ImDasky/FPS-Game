# 03.5 · Modular architectural kit manufacturing

**DOT production system v7 · Freight yard · Environment manufacturing for an original 10v10 infantry FPS**

The smallest useful kit asset is a mating edge. It tells the next piece where to start, which way to face, how much occupied depth to allow and who owns the visible join. Make that definition, a gauge and an intentionally bad fit before manufacturing another finished wall.

**Start with the evidence.** Open [Kit-Lab-035.html](Kit-Lab-035.html) locally. Choose *Split*, follow the dispatch window across the comparison, then switch to *Clay*. Inspect the return and the edge of the opening. Try the second depth with the angle both locked and unlocked. The slider compares fixed renders of two saved scenes. The layout diagram and ray controls run separate calculations.

**Decision.** Keep the shared grid and opening rules for the next prototype. Hold game release. The source kit was measured in Blender and an offline solver. The new production questions, human approvals, engine import and multiplayer tests remain open. Both scenes are original proposals for a fictional depot.

## 01 · Evidence from production practice

| Public source | Useful observation | Our translation into a DOT rule |
|---|---|---|
| [Joel Burgess, Skyrim’s Modular Approach to Level Design](https://www.gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design) | A compatible footprint helps pieces line up after turns. Loop, adjacent-space and stacking tests expose faults that a straight row hides. The usable space may occupy only part of the footprint. | Keep three measurements for every part. Record the nominal span, occupied volume including projections, and accessible volume. Reject a correction that rescales the last piece. |
| [Bethesda, Fallout 4’s Modular Level Design, GDC](https://www.gdcvault.com/play/1022930/-Fallout-4-s-Modular) | Level design and kit production iterate together. | A designer must build an exception during proof. A second placement is a separate acceptance event. |
| [Adrian Björkerud, Embark Studios, building tools for THE FINALS](https://www.sidefx.com/community/making-the-procedural-buildings-of-the-finals-using-houdini/) | Custom visible meshes, wall cuts and attachment sockets have separate jobs. Manual placement can coexist with procedural generation. | Keep the physical profile, void, query shape and local attachments independently addressable. Preserve local authored changes across placement. |
| [Epic, using shape grammar with PCG](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-shape-grammar-with-pcg-in-unreal-engine) | Module symbols and subdivision rules can control sequences. | Define a deliberately small legal language. Enumerate its combinations before letting a worker propose a new family. |
| [Game environment art with modular architecture, Entertainment Computing](https://www.sciencedirect.com/science/article/pii/S1875952121000732) | Early modular planning, standard measurements, variation and testing address both production cost and visual repetition. | Preserve intended cadence. Detect repeated incidental marks in aligned and anonymous crops. Keep the original control. |
| [Epic, simple and complex collision](https://dev.epicgames.com/documentation/en-us/unreal-engine/simple-versus-complex-collision-in-unreal-engine) | Primitive or convex shapes and triangle geometry can be used in different query paths. | Read back the intended representations separately. Run movement, visibility and shot channels on the actual packaged receiver. |

Those sources inform the process. The 200 mm grid, kit dimensions, worker roles, thresholds, scripts and approval gates below are project-specific proposals. No proprietary level, asset or production standard was copied. Research links cannot substitute for physical observations at stage 01.

## 02 · Manufacture the inputs to the kit

A generic instruction to build a warehouse forces one worker to decide typography, proportions, structure, materials, placement and playability at once. Give each first operation a consumer that can reject its result. The following records can be prepared before rendering.

| Input to manufacture | Required fields | First consumer and failure |
|---|---|---|
| Source observation | Origin, full view, crop, section, datum, uncertainty, use rights, second example | Brief reviewer rejects a second crop of the same photograph counted as independent evidence |
| Span gauge | Integer grid, minimum span, end plane, story height, horizontal and vertical step | Layout solver rejects a 10 mm remainder |
| Empty footprint | Corner points, interior and exterior, wall depth, occupied oversail, free volume | Neighbor test rejects a pipe intersecting the next bay |
| Mating frame | Origin, unit tangent U, inward V, up Z, intended hand, axis conversion | Placement rejects a negative determinant even if the silhouette survives |
| Course key | Bed number, offset, unit pitch, thickness, start phase, clipping policy | Bond builder rejects an unmatched half-unit on an exposed turn |
| Closure strip | Inside stop, support, seal and amount of relief that tapers at the bearing | Clay inspection rejects a daylight slit behind the trim |
| Cutting profile | Clear rectangle, left/right/top reserves, bottom reserve, depth, excluded volume | Frame builder rejects using the rough opening as player clearance |
| Infill definition | Frame side, sill position, pane count, gasket, finish, optical and collision states | Reviewer rejects a backed decorative pane being treated as a view into the room |
| Corner pair | Adjacent faces, trimmed backing, paired world stations and crossing unit IDs | Corner test rejects either a split edge or two unrelated halves |
| Pier and cap | Assigned seam, post section, fastening face, end allowance, floor and ceiling ownership | Uncovered joint view rejects a pier simply hiding an open edge |
| Service socket | Host, local position, clamp radius, reach, maintenance zone and forbidden rectangles | Projected-placement test rejects a pipe through a sign |
| Host finish | Local unit IDs, placement offsets, paint datum, contact history and quiet areas | Reorder test rejects a new random seed caused by moving a module in a list |
| Local scene dressing | Route-specific light, room depth, deposits, occluders and location-dependent anchors | Transfer review rejects scenery silently traveling with reusable stock |
| Evidence manifest | Exact input versions, file digests, camera, comparison states, defects and expected outcomes | Independent reader rejects a report from the other build |

**When to split a card further.** Separate decisions whenever a failure would go to two different owners. For a pipe, prove the centerline first, expand it by the widest bracket second, intersect that footprint against protected paint third, then test from player views. A centerline that clears by 1 mm can leave a collar across the symbol. Render only after the placement record survives.

### The master hierarchy in use

1. **01** qualifies the physical observations and declares where evidence ends.
2. **02** supplies the small-scale clay, chip and surface primitives. Preserve source revision and scale.
3. **03 and 03.1** generate stock relief. Keep shape and fine detail separate so a clay view can expose flat geometry.
4. **03.2** supplies response arithmetic, channel encoding and individual material decisions.
5. **03.4** supplies the opening profile, penetration reserve, seats, fasteners and positions.
6. **03.5** declares the legal placement frames and shares paired boundaries. The installed sockets and interfaces become inputs to final **03.3** site history.
7. **03.3** records history at the actual installation, including any exposure or contamination across an interface. The engine receiver validates the merged site before issuing broader reuse.

These are dependency relationships. The numbers are chapter identifiers. For example the kit needs the initial site contract for its variation study, while the final history host inventory waits for the reviewed kit. This keeps the graph acyclic.

## 03 · Work the pilot in millimetres

The local tangent follows the run. Local V points into the wall and Z points up. Map U to the signed world vector (a,b) and V to (−b,a). For local position (u,v,z), the world point is (x + au − bv, y + bu + av, z). The two return hands use rotations. The scene converts millimetres to metres once. Test the receiving engine's own axes and scale at import.

| Stock key | Outside span | Thickness A → B | Clear area A → B | Construction |
|---|---:|---:|---|---|
| West turn | 2,600 | 220 | Closed | Tangent −Y, faces west |
| Dispatch | 3,600 | 220 | 2,200 × 1,400 starting at Z 1,100 | Fixed eight-by-four pane pattern |
| Freight 03 | 4,800 | 220 | 2,000 × 2,400 | Inherited gate profile and recess schedule |
| Service 04 | 3,600 | 260 → 320 | 1,200 × 2,200 → 1,400 × 2,300 | Responsive lining and screw count |
| East turn | 3,000 | 220 | Closed | Tangent +Y, faces east |

A follows west, dispatch, freight, service, east. B follows west, service, dispatch, freight, east. The front width is 12,000 in both. All three frontal roots move. Four local definition hashes remain unchanged. Only service receives a local dimension override. Location-sensitive pieces, such as the backing next to a thicker neighbor, must be regenerated even if their stock definition is unchanged. An unchanged definition does not imply identical final mesh bytes.

### Inspect the actual opening arithmetic

| Quantity | A · service | B · service |
|---|---:|---:|
| Start of host along frontage | 8,400 | 0 |
| Clear X interval in world | 9,600–10,800 | 1,100–2,500 |
| Rough X interval in world | 9,500–10,900 | 1,000–2,600 |
| Head of rough cut | 2,300 | 2,400 |
| Masonry left per side | 1,100 | 1,000 |
| Number of threshold screws | 6 | 7 |
| Front-to-back segment length including two 60 mm margins | 380 | 440 |

For a centered gate subtract its clear width from the span and halve the difference. That gives the left clear limit. Subtract another 100 mm for the cut, made up of a 90 mm lining and a 10 mm joint. The roof reserve is handled independently. The gate has no bottom reserve. The window has one. Retain 40 mm screw end distances and choose the minimum count keeping nominal pitch at or below 240 mm for this fixture. Probe the installed heads at their actual centers. Both scenes measured 0.5 mm below grade.

### What the 72-case sweep covers

Six permutations of the three front roles × four service widths of 1,000, 1,200, 1,400 or 1,600 × three depths of 220, 260 or 320 give 72 numerical fixtures. The sweep fixes service height at 2,200. B adds an independent height edit to 2,300. The solver checks legal roles, grid, reserve, frontage, area arithmetic and pipe clearances. It records each case under `kit/lab/trials.json`. Two full scenes were built. The other configurations are layout calculations. They did not undergo mesh, lighting or engine checks.

The two bends form a U-shaped frontage with unequal terminal lengths. A separate integer rectangle tests loop closure and rejects a 200 mm short opposite run. An inside corner, a full walkable room, stacked floors, collision across parallel corridors and variable roof intersections still need their own proof geometry. A single outside turn cannot authorize them.

## 04 · Preserve the brick quality at building scale

The kit regenerates 276 full brick specimens through the earlier clay manufacturing code at two samples per mm. The generators retain irregular edge shape, cup, chipped corners, grit and the mortar field. A compressed representation enters the kit. Map pitch is 2 mm and the surface lattice is 4 mm. A narrow termination guides edges to the same landing. These are offline choices for this study. The data does not establish an acceptable first-person runtime mip or loss budget.

| Scale | Stable key | Change only when |
|---|---|---|
| Shared lot | Source face, batch, damage and source pitch | The manufacturing recipe or approved source changes |
| Wall | Host seed and independent cell address | The stock placement changes within that wall |
| Unit | Course, column, specimen, flip, lift, tilt, roll | The unit is replaced or adjusted |
| Turn | Hand and crossing course | A new corner construction is selected |
| Attachment | Host and socket | The supported service moves |
| Exposure | Local outlet, grade splash and exposure factor | A real change in the exposure model requires recomposition |
| Room | Site-specific dress and lighting | The encounter or chosen sightline changes |

The stock address table is generated before the opening is cut. Its 3,077 entries include clipped and removed locations and crossing halves. They are potential positions, not 3,077 unique finished bricks. For every odd course at a turn, two halves draw from one source with a shared orientation and pose. Each assembly checks 17 such courses on each of two exposed turns. Bed lines keep the same height. At front-to-front interfaces a pier can cover the joint, so the reader measures the raw underlying mesh anyway.

The active demonstration assigns five host-local wet fields and applies their paint and splash separately. It reuses response math and history utilities. It does not replay a new physical fluid simulation across the whole building. A local finish follows its host between A and B. For production, site-scale shelter, traffic, long dirt bands and exposure must be recalculated after relocation. Mark decorative approximations explicitly. An attractive surface in both places does not validate event causation.

### Anti-repetition tests

1. Allow the deliberate repeats. Regular mullions, bolt pitch and structural spacing establish construction rhythm.
2. Compare host inventories and actual height hashes. An exact duplicated field is a reject. Hash uniqueness alone cannot establish visual variety.
3. Plant an aligned geometric patch multiplied by 0.73 with a constant added. Remove its mean and normalize each patch before taking the dot product. This gives correlation 1.000 for the planted copy and about 0.227 for the selected different patch. The fixture tests only an aligned affine change. It is a relief test, not a general search over every image.
4. For human review hide the bay numbers and inspect repeated chips, service patterns and rust at several scales. Recheck the uninterrupted play route, distant views and mirrored encounters. Selective repetition may be acceptable when it communicates navigation or production method.
5. Restore the original geometry and repeat the receiving check. Never lower a detection threshold solely to release the scene.

## 05 · Two failures worth keeping

### A pipe obscured a number

The first service outlet at local X = 620 crossed the gate stencil. The opening remained clear, so a passage-only test passed. The revised outlet sits at 3,060. The checker expands the pipe center by a 90 mm margin and compares it against a conservative envelope around the local marking. The saved geometry is measured again. The old position must fail. This narrow test checks a frontal projection. Bracket and player-view occlusion still require a camera review.

### The sightline total hid the wrong rays

A and B have different positions and different apertures. To compare like with like, define stations relative to the two jambs and head, then compute the expected classification at the front and back plane of each opening. Check 11 X stations, eight heights, three lateral offsets and two directions. The 528 results per portal include each segment in reverse. They are not independent player trials.

| Service test | Clear of 528 | Changed outcomes from A | Evidence |
|---|---:|---:|---|
| A, original | 252 | 0 | Reopened mesh and analytical reference |
| Width change only | 252 | 0 | Calculation |
| Height change only | 252 | 0 | Calculation |
| Depth change only | 228 | 24 | Calculation |
| B, all edits | 228 | 24 | Reopened mesh and analytical reference |
| B, fixed A angles | 228 | 24 different outcomes | Calculation |

Consider a start 7 mm outside the left jamb and 60 mm in front. A ray ends 60 mm beyond the back face after moving 46 mm sideways. At the front plane the signed margin is 46 × 60 / (depth + 120) − 7. In A the ray clears by 0.263 mm. In B it misses by 0.727 mm. Around 274.29 mm this ideal section changes classification. These submillimetre cases deliberately challenge boundary logic. They do not represent a practical player advantage.

With A's angle held constant, extend the segment to B's new far plane. Those first 24 ray IDs clear again. A different 24 now reach the far jamb. Both B totals are 228. Comparing the two masks by ID exposes 48 differing positions. Store the pose, endpoints, coordinate convention and classified result for every probe. For actual gameplay add fixed world positions, signed first-hit distances, swept capsules, camera and weapon clearance and game-specific channel responses.

## 06 · What has been verified

| Local check | A | B |
|---|---:|---:|
| Independent reopened boundary pairs | 3,404 | 3,404 |
| Largest separation in world mm | 0.000477 | 0.000312 |
| Checked crossing units | 34 | 34 |
| Freight clear / blocked | 252 / 276 | 252 / 276 |
| Service clear / blocked | 252 / 276 | 228 / 300 |
| Measured threshold screw heads | 15 | 16 |
| Packed texture images | 33 | 33 |
| Source mesh polygons including dressing and proxies | 2,975,714 | 2,937,016 |

All 2,112 finite ray classifications matched their corresponding reference. The local checker uses a 0.002 mm numerical tolerance for the edge comparison. It measures four wall-to-wall joins per assembly at 851 heights each. It does not certify every contact inside a bay. The limits are numerical comparison tolerances for this fixture. Surface tangent, compression, illumination continuity, closed topology, real-time performance and gameplay are separate decisions.

The experiment suite catches eleven deliberately bad inputs or records. These include a displaced station, wrong build, illegal stock, drift, wrong hand, aperture intrusion, missed blocker, seated-head error, changed original profile, duplicate field and the pipe conflict. Most are injected records. They are not eleven alternate rendered scenes.

**Scope still open.** Glass is a reflective backed approximation. The upper shed, utilities, rear rooms and yard are visual context. Two open gates have no moving leaves. The study carries no real structural, accessibility or safety approval. Blender render cameras are not first-person engine captures. The HTML logic has scripted coverage using a DOM stand-in. Browser viewport appearance was not independently exercised.

## 07 · Give DOT small assignments

The proposed controller has six worker lanes plus DOT. The local tool generates one current packet per available lane. It does not start Astra, lease a machine or verify human identity.

| Lane | Owns during this branch | Boundary |
|---|---|---|
| A | Game metrics, expected rays, cooked movement and sessions | Freeze expectations independently of mesh authors |
| B | Clay lot, wall cuts, opening profiles and trim | Never solve a fit error with arbitrary scale |
| C | Slot grammar, graybox proof, turn frames and second placement | Separate reusable definition changes from site placement |
| D | Glazing, attachments, weather ownership | Respect marking and visibility exclusions |
| E | Evidence intake, layout solver, merge and clean readback | Preserve layout and artifact digests for each run |
| F | Challenge cases, repetition review and permission to reuse | Require an independent reviewer even for lane F work |

**Example dispatch for one operation.**

> **03.5/turn/02 · Lane C**  
> Read only the signed course table, chosen corner hand and the two clipped border records. On course 15 identify the crossing unit. Return both parent cell addresses and their specimen, flip, lift, tilt and roll. Require agreement for the paired halves. On a disposable copy change one specimen ID and show that the test fails. Leave the layout, coatings and other courses untouched. Return a hold if either border is missing.

The remaining courses can use the same verified operation in a batch after the first witness passes. Reuse deterministic checks. Avoid spending a new model call on every copy of a calculation.

**Scheduling example.** After wall and its other prerequisites are ready, C can inspect the turn, B can fit the two gate sections and D can work on the window when its material decisions are available. The trim waits for all three. After merge, E measures saved positions, A probes the opening and F challenges repetition on the same pinned scene. DOT owns the only merge and halts dependent branches when an input changes.

The joint decision from 03.4 feeds the opening job. The first kit review feeds K05. Site history receives the installed geometry. The first cooked kit check depends on the gate receiver and holds the site play review. S05 precedes the second placement. The final expansion decision S06 waits for the kit release. This order is intentional. The two synthetic Blender studies do not satisfy any of the production receipts.

The integrated system has 385 pilot jobs, 1,179 distinct checkpoint definitions and 4,027 checkpoint applications. Twenty part reviews now sit between the reopened first site and the kit decision. See remediation/README.md for the repaired layout A. The original kit measurements in this chapter remain the baseline for A and B. It starts with 78 unresolved reference questions and no production approvals. The next useful investment is a measured engine transfer of one bay and its neighbor, with a fixed camera route and an original high-resolution reference.

## 08 · Acquire the missing evidence

| ID | Decision | Independent origins | Return |
|---|---|---|---|
| KIT.RHYTHM | Which pier intervals actually repeat? | 2 | Measure uninterrupted and interrupted runs at a shared floor elevation. |
| KIT.MODULE | Which dimensions follow the stock profile? | 1 | Register an opening, its rough cut and full ownership span separately. |
| KIT.TURN | Does each exposed turn use a continuous unit or separate termination? | 1 | Pair both faces across odd and even courses and identify the inside return. |
| KIT.GLAZE | How are fixed lights and window edges divided? | 1 | Compare a measured frame section, pane schedule and controlled back view. |
| KIT.STACK | Which part owns the roof, slab and ceiling transitions? | 1 | Pair one upper edge with an underside or section. |
| KIT.STOP | How is a nonstandard end span resolved? | 1 | Locate a real closer and a failed or incompatible alternative. |
| KIT.WEAR | Which deposits are shared across bays? | 2 | Compare related and independent bays after registering the exposure source. |
| KIT.MARK | Which views must keep numbers or symbols clear? | 1 | Register a readable route and an obstructed view of a physical wayfinding mark. |

## 09 · Dispatch register

The graph determines readiness. Table order within each stage determines the next card. Hand the worker its current card and the approved inputs it needs. A completed card does not authorize a dependent job. Use the named evidence slots when the stage is submitted.

### 01 · Collect kit evidence

**yard.k_survey** · Lane E · Independent review

Requires K01, F05, F06.

**Evidence files**  index · rights · pairs

**Test to defeat**  A stitched elevation is treated as multiple independent buildings.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/survey/01` | Select the building type | Identify the construction period, working use, additions and incompatible kit families. | Inclusion note |
| `03.5/survey/02` | Map repetitions | Number consecutive piers, openings and joints on one elevation. Retain interruptions. | Repeat map |
| `03.5/survey/03` | Recover the section | Register a perpendicular view by three landmarks and floor level. Give scale uncertainty. | Side section |
| `03.5/survey/04` | Find the exceptions | Locate one short bay, infill or terminated run and its physical explanation. | Exception crop |
| `03.5/survey/05` | Set aside another example | Hide a second view or separate site from authors during the first layout. | Holdout register |
| `03.5/survey/06` | Trace allowed use | Resolve each crop to source, revision, permitted use and parent. Hold uncertain derivatives. | Source ledger |

### 02 · Approve a limited kit brief

**yard.k_brief** · Lane F · Human decision and independent review

Requires yard.k_survey.

**Evidence files**  brief · exclusions · witness

**Test to defeat**  A single attractive elevation defines the entire module library.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/brief/01` | Separate measured and chosen | Classify each dimension by observation, specification, measurement or game design. | Evidence matrix |
| `03.5/brief/02` | Cross-check span | Compare at least two independent origins for the selected building rhythm. | Span comparison |
| `03.5/brief/03` | Recover functional hierarchy | Identify deliveries, pedestrian access, staff glazing and no-entry surfaces. | Access key |
| `03.5/brief/04` | Separate eras | Distinguish original fabric from later pipes, infills, signs and repairs. | Revision layers |
| `03.5/brief/05` | Test range | Identify where the evidence stops supporting another width or storey. | Bounded scope |
| `03.5/brief/06` | Sign the use | Agree on one pilot and one reserved transfer with an independent human owner. | Signed commissioning note |

### 03 · Freeze the interface grid

**yard.k_metrics** · Lane A · Human decision and independent review

Requires yard.k_brief, P01.

**Evidence files**  contract · route · challenge

**Test to defeat**  The nominal bay width doubles as interior free space.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/metrics/01` | Set the origin | Record measurement units, up, inward, outward and local walk axes. | World basis |
| `03.5/metrics/02` | Declare independent grids | Set the horizontal placement step and the vertical course step independently. | Grid schedule |
| `03.5/metrics/03` | Reserve the passage | Copy the clear triplet, wall interval, floor plane and approved proxy from the original gate. | Immutable opening |
| `03.5/metrics/04` | Reserve oversail | Draw an extent for coping, hopper, signs and fixtures separately from the structural footprint. | Exterior envelope |
| `03.5/metrics/05` | Declare protected sightlines | Give camera poses, blockers, expected visibility and teammate approach cases. | View list |
| `03.5/metrics/06` | Precommit error limits | Set edge, movement, repeat, memory and timing limits per platform before seeing results. | Budget manifest |

### 04 · Set roles and allowed neighbours

**yard.k_slots** · Lane C · Independent review

Requires yard.k_metrics.

**Evidence files**  symbols · adjacency · illegal

**Test to defeat**  A repeated interior slot closes over the last corner.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/slots/01` | Register roles | Give the window, two passage profiles and two oriented returns distinct keys. | Symbol list |
| `03.5/slots/02` | Locate private geometry | Assign backing, skins and sills to one owner for each boundary. | Ownership register |
| `03.5/slots/03` | Name public edges | Give every tab a position, direction, height interval, gauge and compatible socket. | Socket record |
| `03.5/slots/04` | Declare neighbours | List legal preceding, following, above and below classes. Leave unsupported joins closed. | Allowed pairs |
| `03.5/slots/05` | Reserve end rules | Forbid a dangling through-bay at either terminal. Define a terminal cap or return. | End grammar |
| `03.5/slots/06` | Plant an illegal neighbour | Place a return in the middle and require an actionable rejection before generation. | Rejected string |

### 05 · Prove the layout arithmetic

**yard.k_solve** · Lane E · Independent review

Requires yard.k_slots.

**Evidence files**  layout · trials · near_miss

**Test to defeat**  The generator hides a residual span by scaling the last pier.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/solve/01` | Read the run | Pin order and per-instance overrides. Reject unknown IDs and duplicate ownership. | Run definition |
| `03.5/solve/02` | Walk the endpoints | Accumulate full integer spans against signed local axes without scaling. | Transform table |
| `03.5/solve/03` | Derive cuts | Add left, right and head reserves and a bottom reserve only for raised glazing. | Local cut list |
| `03.5/solve/04` | Balance the areas | Prove skin rectangles and rough void partition each envelope. Check for overlap separately. | Area ledger |
| `03.5/solve/05` | Enumerate the domain | Permute the front order and cross independent service widths and depths. | Combination report |
| `03.5/solve/06` | Refuse the remainder | Inject an unfillable end distance. Return its size and upstream owner without fitting by scale. | Remainder case |

### 06 · Build the graybox stress fixtures

**yard.k_proof** · Lane C · Human decision and independent review

Requires yard.k_solve, K02, K03.

**Evidence files**  fixtures · closure · rejected

**Test to defeat**  Three straight tests pass but the kit drifts at a return.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/proof/01` | Place a straight run | Join two different widths at the same storey plane. Repeat it in the other order. | Two joins |
| `03.5/proof/02` | Force the turn | Compose left and right return frames and inspect both inside faces. | Two corner views |
| `03.5/proof/03` | Close an outline | Walk a four-turn test path using independent distances on the opposite runs. | Closure vector |
| `03.5/proof/04` | Test adjacent rooms | Place two parallel shells. Include overhang and occupied depth in the minimum spacing. | Overlap witness |
| `03.5/proof/05` | Stack two levels | Check distinct top, soffit, slab and floor elevations and reserve any transition pieces. | Stack section |
| `03.5/proof/06` | Demand design review | Ask a level designer to build a deliberate exception without local transform fixes. | Exception disposition |

### 07 · Manufacture the unit library

**yard.k_stock** · Lane B · Independent review

Requires yard.k_proof, brick.decision.

**Evidence files**  lot · units · rejected

**Test to defeat**  Several hundred IDs reference a single flat source.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/stock/01` | Freeze the kiln lot | Record primitive set, master shape, roughness, pitch, chip controls and deterministic seed. | Lot manifest |
| `03.5/stock/02` | Build one fired face | Retain irregular arris, dish, warp and aggregate in separate broad and fine channels. | Relief specimen |
| `03.5/stock/03` | Add a bedding sample | Resolve squeezed mortar and recessed joints independently of the clay mask. | Contact section |
| `03.5/stock/04` | Filter to placement pitch | Sample depth and signal at a known physical interval. Keep full-resolution comparison data. | Transfer errors |
| `03.5/stock/05` | Index usable units | Give each accepted full unit a source rectangle, direction, material and unique stock key. | Unit catalog |
| `03.5/stock/06` | Delete broad displacement | Keep the normal and color. Require the neutral and numerical relief checks to reject the flat copy. | Flat challenge |

### 08 · Cut the bay without shrinking its stock

**yard.k_wall** · Lane B · Independent review

Requires yard.k_stock, yard.k_solve.

**Evidence files**  panels · closures · reject

**Test to defeat**  A half-unit is stretched or the lintel cuts through mortar.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/wall/01` | Place addresses first | Give every bed and potential cell a local ID before removing openings. | Uncut address table |
| `03.5/wall/02` | Walk alternating beds | Carry the half-unit shift across the span. Separate bonds from color variants. | Course schedule |
| `03.5/wall/03` | Cut the wall | Place the left and right piers, head and optional sill region against the same rough opening. | Non-overlapping patches |
| `03.5/wall/04` | Handle remnants | Classify whole, half, omitted, special closer and unsupported sliver. Refuse an unapproved remnant. | Remnant report |
| `03.5/wall/05` | Seat the perimeter | Taper relief only where a closure actually bears. Verify the result in cross section. | Landing strip |
| `03.5/wall/06` | Rebuild a different width | Check that changes affect cut cells without squeezing other brick dimensions. | Cell differences |

### 09 · Make both corner hands

**yard.k_turn** · Lane C · Independent review

Requires yard.k_wall, gate.j_turn.

**Evidence files**  frames · wraps · failure

**Test to defeat**  Mirroring geometry reverses a tangent or flips the numbers.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/turn/01` | Construct right-handed bases | Build two rotations with positive determinant. Record world normals separately. | Basis table |
| `03.5/turn/02` | Share a corner unit | For every crossing course assign both clipped portions the same unit, tilt and offset. | Paired stock keys |
| `03.5/turn/03` | Return the backing | Subtract the adjacent wall depth from the inside end. Check the first and last turn independently. | Inside fit |
| `03.5/turn/04` | Inspect the arris | Measure actual positions after mapping relief into both directions at shared stations. | World-space edge |
| `03.5/turn/05` | Test the inward variant | Try an inside turn separately. Specify a new corner piece if its bearing is unsupported. | Scope exclusion or new profile |
| `03.5/turn/06` | Reverse one frame | Flip just one local axis in a test copy and verify basis and lettering checks fail. | Negative transform |

### 10 · Make a fixed and a variable doorway

**yard.k_open** · Lane B · Independent review

Requires yard.k_wall, gate.j_decision.

**Evidence files**  profiles · gauges · failures

**Test to defeat**  Changing the wall depth stretches hardware and narrows the passage.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/open/01` | Lock the reference | Reuse the first gate lining schedule and shoulder. Hash the preceding model. | Reference snapshot |
| `03.5/open/02` | Cut the second profile | Derive a new clear width and head height. Recompute the rough reserve. | Second cut |
| `03.5/open/03` | Adjust the depth | Move the rear seal and backing. Retain the front face and seat dimensions. | Depth delta |
| `03.5/open/04` | Re-space fixings | Preserve edge distances. Recompute count for the clear span and drill seats independently. | Fastener schedule |
| `03.5/open/05` | Generate infill proxies | Match the visible jambs and head against the reserved collision boundary. | Separate query shapes |
| `03.5/open/06` | Intrude by one step | Move only the lining into the available route and require the local boundary probe to catch it. | Intrusion test |

### 11 · Manufacture the glazed infill

**yard.k_window** · Lane D · Independent review

Requires yard.k_wall, glass.decision, metal.decision, rubber.decision.

**Evidence files**  frame · panes · optical

**Test to defeat**  The transparent-looking panel is accidentally treated as a passage.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/window/01` | Raise the aperture | Define the sill height, clear pane area and lower reserve against the office floor. | Datum section |
| `03.5/window/02` | Resolve framing | Seat frame and backing in the cut. Assign drip, lintel and return ownership. | Window section |
| `03.5/window/03` | Divide the light | Place mullions and transoms by pane count at fixed member thickness. Check edge panes. | Glazing schedule |
| `03.5/window/04` | Assign optical state | Choose backed, opaque, transmissive or breakable by the approved game brief. Require both-side evidence. | Optical contract |
| `03.5/window/05` | Protect the gameplay mask | Match camera, trace, AI visibility and movement responses for each state. | Channel matrix |
| `03.5/window/06` | Challenge the substitution | Swap in an overly clear pane and inspect both a hidden target and the exterior silhouette. | Bad glazing capture |

### 12 · Close posts, beams and rooflines

**yard.k_trim** · Lane B · Independent review

Requires yard.k_turn, yard.k_open, yard.k_window, concrete.decision.

**Evidence files**  trim · section · challenge

**Test to defeat**  The cap fills a visible gap while the structural edge remains open.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/trim/01` | Make the pier | Declare the structural depth and finish before covering an inter-bay seam. | Pier cut |
| `03.5/trim/02` | Carry the head | Use a named beam, visible lintel or approved omission. Check the underside from player height. | Header schedule |
| `03.5/trim/03` | Resolve slab ownership | Assign floor, soffit and deck edges exactly once. Test movement independently of visible treads. | Section ledger |
| `03.5/trim/04` | Close the eave | Place coping, lip and drip. Subtract return allowances from adjoining strips. | Corner closure |
| `03.5/trim/05` | Place the upper band | Register clerestory panels and roof equipment to support lines. Identify purely scenic elements. | Upper section |
| `03.5/trim/06` | Remove the cover | Hide all trim and look along the raw seam before accepting the assembly. | Uncovered control |

### 13 · Locate pipes, fixtures and markings

**yard.k_service** · Lane D · Independent review

Requires yard.k_trim, gate.j_utility.

**Evidence files**  sockets · keepouts · collision

**Test to defeat**  A downpipe clips the second gate number.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/service/01` | Create protected rectangles | Include stencil, arrow, access handle and mandatory gameplay areas as local projections. | Keep-out list |
| `03.5/service/02` | Reserve attachment width | Add clamp, collar and maintenance margins to the centerline test. | Projected intervals |
| `03.5/service/03` | Place service children | Mount the pipe, hopper, brackets and fasteners on a stable parent. | Attachment manifest |
| `03.5/service/04` | Resolve crossings | Stop, penetrate or offset each line where it meets another mount. Inspect the back of the junction. | Crossing disposition |
| `03.5/service/05` | Measure from both approaches | Compare the actual painted landmark against foreground projections along registered approach views. | Occlusion review |
| `03.5/service/06` | Plant the obstructed sign | Move the service outlet to 620 mm in the local frame and require the protected interval test to fail. | Specific rejected placement |

### 14 · Compose site history without clones

**yard.k_variation** · Lane D · Independent review

Requires yard.k_service, site.h_contract.

**Evidence files**  bank · controls · routes

**Test to defeat**  Global noise conceals repeated damage or a wet mark loses its parent.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/variation/01` | Choose variation scale | Separate lot and per-unit variation from host-scale paint and site-scale weather. | Frequency map |
| `03.5/variation/02` | Derive stable streams | Bind stock selection and placement to the host. Keep layout order out of the random key. | Seed lineage |
| `03.5/variation/03` | Anchor the event | Give each wall an emitter and exposure profile. Forbid stains in explicitly clean regions. | Event manifest |
| `03.5/variation/04` | Apply a shared datum | Carry the paint boundary across the run in world height with local loss and scuffs. | Grade comparison |
| `03.5/variation/05` | Test change of source | Move the pipe on a scratch copy. Check active wetness and residual history separately. | Source-on and source-off cases |
| `03.5/variation/06` | Protect the quiet patch | Retain a broad untouched area and review it against the art direction under motion. | Quiet comparison |

### 15 · Assemble one connected frontage

**yard.k_merge** · Lane E · Independent review

Requires yard.k_variation, yard.k_proof.

**Evidence files**  scene · manifest · assembly

**Test to defeat**  One final transform or a merged material hides the identity of a child.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/merge/01` | Build deterministic roots | Emit one positive-handed root per module using the resolved coordinates. | Root records |
| `03.5/merge/02` | Attach independent children | Retain host IDs for stock, openings, accessories and location-specific effects. | Ownership map |
| `03.5/merge/03` | Install shared parts once | Create inter-bay piers and roof closures in a distinct seam pass. | Seam ledger |
| `03.5/merge/04` | Separate query shapes | Keep hidden gameplay shapes isolated from the visible render layer. | Visibility record |
| `03.5/merge/05` | Pin the artifact | Pack maps, save the model, record bytes, tools and layout revision before reopening. | Source digest |
| `03.5/merge/06` | Rebuild from clean data | Regenerate using a clean output tree and compare structured records before image differences. | Rebuild witness |

### 16 · Measure the reopened assembly

**yard.k_fit** · Lane E · Independent review

Requires yard.k_merge.

**Evidence files**  readback · edges · defect

**Test to defeat**  Correct source points hide a shifted object in the saved file.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/fit/01` | Reload independently | Use a new process with no construction-time scene state. Expose query geometry for measurement. | Process log |
| `03.5/fit/02` | Read world positions | Evaluate modifiers, parents and units. Compare ordered stations across every boundary. | Edge series |
| `03.5/fit/03` | Check the height interval | Require the first and last station to span the whole bay and reject missing runs. | Coverage count |
| `03.5/fit/04` | Measure both linings | Recover proxy bounds, actual header heights, sill projection and head recesses. | Gauge report |
| `03.5/fit/05` | Measure fixture centres | Read the downpipe from the saved geometry and rerun the sign-clearance test. | Anchor check |
| `03.5/fit/06` | Separate one station | Move one endpoint beyond the tolerance in a reject and identify the exact bad pair. | Failure index |

### 17 · Check both approaches

**yard.k_view** · Lane A · Independent review

Requires yard.k_merge.

**Evidence files**  rays · routes · failure

**Test to defeat**  Hidden proxies accidentally supply the visible silhouette.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/view/01` | Hide all proxy surfaces | Record the visible object set and explicitly disable query-only meshes before visual probes. | Visibility state |
| `03.5/view/02` | Choose boundary probes | Place near-inside and near-outside stations on both jambs and the head. | Declared coordinates |
| `03.5/view/03` | Cast finite segments | Test multiple horizontal offsets and heights in both senses. Keep object ID and first point. | Measured ray list |
| `03.5/view/04` | Compute expected visibility | Intersect the segment with both faces of the reference prism and classify independently. | Expected classifications |
| `03.5/view/05` | Probe the threshold | Read all recessed fasteners independently and compare their seats with finished grade. | Contact depths |
| `03.5/view/06` | Challenge parity | Add a fake visible blocker while leaving proxy data fixed. Require a mismatch. | False occlusion |

### 18 · Find repetition and visual drift

**yard.k_repeat** · Lane F · Human decision and independent review

Requires yard.k_merge.

**Evidence files**  blind · crops · flags

**Test to defeat**  A repeated rust mark survives because its color changed.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/repeat/01` | Retain intended repeats | Label manufactured ribs, grid spacing and repeated hardware separately from incidental damage. | Allowed rhythms |
| `03.5/repeat/02` | Create aligned crops | Register same-scale front and oblique crops of every repeated role. Mask signs and bay IDs. | Anonymous set |
| `03.5/repeat/03` | Check exact duplication | Compare source addresses, height hashes, active event fields and copied texture regions. | Exact matches |
| `03.5/repeat/04` | Challenge a recolored motif | Plant the same chip cluster with changed brightness. Use a luminance-normalized comparison and a blind reviewer. | Challenge localization |
| `03.5/repeat/05` | Review the route | Move at intended camera speeds through both approaches. Record repeating silhouettes and attention traps. | Timestamped observations |
| `03.5/repeat/06` | Resolve at the owner | Choose different stock, alter event context or retain a functional repeat. Recheck under unchanged lighting. | Correction and rationale |

### 19 · Release a specific kit candidate

**yard.k_review** · Lane F · Human decision and independent review

Requires yard.k_fit, yard.k_view, yard.k_repeat, yard.qa_ground, yard.qa_barriers, yard.qa_lining, yard.qa_interior, yard.qa_services, yard.qa_roof, yard.qa_upper_glass, yard.qa_lights, yard.qa_signs, yard.qa_context, yard.qa_masonry, yard.qa_concrete, yard.qa_switch, yard.qa_meter, yard.qa_window, yard.qa_office_trim, yard.qa_room, yard.qa_reflection, yard.qa_vents, yard.qa_structure.

**Evidence files**  decision · contacts · restrictions

**Test to defeat**  One polished camera hides the back of the terminal.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/review/01` | Review under clay | Toggle materials with the same camera and compare depth, gaps and edge strikes. | Registered pairs |
| `03.5/review/02` | Confirm use limits | List untested back faces, unsupported joints, single-sided panels and optical approximations. | Scope table |
| `03.5/review/03` | Inspect legibility | Check target contrast, dark openings and repeated route marks from opposing approaches. | View verdict |
| `03.5/review/04` | Bind to the next use | Name the accepted manifest, route and pending engine tests before site history consumes it. | Conditional handoff |
| `03.5/review/05` | Name a rollback | Specify which kit revision and downstream transforms to restore if transfer fails. | Rollback record |
| `03.5/review/06` | Separate sign-off | Require another reviewer and accountable human to distinguish a study from approved kit content. | Human disposition |

### 20 · Verify the cooked first site

**yard.k_runtime** · Lane A · Human decision and independent review

Requires yard.k_review, gate.j_receiver.

**Evidence files**  runtime · captures · fail

**Test to defeat**  One actor blocks a channel in the game while the art scene looks open.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/runtime/01` | Reload the build | Check platform, packaged revision, actual transforms, material slots, collision responses and streaming. | Runtime manifest |
| `03.5/runtime/02` | Sweep movement | Traverse entry and exit per passage at walk, crouch and sprint. Check corners with the intended capsule. | Movement trials |
| `03.5/runtime/03` | Check camera and traces | Check weapon clipping, sightline, AI, shot channel and client parity against intended states. | Trace sessions |
| `03.5/runtime/04` | Stress transitions | Capture streaming, distant representations, mip changes and oblique seam lighting during a repeatable route. | Temporal captures |
| `03.5/runtime/05` | Measure whole-route cost | Compare frame times, memory and streaming against the signed baseline under representative 20-player load. | Load report |
| `03.5/runtime/06` | Break one setting | Override an infill response in a separate build and demand the scenario detects it. | Failed build evidence |

### 21 · Reassemble for a second site

**yard.k_reorder** · Lane C · Independent review

Requires yard.k_runtime, S05.

**Evidence files**  layout · isolation · rollback

**Test to defeat**  The second location depends on a hand-edited duplicate.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/reorder/01` | Freeze the first result | Record first-site file and local hashes before considering the holdout. | A snapshot |
| `03.5/reorder/02` | Change the order | Rebuild the front run from named roles. Preserve the outside length and return hand. | B placement table |
| `03.5/reorder/03` | Change one local definition | Change only the service geometry in a new revision. Capture separate width, height and depth deltas. | Override list |
| `03.5/reorder/04` | Regenerate neighbours | Update interface cuts and context affected by the new position without changing the underlying stock. | Dependent changes |
| `03.5/reorder/05` | Check the first result | Repeat the earlier checks against the untouched A artifact and inspect unchanged source records. | Isolation report |
| `03.5/reorder/06` | Reject an implicit scale | Change a single root scale in a copy. Require the interface reader to reject it. | Transform defect |

### 22 · Verify the second saved scene

**yard.k_transfer** · Lane E · Independent review

Requires yard.k_reorder.

**Evidence files**  scene · readback · comparison

**Test to defeat**  Only the first bay was tested after a depth change.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/transfer/01` | Reopen the holdout | Compute a fresh digest and verify that the second arrangement was actually loaded. | B digest |
| `03.5/transfer/02` | Retest corners | Repeat paired edge comparisons and inspect wrapping units on both turn hands. | B seams |
| `03.5/transfer/03` | Retest portals | Recompute all expected segments from the new depth and opening limits. Repeat measurements. | B aperture report |
| `03.5/transfer/04` | Compare stock | Compare local definition hashes separately from world placement and clipped geometry. | Change attribution |
| `03.5/transfer/05` | Check legibility again | Inspect orientation of both numbers and the office sign after movement. | Reading order |
| `03.5/transfer/06` | Swap the readbacks | Feed A evidence to the B checker and require rejection before comparing totals. | Wrong-source challenge |

### 23 · Verify the second encounter on target

**yard.k_second** · Lane A · Human decision and independent review

Requires yard.k_transfer, gate.j_reuse.

**Evidence files**  runtime · captures · holdout

**Test to defeat**  The second site receives approval from the first site timing.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/second/01` | Confirm independent placement | Identify the second encounter and a distinct cooked package with the same agreed platform. | Build pair |
| `03.5/second/02` | Match workloads | Use the same player count, load profile, settings and instrumentation in both scenes. | Test protocol |
| `03.5/second/03` | Repeat traversal and traces | Run both portal hands and approach directions at the new depth on authority and clients. | B trial set |
| `03.5/second/04` | Repeat stream and occlusion tests | Record camera turns at the changed seam, threshold and window at two distances. | Capture set |
| `03.5/second/05` | Localize regressions | Separate cost of extra surfaces, lighting, instances and material permutations. | Performance delta |
| `03.5/second/06` | Obtain second verdict | Require independent player-read and art review of the alternate layout. | Transfer verdict |

### 24 · Bound library reuse

**yard.k_release** · Lane F · Human decision and independent review

Requires yard.k_second, site.h_reuse.

**Evidence files**  registry · verdict · rollback

**Test to defeat**  A short successful frontage releases arbitrary architecture.

| Card | Operation | Instruction | Return |
|---|---|---|---|
| `03.5/release/01` | Name reusable units | Separate the stable source lot, profile definitions and site-specific adjustments. | Published candidates |
| `03.5/release/02` | List the tested domain | Record exact roles, sizes, depth set, heights, orientations and unsupported combinations. | Use matrix |
| `03.5/release/03` | Index known defects | Carry failures and controls back to the earliest authoring step. Keep all rejected controls discoverable. | Regression map |
| `03.5/release/04` | Pin consumers | List every dependent site, package and validation run. Flag downstream revisions on change. | Consumer registry |
| `03.5/release/05` | Test rollback | Restore a prior manifest in isolation and rerun both contacts and critical gameplay probes. | Recovery proof |
| `03.5/release/06` | Ask the owner | A named human accepts, limits or rejects expansion. The local planner never publishes the result. | Signed use decision |

## 10 · Evidence and rebuild instructions

### Quick review

Run from the extracted v7 project root with Python 3.11 or later. The guide, screenshots, HTML viewer and data fixtures are usable without an engine. `verify.py` runs four Python suites. `kit/audit.py` checks stored evidence. `kit/experiments.py` reruns the known failures and the sightline isolation tests.

```sh
python -m pip install -r requirements.txt
python -B verify.py
python -B kit/audit.py
python -B kit/experiments.py
python -B dot.py --inspect yard.k_service
python -B dot.py --next
```

The integrated exports are snapshots. For executable decisions use `dot.py`, a clean state, versioned inputs and the receipt procedure in the root README. No worker, version control system, engine instance or remote account is connected. The examples have no approval standing. The 03.5 cards require explicit positive tests, including for a documented absence.

**Editable scenes.** The two large Blender files are in a separate archive, Freight-Yard-Scenes-035.zip. Extract it into a folder called scenes next to the v7 folder. Open Freight-A.blend or Freight-B.blend in Blender 4.3.2. Each bay has a named parent and collection, local transforms, material assignments, camera rigs and packed texture maps. Each source is a high-resolution art fixture. Moving a parent by hand does not regenerate yard-side objects such as bollards, drains or lights. Use the compiler to change placement consistently.

To verify both exact distributed files, run the following. Supply the Blender executable as an optional second argument if it is not on PATH. The utility reads the file hashes, runs separate Blender processes, validates the measured profiles, world edges and portal tests and reports whether each full result matches. The exact-report comparison can differ on other software versions. A changed source must be measured as a new candidate rather than passed as the original.

```sh
python -B kit/check_scenes.py ../scenes
```

### Repaired first site

The two original kit references use 33 packed images each. The v7 first-site review uses Freight-Repaired-A.blend with 56 packed images. The planner recognizes its measured digest during fit. Each of the 20 part reviews then requires the repaired scene and its matching readback. The original baseline remains usable for the kit audit. Site B has no corresponding repair. See remediation/README.md for details.

### What to put in a receipt

The regular DOT checks for distinct authors and reviewers, record locations, input pins, all required files, hashes and local plus inherited challenges remain active. Unmeasured evidence slots are inspected externally. A string identifying a capture is not proof that the capture is valid.

| Job or file | Contract and limitations |
|---|---|
| survey and brief | Add fields from `kit/forms/observation-extra.json` to each standard observation. Record kit, run, module, different neighbor, datum, different control and state, and an attribution of observed, measured, specified or documented_absence. The catalog names the independent origins. Generated work cannot answer a physical question. Acquire further rights before using third-party material as an input. |
| metrics / contract | Freeze the canonical library revision, SHA-256 of the prior construction JSON, mm basis, grid [200, 100], named platform, 20-player target and signed positive limits for seam, GPU time, resident memory and trace error. Blank limits are deliberate. |
| solve / layout and trials | Emit A using `compile_run`. Submit the exact `stress()` summary and inspect all per-case results in `kit/lab/trials.json`. These checks fix the approved domain for this fixture. New dimensions need a reviewed revision. |
| service / sockets | Supply a map of all five host keys to their local outlet coordinates. Run both marking exclusions. Retain the known 620 mm obstruction separately. |
| variation / bank | One JSON object with five host keys. Each maps to its corresponding panel record, including full pre-cut addresses, stock identity, local wet inputs and height digest. Review the actual source arrays independently. Signatures and hashes are not a broad visual test. |
| fit / readback | Use the A saved artifact in the merge scene slot. The reader records its digest, layout identity, map count, transform roots, edge counts and peaks, panel extents, inlets, lining and proxy boxes, labeled segments, hits and seated screws. Review actual sections as well as summary values. |
| repeat / crops | Supply a non-pickled NPZ archive containing equal-size scalar grids reference, planted and different, at least 16 × 16. The positive control must be changed in gain or offset and correlate above 0.98. The different example must score below 0.8 in this exercise. Keep anonymous image review and exception reasoning separate. |
| runtime / second | Bind each source digest to a named cooked build and agreed platform. Submit 20 trial combinations per site across two gates, two directions and five modes with capture IDs and parity verdicts. The independent load requirement is a 20-player session. Record costs and trace deviation. The second build and scene hashes must differ from the first. Human review must inspect the captures, timing, network and actual build provenance. |
| reorder / isolation | Supply the B layout plus changed, stable and moved lists and the original scene SHA-256. A moved local definition can remain stable. Any uncontrolled definition change is a hold. |
| transfer / readback | Submit B's own source and readback. Rerun the world checks and paired stock test. Reusing A fails. |
| release | Name the exact supported scope, deterministic and human controls, outstanding limits, rollback and downstream consumers. No local result publishes content. |

### Rebuild the measured fixture

Use a disposable project copy. Keep the distributed original files and evidence unchanged. The following commands create a new high-resolution stock lot and derive spatial fields, geometry and coating maps. The lot directory must be fresh. The study used NumPy, SciPy, Pillow, Python and Blender 4.3.2 with CPU Cycles. Allow several GB of memory and working storage. The scenes include dense geometry. Rendering time depends on hardware.

```sh
mkdir -p work/data work/render
python -B kit/layout.py
python -B kit/lab/stock.py work/lot
python -B junction/lab/coating.py work/data
python -B kit/lab/panels.py work/lot work/data
blender -b --factory-startup -t 8 --python-exit-code 1 -P kit/lab/scene.py -- work/data work/render 1840 52 A save yard.lit yard.clay eye.lit eye.clay turn.lit turn.clay glass.lit joint.lit
blender -b --factory-startup -t 8 --python-exit-code 1 -P kit/lab/scene.py -- work/data work/render 1840 44 B save yard.lit other.lit yard.clay
blender -b work/render/Freight-A.blend -t 4 --python-exit-code 1 -P kit/lab/reopen.py -- work/A-check.json
blender -b work/render/Freight-B.blend -t 4 --python-exit-code 1 -P kit/lab/reopen.py -- work/B-check.json
```

End either scene command after `save` to skip its renders. For a new candidate compare each result to its own scene and the corresponding declared geometry. For example, the following checks A. Repeat with B. Source digests may change on a fresh build.

```sh
python -B - <<'PY'
from kit.audit import verify,read,compile_run,check
from quality import digest
from pathlib import Path
for k in 'AB':
    m=read('work/'+k+'-check.json')
    check(m['source']==digest(Path('work/render/Freight-'+k+'.blend')),'Wrong file')
    print(k,verify(compile_run(k),m))
PY
```

The generator reuses local fields in the two layouts and changes the service cut and rear depth. A genuinely new part family needs new local stock, anchors, protected zones and reference claims. `kit/layout.py` implements the five roles for this named fixture and rejects unsupported topology. The layout sweep is not a general floor-plan generator. It does not implement structural analysis, automatic artistic sign-off or gameplay validation.

### Maintain the branch

Edit `kit/steps.txt` for the work register and `kit/library.json` for geometry parameters. Update the corresponding catalog, state, reviewed expectations and regressions whenever the design changes. Keep a complete set of measured reports bound to the matching artifacts. All assembly code and external inputs that affect production must be recorded in a version manifest. The planner also pins selected local sources. Run these commands on a working copy to refresh planning exports and guides.

```sh
python -B response/export.py
python -B history/export.py
python -B junction/export.py
python -B kit/export.py
```

The following optional steps use the reviewed files in `kit/lab/plates`. They require ImageMagick 7 and WebP, Bash, DejaVu fonts and Node.js for the control test. The Node test uses a DOM stand-in. It verifies state changes and media bindings without launching a graphical browser.

```sh
python -B kit/view.py
node kit/check_view.cjs
bash kit/board.sh
```

The root SHA256SUMS belongs to the distributed project. Regenerating reviewed files creates a new revision. Review differences before writing a replacement manifest.
