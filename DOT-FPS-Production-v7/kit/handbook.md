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
