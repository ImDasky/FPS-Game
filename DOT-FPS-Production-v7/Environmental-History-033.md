# 03.3 · Material variation, environmental history and spatial composition

**DOT production system v4 · Original depot study · Up to 20 players**

A player should be able to follow one leak from its source to its last visible consequence. The older stain stops where a mason replaced five bricks. Fresh rain crosses the replacements and reaches the floor. The scrape at trolley height stays in place through all three states. These are different claims, and each has its own input, change test and reviewer.

The unit of work here is a **relationship between a cause and the surfaces it can reach**. The asset library already knows how to make a chipped edge, rough plaster or a wet brick. The new work determines which piece receives the effect, in which order, how far it travels, where it must stop and what should happen if the cause changes.

## 1 · Review the evidence first

Open the offline History Lab in a browser with JavaScript enabled. The original 1,800 × 958 PNGs live in the archive. The viewer uses compressed previews. The diagrams have their own straight-on coordinate system.

1. Start at **Whole wall**. Drag the split between **No leak** and **Fresh rain**. Trace the metal lap at the top through the wall to the floor. Compare the low horizontal rub independently.
2. Choose **Repair** and compare **Dry residue** with **Fresh rain**. Focus on the new beds and joints. A clean interruption in the old stain and a new path through it should coexist.
3. Put **Wall relief** on one side. The wall is neutral clay. The utilities and floor remain as context. If a missing edge disappears in clay, reopen physical manufacture.
4. Choose **At ground level**. Compare the wet footprint with the unchanged fragments under the cavity to the right. The fragments belong to the static loss event.
5. In the mechanism panel, switch among old path, repair, dry deposit, new path, uptake and film. The maps have independent display scaling. They answer questions about location and extent. Use the floating-point archive for magnitudes.
6. Toggle the source off and move it by 470 mm in the numerical study. These two diagrams test fresh flow. They do not relocate an entire rendered building or undo past episodes.

The test piece is an original closed service wall next to the depot, separate from the earlier opening. It reuses the 03.1 mould and joint functions with a new domain and new IDs. It uses the 03.2 response conventions, a new synthetic stock signal and separate coat and uptake channels. It does not carry forward the 58 old opening identities as new approvals.

## 2 · What studios have documented

These are public production examples and technical research. The event schema, tasks, numerical model, roles and thresholds in this package are proposed for DOT. There is no claim of access to a proprietary studio pipeline.

| Evidence | Documented practice | Decision for DOT |
|---|---|---|
| [EA, Frostbite presents at GDC 2023](https://www.ea.com/able/news/frostbite-presents-at-gdc-2023) and [From Battlefields to Fairways](https://www.ea.com/games/battlefield/news/procedural-terrain-in-ea-sports-pga-tour) | Frostbite terrain tools use interdependent data layers and entity-driven edits for terrain, placement and materials, including work on Battlefield 2042. | Give support, moisture, transfer and composition explicit dependencies. Editing a drain should invalidate its route and receivers. This is an adaptation from terrain to assemblies. |
| [Naughty Dog, The Material Art of The Last of Us Part I, GDC 2023](https://gdcvault.com/play/1029357/Adobe-Developer-Summit-The-Material) | The public session description discusses architectural material production and reusable generators for a large material set. | Keep stock generation upstream. Accept a new batch recipe once, assign its pieces later and keep one hand-authored exception editable. |
| [Guerrilla, GPU-Based Procedural Placement in Horizon Zero Dawn](https://www.guerrilla-games.com/read/gpu-based-procedural-placement-in-horizon-zero-dawn) | Artists define rules in a graph that drives coordinated placement across multiple environmental systems. | Store rules, local overrides and exclusion masks separately. The pilot evaluates its fields offline. Runtime placement remains a different engineering choice. |
| [Embark, Making the Procedural Buildings of THE FINALS](https://www.sidefx.com/community/making-the-procedural-buildings-of-the-finals-using-houdini/) | The team separates room definition and styling, keeps repeatable navigation conventions and describes modules with visual, cutting and attachment information. Furniture placement also had to respect movement. | Freeze the playable layout, record support and attachment locations, and check that variation preserves movement and recognition. This pilot uses static defects. |
| [Dorsey, Pedersen and Hanrahan, Flow and Changes in Appearance](https://graphics.stanford.edu/papers/flow/) | The research separates water transport, absorption and sedimentation in a phenomenological particle model, including a building facade. | Keep moving water, retained dose, dry residue and interface film separately editable. The demonstration uses a much simpler directed grid. |
| [Epic, Decal Materials](https://dev.epicgames.com/documentation/unreal-engine/decal-materials-in-unreal-engine?lang=en-US) | Epic documents overlap and double-application limitations in the DBuffer material expression workflow. | Record decal ownership, test overlaps on the chosen engine version and bake dependent history together when correct ordering cannot be demonstrated. |

The practical inference is that **the reusable asset under a stain is often a route**. A route can distribute moisture, remove loose dust, carry a soluble deposit and feed a landing. Each effect still needs its own eligibility, resistance, duration and evidence. A dark mask driving every channel would collapse all of those decisions.

## 3 · Manufacture the components beneath the effect

Create the smallest inspectable artifact in this table before permitting the larger one. Reuse a reviewed item only within its recorded scope.

| Build first | Minimum content | Independent test | Needed by |
|---|---|---|---|
| Registration landmarks | Stable corners, known direction, physical distance, parallax note | Predict a withheld third landmark | Observation pairing |
| Evidence pair | Same feature, matched control, attribution, confidence, use rights | Swap the control with an unrelated site | Physical brief |
| Host record | Persistent ID, frame, parent, install and retirement ticks | Reorder the component list | Attachment graph |
| Support section | Signed surface, outward normal, return, gap and underside | Clay, grazing light, section | Local routing |
| Port | From and to IDs, surface position, edge kind, transform, direction | One sample passes, adjacent blocked sample stops | Cross-object transport |
| Lot | Production process, shared ranges, exceptions, age origin | Shuffle order, preserve assignments | Installation |
| Eligibility | Reachable, exposed, porous, coatable, removable and protected fields | Prove at least one explicit exclusion | Every modifier |
| Source kernel | Mouth span, origin, episode, quantity convention, clipping rule | Zero and single-source controls | Flow or transfer |
| Contact trace | Actor, tool shape, approach, first hit, local direction | Shift off the surface | Polish, scrape or carried grime |
| Sink | Absorb, exit, fall, trap, exhaust or explicit unknown | Account for an injected unit | Downstream balance |
| Persistence rule | What survives drying, cleaning, burial and removal | Reverse two episodes | History replay |
| Change envelope | Replaced support, blended boundary, protected neighbour, reachable descendants | Diff outside allowed region | Local regeneration |
| Response call | Material owner, coverage, height ownership, channel deltas | Isolate maps and single cause | 03.2 shader inputs |
| Representation | Mesh, atlas, instance, decal or transient state with owner | Change distance and stream the receiver | Engine budget |
| Witness set | Fixed views, route, counterexample, holdout, accepted limits | Detect planted failure first | Review |

A producer receiving a job to make the leak should stop after the assigned component. For example, the port job ends with one passing sample, one sealed neighbour and a coordinate transform. It does not paint rust, alter mortar or redesign the kit.

## 4 · Evidence acquisition for a place

Use the existing 01 catalog. Add the eight SITE questions to the capture list before accepting the site brief. Each observation inherits the 01 source record, origin, revision, region, limits, rights and review requirements. Add site_id, anchor, axis, control_id, state_id, attribution and order_basis. The registered state and control need different identities. A synthetic study cannot establish physical production evidence. Reused crops share their original source group.

| Catalog question | What to acquire | A plausible wrong conclusion |
|---|---|---|
| SITE.LOT | A continuous run, break in delivery and comparison run. Two independent origins. | Every lighter brick is newer. |
| SITE.CLIMATE | Facing, exposure, a shield and exposed neighbour under the same episode. | Shade in a photograph demonstrates dampness. |
| SITE.FLOW | Source mouth, first support, route, interrupted path, exit and a drier comparison. | Every dark streak descends from the nearest fitting. |
| SITE.TRANSFER | Donor inventory, carrier, crossing, first eligible landing and uncontaminated control. | The receiving ceramic has become metallic. |
| SITE.USE | Object reach, direction, height, stop and untouched side. | All edges wear at the same rate. |
| SITE.RENEW | Old work, new work, boundary, evidence of event order and any later exposure. | A recent repair erases the whole wall. |
| SITE.LOSS | Section, local substrate, collection surface and evidence of removal or retention. | Any nearby debris belongs to this defect. |
| SITE.REPEAT | Long registered stretches and independent comparable runs. Two independent origins. | A regular bond makes rare identical chips legitimate. |

The exact thresholds in the catalog are proposed pilot defaults. A single image can suggest a hypothesis. An inferred date remains an unknown until the production owner can support the decision. Record a documented absence when the selected site lacks a mechanism. Run a separate positive challenge to confirm the tool can detect it. Never add damage to an intact design to satisfy a test.

Separate the right to cite an observation from the right to ingest or redistribute a scan. Keep a retained source revision and permitted action in 01 for each derived file. The studio references above explain methods. They do not approve a depot material.

## 5 · Decide which coordinate system owns a mark

| Question | Stable coordinate system | What moves in a challenge |
|---|---|---|
| Where was this piece made? | Lot and persistent piece ID | Reorder delivery, preserve existing keys |
| Where is a mould seam? | Piece-local manufacture frame | Rotate the part, rotate its seam |
| Where was a wall painted? | Building frame at the painting event | Split modules, preserve the paint boundary |
| Where does rain fall now? | World gravity and current supports | Rotate an assembly, recompute present exposure |
| Where is the residue from last year? | Receiving surface at deposition | Move a detachable panel, retain its old residue |
| Where did a glove touch? | Pose at contact, stored in rest coordinates | Animate the glove and inspect sliding |
| Where can debris rest? | First valid landing and its local support frame | Remove support, recompute the landing |
| Where must effects stay quiet? | Reviewed player routes, cover edges and capture transforms | Swap approach and team |

A durable seed should include the project namespace, manufacturing rule version, site ID when relevant, host ID, event ID when relevant and channel purpose. Freeze a separate stream for layout, material variation and event details. Avoid iteration index, worker number, file order, camera distance and current time. Position alone fails when an artist nudges a prefab. Keep semantic anchors and issue fresh IDs only to genuinely new pieces.

Store stock-level variation in a shared range, piece-scale variation as bounded departures and weather as spatially correlated fields. Fit distributions and correlations to held-out observations where available. Review the size of quiet regions as carefully as dense areas. The spacing of useful variation depends on the player's view and feature scale. Uniform novelty can look as artificial as uniform repetition.

## 6 · One source, multiple times

### Order the operations

Preserve an installation state. Replay instructions in chronological order. Each instruction reads a snapshot, resolves eligible hosts and writes a named change with parents. A later change can invalidate earlier *computed paths* for future events. It must leave historical paths alone unless it changes the state at that earlier time.

| Sequence in the study | Input | Output that survives |
|---|---|---|
| 0 · Install | Three illustrative delivery runs, stochastic local seats, joints and chips | Piece identities and signed depth |
| 1 · Paint | Low service band and cut depot number | Coating where eligible |
| 2 · Earlier leak | Steel lap, old relief and local pore proxy | A path, dry deposit and fringe |
| 3 · Contact | Horizontal sweep over the low band | Abrasion and roughness change |
| 4 · Repair | Five selected cells, fresh mould pass and joint stock | New relief and a local reset of the earlier residue |
| 5 · Static loss | One named cavity on the right | Removed section, exposed interior and 24 cosmetic fragments |
| 6 · Fresh pulse | The same source and revised geometry | Current flow, uptake, interface film and floor footprint |
| 7 · Clear | Active water set to zero | Earlier retained deposit and non-water events persist |

**No leak** removes both leak effects on the same final geometry. **Dry residue** retains the earlier deposit and has no fresh water. **Fresh rain** adds the later pulse. The three states are controlled comparisons. They do not simulate the duration of a real storm or make the second pulse deposit new solids. The numerical replay also checks the effect of exchanging repair and staining order.

### Move a relative dose through the wall

The study uses a two-dimensional projected grid with a 2 mm pitch. At every row, the solver admits incoming flow, books blocked flow as a drain, removes a small porosity-dependent fraction and distributes the remainder to left, centre and right cells one row below. Lateral preference uses smoothed signed relief, a small wind bias and an authored meander. Remaining load at the foot is a separate outlet. The comparator sums incoming, retained, outlet and drained quantities.

The film and uptake controls are normalized for shading. Raw throughput can exceed one where streams converge. Per-sample throughput is a different quantity from normalized coverage. Incorrectly clipping the raw transport to a mask can lose dose. A final film weight outside zero to one is a genuine error. That boundary was caught during this build and corrected at the film response calculation.

For arbitrary 3D assets, replace the projected transport with a surface graph or equivalent solver. Use downhill neighbours on the same surface. A transfer across a gap requires a named drop and first valid hit. Record contact direction on both sides of a seam. Treat an overhang, an open window and a sealed joint as distinct cases. A wall projection cannot establish flow on the back of a bent sheet.

### Resolve an intervention

1. Select the actual footprint and store an untouched halo outside the tool reach.
2. Decide whether the old support survives. Washing can remove a layer without changing geometry. Repointing changes the bed and possibly the adjacent edge. Replacement changes the piece generation.
3. Evaluate a pre-repair field on the **old** geometry. Never reroute an old stain through a replacement that did not yet exist.
4. Reset only the eligible earlier channels. A porous substrate under new paint can retain a buried state. A replacement gets a fresh stock.
5. Rebuild the active local depth, normal basis, owner and downstream ports where needed.
6. Evaluate subsequent episodes against that revised support. Verify that fresh water can reach the repaired area.
7. Check three separate regions. The fully interior replacement uses an exact old-residue zero. The blended edge has a measured transition. The untouched region requires identical output unless it is a recorded descendant.

The interior witness uses a conservative minimum over the support of the filter before reduction. A rounded filtered coverage of 1.0 alone can conceal a tiny amount of edge mixing. The early version of this check found a peak around 1.1 × 10⁻⁸ at such a boundary. The test now records unambiguous interior samples explicitly.

### Handle damage without changing gameplay authority

For a static defect, bind the lost section, core exposure, fines and fragments to the same event. An intact reference and a deletion comparison are mandatory for production. Place fragments on a verified receiving surface and keep the playable collision proxy under gameplay ownership. The study uses a geometric upper bound for loose fragment volume, not mass conservation. There is no simulation of impact physics or systemic destruction.

If a later game feature changes cover, visibility, traction, traversal or audio in a gameplay-relevant way, classify it with the gameplay team. Give it an authoritative state, build identity, late-join and reset tests before use. A local visual seed cannot decide whether a shot passes through geometry.

## 7 · The experiment in numbers

| Test | Result | Interpretation |
|---|---|---|
| Assembly | 3,000 × 1,400 mm, 217 installed positions, four meshes, 1,052,201 unique depth samples | A new continuous domain with shared boundary vertices. The master is an offline witness. |
| Stock and rendering | 0.5 mm stock samples, 2 mm mesh pitch, 1 mm shader samples, three fixed cameras and four states | The wide wall uses a different density from the earlier fine swatch. Use 03.2 for microscopic response. |
| Change footprint | Five replacements plus one cavity. Zero changed depth samples outside their combined support. | Appearance-only operations cannot invent physical relief. |
| Old versus fresh | Prior deposit maximum 0 and normalized uptake peak 1 inside fully renewed units | An earlier deposit is absent while a later event can reach the new surface. These are synthetic mask values. |
| Chronology | 26,743 changed grid points when the simplified normalized stain and repair order is reversed. Zero outside the repair mask. | Tests ordering on a separate scalar witness. It does not claim a second full render or mesh rebuild. |
| Change the source | Emitter offset 470 mm. Integrated path centre moved 470.64 mm. No active flow with the source disabled. | The plausible deviation is a consequence of the changed underlying support. |
| Crossings | At throughput above 0.01, 671 vertical-cut samples and 91 horizontal-cut samples were active. | The test actually crosses both cuts. In-memory reassembly matches at two cut locations. A corrupted shared vertex is rejected. |
| Fresh episode | 17.8192 relative input, 11.1409 retained, 6.6782 outlet, zero booked to other drains | Bookkeeping for an illustrative model. These are not measured material properties. |
| Repeated defect | 203 registered full interiors. Highest baseline correlation 0.381. Planted contrast-adjusted copy approximately 1.000. Correct pair 08.04 and 11.11. | Confirms a sensitive local test. It cannot certify the entire route against all repetition. |

The detector subtracts a smoothed surface and compares equal-size registered interior crops with mean removal and unit length normalization. This suppresses much of the expected bond and global brightness. It does not find every translation, rotation or semantically similar defect. For production add a route-space search across offsets, scales and reflected views, plus a blind reviewer. Keep a negative with two legitimate repeated panels to estimate false alarms. Calibrate any threshold before judging a candidate.

## 8 · Six lanes under DOT

DOT owns the authoritative graph, revisions and scope. It reserves write paths, records input versions, limits concurrent jobs to one per available lane and asks an independent reviewer to accept evidence. The planner returns eligible packets. It does not authenticate workers, lease machines, execute external agents or manufacture human approvals.

| Lane | Typical artifact here | What this lane may not silently change |
|---|---|---|
| A · Gameplay | Protected areas, contact paths, sightline tests | Cover or movement to accommodate art |
| B · Manufacture | Lot assignment, chronological record, replacements | Old identities outside intervention |
| C · World | Site frame, ports, shielding and flow | Material response ranges |
| D · Surface | Transfer, static loss, composed channels | Earlier stock or gameplay collision |
| E · Tools | Reference collection, replay, page cuts and cooked readback | Reviewer decisions |
| F · Independent review | Physical evidence, duplicate challenge, sign-off and transfer | Own failed work without a second reviewer |

Within the site branch, lots and exposure can proceed together. Once chronology is approved, water, contact, intervention and damage can occupy distinct lanes. Transfer waits for the carrier and a free D lane. A coordinated merge waits for every branch. The planner can offer fewer jobs if upstream evidence is missing. Avoid splitting a single mutable atlas between workers.

### An actual packet boundary

For `03.3/water/05`, give C the pinned graph coordinates, one source, one selected receiver pair, a dry control, depth revision, declared sampling pitch and alternate cut. Request a table of position, upstream flow, downstream flow, retained dose, exit and owner, plus the comparison against the unsplit field. Plant one cut with a stale border. Stop after testing that crossing. Do not change the batch, shade the scene or compensate in albedo. If the coordinate transform is wrong, send it to hosts. If flow is continuous and film stops, send it to compose. If only the cooked edge fails, send it to partition or cook.

The next card becomes eligible after DOT records this work item. Downstream tasks remain blocked until the whole stage receipt and its independent checks pass. An `--inspect` listing is read-only. The phrase “ready” means that dependencies are available, subject to the normal reservations and pinned version.

### Integrate with the pilot

- The 82 pilot tasks and 31 jobs per selected material remain in place. The site adds 20 jobs once for the shared encounter. The pilot contains 226 jobs and 2,146 checkpoint applications. All twelve families together give 474 jobs. The registry contains 783 reusable definitions.
- Pilot stock bindings still route polymer and fabric to their original consumers. The initial **site_families** list uses brick and metal. Add a material to the project's bindings and the site list when it participates in the assembly. The standalone material command deliberately stops at stock approval.
- K05 and all selected site stock decisions precede registration. K06 waits for site review. K07 provides lighting before cooked verification. K08 feeds the play check. S01 waits for the play comparison. S05 precedes the independent reuse check, which blocks S06.
- A new run starts with 44 open reference questions, including eight new site decisions, zero production approvals and no external dispatch. Review the real platform, authority and player targets before replacing any numerical exercise with limits.
- The stage rules give every stock a specific failure. A quiet glass pane, an unscarred grip or a clean new panel can pass with a documented absence and a working positive control. No condition demands busier artwork.

## 9 · Cost, representation and the FPS receiver

Retain broad history in low-frequency site space, piece-level identity in stable per-instance inputs, high-frequency manufacturing detail in approved stock maps and rare authored changes in bounded local representations. Decide from projected error and profiling. Storing every visible layer at the master resolution across the whole map would waste memory. For illustration, one 3,000 × 1,400 four-channel 8-bit image costs 16.8 MB before compression and mip overhead. A full even mip chain approaches another third. The study includes multiple states for comparison. Never add their disk sizes together as a proposed gameplay budget.

Choose geometry where a silhouette, parallax shift or moving cast shadow must survive. Use the shader for unresolved slope and light response. Use an ordered local overlay only when its receiving surfaces, overlap and distance behaviour have been checked. Re-evaluate coincident decal layers and tangent direction after the actual import. A shared atlas in this witness avoids four independent edge filters. It cannot establish that a production virtual texture, decal or streaming scheme is correct.

The 10v10 test must compare both approaches, target acquisition and false sightings against the undecorated layout. Include the poorest aid settings allowed by the game, representative poses, TAA or upscaling modes under consideration, warm and cold streams, late join, reload and round reset. Use paired route timings and the same target exposure. Predeclare the tolerances with design, rendering and QA. No GPU timing, client parity or playability result follows from these Cycles plates.

## 10 · Where to send a failure

| What the reviewer sees | First diagnostic | Reopen |
|---|---|---|
| Flat faces after adding rich pigment | Neutral relief under opposite raking lights, then a section | 03.1 profile, joint or reduction |
| Random brick colour confetti | Remove weather, compare delivery runs | Lots |
| Dirt on an unreachable side | Trace first contact with the support | Hosts or traffic |
| Water crosses empty space | Disable all but one emitter, inspect the transfer edge | Hosts or water |
| Old stain on replacement | Compare original deposit to the exact reset interior | Ledger or renew |
| Correct path, identical shine on every surface | Isolate absorbed dose and free interface | 03.2 water and composition |
| Later liquid disappears at the repair | Inspect support lifetime and new eligibility | Renew or replay |
| Matching source, visible line after cooking | Compare master, atlas, basis, mip and readback in order | Partition or cook |
| Same signature defect in two rooms | Show a residual search with authored rhythm masked | Lot, source or override |
| Player silhouette blends into the wall | Swap approach and disable dressing in a locked build | Contract, review or play |
| Loose rubble remains after deleting the source | Trace each child to event and receiver | Damage and replay |

## 11 · Scope and next physical proof

The lab covers one closed projected wall and a simple receiving apron. The lap is an authored emitter. It does not model metal corrosion chemistry, a whole building's weather, complex overhangs, a full 3D solver, engine streaming or multiplayer sessions. The previously approved-looking art is still synthetic. The 12 stock tables below are operating instructions, not twelve new rendered sites.

The next useful proof is a **90-degree doorway return with a projecting steel sill**. Keep the wall and weather constant. Move the sill, seal one port, open a second one and verify shield, drip, arrival, landing, edge sparkle and target visibility from both approaches. A failure at this transition belongs to the correct upstream owner before any assembled set is multiplied across a level.

## 12 · Operation register

Each row in the following register is one bounded worker card. The dependency names shown are the resolved pilot IDs. Each stage includes the required evidence roles, a deliberately wrong case and its reviewer rule. The structured file fields are documented in the package under history/CONTRACT.md.

### 01 · Collect a matched history set

**site.h_brief** · Lane E · Independent review

Requires F05, F06, K01.

**Evidence**  atlas · negative · rights

**Reject**  A wet photograph doubles as a calibrated dry baseline.

| Card | One operation | Return |
|---|---|---|
| 01 · Choose the decision | State one prediction about this location and one observation that would refute it. | Question and owner |
| 02 · Bind the place | Record face, axis, scale, local up, season and surface family in the wide photograph. | Site key and landmarks |
| 03 · Register the views | Match two fixed features and a third check point between context and detail. Save residuals. | Rectification record |
| 04 · Separate chronology | Pair wet and dry views by stable features or mark the order inferred. Keep the timestamps and their uncertainty. | Ordered pair |
| 05 · Reserve a negative | Choose a sheltered, untouched or newer neighbour and a separate holdout from a different origin. | Control and holdout |
| 06 · Route the gaps | Bind the eight site questions to observation IDs, permitted actions and disputed areas. Keep unknowns open. | Intake map |

### 02 · Review the physical evidence

**site.h_sources** · Lane F · Human approval and independent review

Requires site.h_brief.

**Evidence**  review · release · disputes

**Reject**  One publicity shot substitutes for two independent observations.

| Card | One operation | Return |
|---|---|---|
| 01 · Trace ancestry | Follow each crop, registered view and translation to its original capture and applicable rights. | Origin graph |
| 02 · Match resolution | Check whether the claimed feature actually spans enough pixels for the proposed measure. | Resolution ledger |
| 03 · Check alignment | Estimate error at a held-out landmark and compare it with the smallest claimed change. | Registration error |
| 04 · Test competing causes | State an alternative such as wetness versus pigment and identify the observation discriminating between them. | Falsification note |
| 05 · Separate unknowns | Mark chronology and source attribution as measured, specified, inferred or unresolved. | Confidence map |
| 06 · Restrict the use | Approve only the applicable material family, place, scale, time range and operations. | Signed scope |

### 03 · Freeze the encounter boundaries

**site.h_contract** · Lane A · Human approval and independent review

Requires site.h_sources, M03.

**Evidence**  contract · routes · witnesses

**Reject**  One stylish front view hides a compromised firing lane.

| Card | One operation | Return |
|---|---|---|
| 01 · Map sightlines | Project near, normal and long player views at fixed field of view, poses and platform settings. | Camera transforms |
| 02 · Partition the space | Name walkable faces, climb limits, reveal edges, support surfaces and cosmetic-only receivers. | Labelled geometry |
| 03 · Reserve quiet areas | Mark target silhouettes, navigation cues and low-detail rest zones separately from hard no-change areas. | Three independent masks |
| 04 · Pin the comparisons | Fix lighting, exposure, weather, time, material versions and colour transform for aligned comparisons. | Capture recipe |
| 05 · Set limits first | Budget seam difference, altered pixels, frame cost, resident memory and flicker by build and tier. | Signed limits |
| 06 · Design the reject | Place a high contrast stain behind a concealed target and an effect crossing a hard exclusion. | Two known failures |

### 04 · Register support surfaces and joins

**site.h_hosts** · Lane C · Independent review

Requires site.h_contract, K05, brick.decision, metal.decision, concrete.decision, rubber.decision, polymer.decision, glass.decision, gate.j_decision.

**Evidence**  hosts · adjacency · transforms

**Reject**  Renumbering one mesh changes every stain.

| Card | One operation | Return |
|---|---|---|
| 01 · Name the site | Give the building, assembly, module and piece persistent IDs independent of hierarchy order. | Stable key table |
| 02 · Recover orientation | Transform gravity and tangent axes into each receiving chart. Include a mirrored instance. | Axis witness |
| 03 · Describe adjacency | For each pair declare continuous support, lip, gap, air fall, seam, moving joint or sealed end. | Directed port table |
| 04 · Probe the crossing | Send a marked sample over each port and compare expected surface, distance and arrival direction. | Matched endpoints |
| 05 · Declare boundaries | Put a hole beside the route and verify that any path spanning it owns a separate jump or drop. | Blocked path |
| 06 · Challenge identity | Shuffle the file list, duplicate a prefab and inspect preserved and newly issued keys. | Before and after keys |

### 05 · Place original manufacturing lots

**site.h_lots** · Lane B · Independent review

Requires site.h_hosts.

**Evidence**  lots · distribution · control

**Reject**  Independent colour jitter converts a delivery into confetti.

| Card | One operation | Return |
|---|---|---|
| 01 · Group the deliveries | Bind manufacturing process, source evidence and span of installation to a lot ID. | Lot record |
| 02 · Separate scales | Name quantities shared by a lot, varying by piece and belonging to spatial exposure. | Parameter ownership |
| 03 · Set covariance | State one measured joint trend and one explicitly independent channel or mark the trend unknown. | Joint histogram |
| 04 · Allocate pieces | Place delivery runs and leftovers against the construction sequence with stable host keys. | Assignment table |
| 05 · Expose a quiet patch | Reserve intact units and a low-contrast area in which natural repetition can remain. | Quiet patch |
| 06 · Permute the schedule | Reorder processing and delete one distant unit. Compare the surviving assignments byte for byte. | Stable assignment diff |

### 06 · Map shelter and weather reach

**site.h_exposure** · Lane C · Independent review

Requires site.h_hosts.

**Evidence**  exposure · blockers · directions

**Reject**  A sill shields the wall equally from every wind direction.

| Card | One operation | Return |
|---|---|---|
| 01 · Define episodes | State whether a field is prevailing climate, one storm or residual dampness and give it a time interval. | Episode bounds |
| 02 · Cast the open test | Evaluate an unobstructed witness in site space at the declared angular samples. | Open response |
| 03 · Trace shielding | Compare the same rays at a recess, behind pipework and beneath an overhang. | Shield map |
| 04 · Mark uncertainty | Store unsupported orientations separately from genuinely sheltered surfaces. | Unknown mask |
| 05 · Reverse the wind | Hold geometry still and reverse only the incoming direction. Predict which region will change. | Direction pair |
| 06 · Remove the shield | Rebuild exposure after removing the blocker. Verify a response inside its footprint and a quiet control outside. | Footprint comparison |

### 07 · Order episodes and repairs

**site.h_ledger** · Lane B · Human approval and independent review

Requires site.h_lots, site.h_exposure.

**Evidence**  ledger · chronology · reject

**Reject**  A new unit inherits smoke from before its installation.

| Card | One operation | Return |
|---|---|---|
| 01 · Establish installation | Give every receiver an installation episode and a terminal state for removed units. | Lifetime table |
| 02 · Name each cause | Record source ID, material, energy or dose convention, time and influence boundary. | Event records |
| 03 · Resolve simultaneity | Use recorded order or declare a commutative merge. Stop if the result depends on unresolved order. | Tie test |
| 04 · Name persistence | Classify each effect as active only, reversible, persistent, replaced or explicitly absent. | Persistence table |
| 05 · Link the children | Give each transfer, chip, deposit and receiver a parent event and compatible host. | Parent paths |
| 06 · Change one date | Move a repair across one staining event. Compare both outcomes only inside the influence envelope. | Order witness |

### 08 · Route water through the assembly

**site.h_water** · Lane C · Independent review

Requires site.h_ledger, gate.j_route.

**Evidence**  paths · balance · wet_control

**Reject**  A dark seam appears with no source or flux.

| Card | One operation | Return |
|---|---|---|
| 01 · Emit one source | Inject a known amount at one documented mouth. Hold other emitters at zero. | Injection vector |
| 02 · Read local relief | Use the signed master and assembly tangent basis to locate a ridge, trough and exit. | Three sections |
| 03 · Follow the split | Transfer to admissible downhill neighbours. Record shedding at lips and deliberate drops. | One split trace |
| 04 · Measure storage | Compute uptake by eligible surface, remaining flow and named exits in common units. | Balance vector |
| 05 · Inspect the join | Sample before, on and after the module cut with one shared coordinate and a second partition. | Crossing profile |
| 06 · Remove or relocate | Disable the source, then move it to another port. Identify stale trails and distinguish prior dry residue. | Off and moved fields |

### 09 · Build contact and movement envelopes

**site.h_traffic** · Lane A · Independent review

Requires site.h_ledger, M11.

**Evidence**  contact · unused · route

**Reject**  Every handle and edge has identical bright wear.

| Card | One operation | Return |
|---|---|---|
| 01 · Choose the actor | Separate operator reach, trolley motion, walking route and historic service access. | Actor and episode |
| 02 · Sweep the path | Project actual contact shape and height range in the receiver frame. Exclude near misses. | Swept envelope |
| 03 · Check accessibility | Use both a blocked trajectory and an unobstructed approach. Record the first real contact. | Contact pair |
| 04 · Split mechanisms | Assign compression, polishing, abrasion and carried residue to their separate eligible layers. | Response calls |
| 05 · Preserve discontinuities | Stop a rub at an interruption or transfer to a newly contacted surface by a named port. | Stop witness |
| 06 · Close the route | Remove traffic, retain weather and compare wear in used and unused controls. | Contact-only difference |

### 10 · Deposit material across objects

**site.h_transfer** · Lane D · Independent review

Requires site.h_water.

**Evidence**  transfers · stock · landing

**Reject**  Rust grows independently on the brick receiving rusty water.

| Card | One operation | Return |
|---|---|---|
| 01 · Inventory the donor | Identify exposed metal, dust, soil or other mobile stock and its depletion rule. | Source coverage |
| 02 · Select the carrier | Bind rain, contact or gravity to a specific edge of the receiver graph. | Carrier ID |
| 03 · Estimate delivery | Allocate retained, transported, missed and exported fractions according to the declared model. | Transfer accounting |
| 04 · Check the landing | Project to the first valid receiver and test a gap, a shield and a disallowed backface. | Three destination probes |
| 05 · Resolve the material | Treat oxide residue as its own layer on the receiver. Preserve the substrate response elsewhere. | Owner masks |
| 06 · Delete the donor | Keep the carrier active, remove mobile stock and show which stain disappears and which moisture remains. | Donor isolation |

### 11 · Replace or clean an exact footprint

**site.h_renew** · Lane B · Independent review

Requires site.h_ledger.

**Evidence**  reset · new_units · boundary

**Reject**  Cleaning a wall silently replaces its physical geometry.

| Card | One operation | Return |
|---|---|---|
| 01 · Select intervention | Distinguish replace, repoint, patch, clean and overpaint. Pick one for the card. | Method and footprint |
| 02 · Retire old ownership | Transfer lineage to a new unit only on replacement. Preserve substrate identity for cleaning. | Lineage delta |
| 03 · Cut real boundaries | Rebuild returns, mortar, tool reach or patch thickness where the intervention changes section. | Relit cut |
| 04 · Erase eligible history | Clear only removable channels inside the footprint at the correct time. Keep buried layers separately. | Reset vector |
| 05 · Replay later episodes | Re-evaluate affected drainage or wear after the changed geometry. Track downstream consequences. | Recomputed descendants |
| 06 · Challenge a neighbour | Place an adjacent old unit under the same new storm. Compare its retained history and new response. | Paired units |

### 12 · Connect static loss to fragments

**site.h_damage** · Lane D · Independent review

Requires site.h_ledger.

**Evidence**  loss · fragments · collision

**Reject**  Rubble survives deletion of its parent defect.

| Card | One operation | Return |
|---|---|---|
| 01 · Name the source | Select an authored historical incident and mark its eligible substrate. Use an intact control if absent. | Event and owner |
| 02 · Cut the master | Measure the missing volume on the physical surface and retain an untouched comparison. | Section and volume |
| 03 · Expose the core | Derive one interior response from that section. Reject a dark painted hole. | Fresh interior |
| 04 · Account for loss | List retained fragments, material carried away and unresolved fines. Bound the visible subset. | Volume estimate |
| 05 · Find support | Place debris on verified receivers, test height and intersections and preserve traversable clearance. | Support contacts |
| 06 · Delete the event | Remove the loss and its dependent debris and dust. Verify collision, visibility and unaffected history. | Deletion test |

### 13 · Replay all episodes in time order

**site.h_replay** · Lane E · Human approval and independent review

Requires site.h_water, site.h_traffic, site.h_transfer, site.h_renew, site.h_damage.

**Evidence**  trace · controls · snapshot

**Reject**  Merging final textures ignores when the repair occurred.

| Card | One operation | Return |
|---|---|---|
| 01 · Load pristine state | Start with the actual install snapshot, stable inputs and independent random streams. | Input digests |
| 02 · Evaluate one tick | Gather the active hosts and contributors. Reject a source before installation or after retirement. | Tick trace |
| 03 · Apply the transition | Update masks, material owners, receiver geometry and descendants in event order. | Before and after state |
| 04 · Separate persistence | Disable active water while preserving prior deposits. Re-enable water and recheck repaired areas. | Off dry and wet fields |
| 05 · Rebuild from scratch | Compare full replay against an edit starting at the last unaffected checkpoint. | Output hashes |
| 06 · Inject a contradiction | Reintroduce the previous stain onto a replacement. Require a localized failure before accepting. | Failing trace |

### 14 · Resolve history through 03.2

**site.h_compose** · Lane D · Independent review

Requires site.h_replay.

**Evidence**  atlas · owners · clay

**Reject**  The rain and the old salt ring share one opacity slider.

| Card | One operation | Return |
|---|---|---|
| 01 · Resolve supports | Apply the replayed geometry to 03.1 and recheck relief before assigning a finish. | Clay and section |
| 02 · Resolve cover order | Separate occupied area from optical layers. Preserve buried stock for later removal. | Owner sum |
| 03 · Resolve the liquid | Bind stored water to allowed uptake and surface liquid to an independent interface term. | Uptake and film |
| 04 · Resolve fine shape | Retain consistent tangent directions and suppress relief already carried by geometry. | Residual slopes |
| 05 · Remove one cause | Mute pigment, surface film, dirt and subpixel detail independently under two lights. | Isolated passes |
| 06 · Pin the result | Record unlit channels and material response version for each receiver with a common coordinate frame. | Atlas manifest |

### 15 · Cut pages and verify borders

**site.h_partition** · Lane E · Independent review

Requires site.h_compose.

**Evidence**  grids · receiver · layout

**Reject**  A seam is invisible only at the native mip.

| Card | One operation | Return |
|---|---|---|
| 01 · Choose storage | Specify shared atlas, vertex field, instance values or local decal for each signal and its reconstruction. | Storage map |
| 02 · Anchor sample centres | Match texel centres and vertex endpoints in world space. Test a flipped tile. | Coordinate pair |
| 03 · Include neighbours | Generate halos before filtering, or read a continuous source. Keep normal bases consistent. | Filter radius record |
| 04 · Test two cuts | Split at a high-gradient wet path, then away from it. Compare shared edges and interiors against the reference. | Four joined pages |
| 05 · Inspect reduced views | Reproject two mip levels and subpixel phases including an oblique extreme. | Seam errors |
| 06 · Poison one border | Shift a copied edge and require a failure. Reopen the intended receiver after restoring it. | Negative readback |

### 16 · Detect spatial repetition

**site.h_repeat** · Lane F · Human approval and independent review

Requires site.h_compose.

**Evidence**  repeat · crops · blind

**Reject**  A recoloured chip repeats down the street.

| Card | One operation | Return |
|---|---|---|
| 01 · Register the search | Choose the player path, crops, visible size, offsets, reflections and distance bands before scoring. | Window plan |
| 02 · Isolate motifs | Extract wear or defect residuals independent of intended brick spacing and panel courses. | Residual field |
| 03 · Plant a duplicate | Copy one distinctive defect onto a second support. Record its transform away from the reviewer. | Secret pair |
| 04 · Find the clone | Search multiple offsets for normalized pattern similarity and submit the top candidates. | Ranked matches |
| 05 · Inspect continuity | Separate obvious duplicates from legitimate connected streaks, repeated typography and manufactured rhythm. | Adjudicated list |
| 06 · Repair at source | Change the smallest owning event or assignment. Rerun quiet controls and blind review on another route. | Recheck |

### 17 · Approve the assembly for dressing

**site.h_review** · Lane F · Human approval and independent review

Requires site.h_partition, site.h_repeat.

**Evidence**  comparison · verdict · rollback

**Reject**  An impressive close-up overrides an unreadable play view.

| Card | One operation | Return |
|---|---|---|
| 01 · Lock the plate | Align neutral relief, no cause, dry memory and active cause with the same camera and exposure. | Registered plates |
| 02 · Read near | Ask where the surface changed physically, and identify a false change that should be absent. | Near notes |
| 03 · Read at play distance | Time first recognition of the route cue and the target with dressing muted and restored. | Task observations |
| 04 · Read far | Check rest areas and silhouettes at the actual output resolution and display transform. | Distance notes |
| 05 · Choose the owner | Send local, shared, lighting and support errors to different source jobs. Record the minimum retest. | Return address |
| 06 · Limit permission | Name the assembly, allowed views, excluded uses and exact last-known-good inputs. | Scoped decision |

### 18 · Read back the assembled game build

**site.h_cook** · Lane E · Independent review

Requires site.h_review, K07.

**Evidence**  runtime · readback · capture

**Reject**  The local viewport passes while the cooked build drops an entire field.

| Card | One operation | Return |
|---|---|---|
| 01 · Pin the target | Record executable identity, renderer, quality tier, resolution and the approved source revision. | Build key |
| 02 · Reopen the receiver | Read back weights and surface location from the delivered asset. Compare the shared edges. | Receiver data |
| 03 · Exercise streaming | Approach, retreat, turn fast and revisit after eviction. Record timecode, mips and temporal instability. | Route capture |
| 04 · Check view parity | Test both client sides at the same position and state. Verify collision and line trace outcomes separately. | Paired traces |
| 05 · Profile the cost | Measure baseline and candidate over identical samples. Include worst affected view and resident texture cost. | Budget report |
| 06 · Reject a stale page | Replace a page in a test copy with an earlier revision. Confirm the detector catches it before release. | Failure record |

### 19 · Review the dressed sightline

**site.h_play** · Lane A · Human approval and independent review

Requires site.h_cook, K08, gate.j_receiver, yard.k_runtime.

**Evidence**  session · route · decision

**Reject**  One team can hide against a weathering patch.

| Card | One operation | Return |
|---|---|---|
| 01 · Preserve the layout | Compare movement and cover geometry digests with the locked graybox. | Layout comparison |
| 02 · Counterbalance views | Swap team, approach direction, pose and target order across participants. | Trial order |
| 03 · Inspect target acquisition | Record misses, false positives and first-seen time by viewpoint alongside the undressed control. | Observation table |
| 04 · Check the edge | Force a silhouette across a stain, a repair edge and a protected area. Verify no false opening. | Edge trials |
| 05 · Test motion | Use the approved camera speed and resolution range. Evaluate flicker and readability during tracking. | Motion record |
| 06 · Record exceptions | Escalate asymmetric effects or unresolved uncertainty. State where a human retest remains necessary. | Play decision |

### 20 · Transfer the method to a second encounter

**site.h_reuse** · Lane F · Human approval and independent review

Requires site.h_play, S05.

**Evidence**  reuse · second · audit

**Reject**  A new site is the same water stain shifted by one tile.

| Card | One operation | Return |
|---|---|---|
| 01 · Change the topology | Use a second assembly and independent history with at least one different blocker or support. | Second site |
| 02 · Reuse only evidence that fits | Check rights, substrate and scope before transferring any source or master. | Transfer log |
| 03 · Recompute site fields | Move a donor, remove a port and regenerate its actual descendants. | Dependency diff |
| 04 · Probe the original | Confirm the first site keeps its IDs, geometry and history when the second site changes. | Isolation test |
| 05 · Compare routes blind | Run the repetition detector across sites and test both player approaches at shipping scale. | Cross-site review |
| 06 · Return the decision | Name approved reusable rules, bespoke exceptions, known limits and a rollback point before S06. | Release input |

## 13 · Stock-specific instructions

Run these checks for each receiving family in the signed scope. The first pilot joins masonry and coated steel.

### Fired clay and mortar

- **Manufacture**  Store firing run, unit ID, bedding and replacement generation separately.
- **Reach**  Trace seepage over arrises and let the bed retain a different share. Exclude holes.
- **Intervention**  Replace a unit and its specified pointing envelope. Leave the old course readable on both sides.
- **Challenge**  Break the old salt band at a repair, then let fresh water cross it.

### Coated sheet steel

- **Manufacture**  Keep sheet lot, forming axis, primer, top coat and fixings distinct.
- **Reach**  Resolve an exposed donor and transfer to a sill below. Pooled water cannot penetrate intact sheet.
- **Intervention**  Replace a fastener without repainting the whole panel. Reset corrosion only on renewed parts.
- **Challenge**  Delete the exposed source while keeping rain and the receiver unchanged.

### Injection-molded housing

- **Manufacture**  Track mould family, cavity, resin and assembly orientation.
- **Reach**  Use UV exposure or grip contact in object space. Distinguish surface film from absorbed soil.
- **Intervention**  Exchange a grip and preserve the original fastener histories.
- **Challenge**  Mirror the assembly and check that finger contact moves with the grip.

### Woven fabric

- **Manufacture**  Store dye lot, panel grain, seam allowance and garment orientation.
- **Reach**  Transport moisture in rest coordinates. Resolve new contacts in the deformed pose.
- **Intervention**  A sewn patch owns its stitches and new wear. Preserve unaffected weave phase.
- **Challenge**  Bend across two poses and reject sliding dirt or wetness through a lining.

### Board-formed concrete

- **Manufacture**  Partition pours, formwork, ties and construction joints.
- **Reach**  Route from one tie hole and stop at a sealed expansion joint. Allow explicitly modelled drops.
- **Intervention**  Rebuild the spall lip and fill volume before repainting a patch.
- **Challenge**  Probe a concealed return and the adjoining intact pour.

### Layered wall plaster

- **Manufacture**  Identify backing, coats, trowel operation and paint generation.
- **Reach**  Allow dampness behind a lifted edge where supported. Keep surface flow separate.
- **Intervention**  Patch only the failed coats and carry the earlier boundary through later paint if visible.
- **Challenge**  Remove the leak and distinguish dried residue from loss of adhesion.

### Aggregate and bituminous pavement

- **Manufacture**  Use paving run, roller overlap and later saw cuts as placement keys.
- **Reach**  Route runoff by grade and wear by wheel paths. Preserve crowns and drainage channels.
- **Intervention**  Resurface inside the cut and recompute local drainage and road markings.
- **Challenge**  Shift the wheel path while preserving aggregate and painted boundaries.

### Sawn timber

- **Manufacture**  Track board, grain, sapwood, end cuts and treatment batch.
- **Reach**  Evaluate grain direction and exposed end uptake separately from a varnished face.
- **Intervention**  Replace one board and retain old nail evidence on retained supports.
- **Challenge**  Rotate the board without rotating world gravity or the entire stain field.

### Bedded sandstone

- **Manufacture**  Distinguish geological banding from quarry cut, dressing and installed orientation.
- **Reach**  Respect bedding and joint drainage. Resolve surface loss separately from transported minerals.
- **Intervention**  Register replacement stone and new tooling without resampling the whole course.
- **Challenge**  Delete a seam opening and inspect downstream changes under raking light.

### Heat-treated glazing

- **Manufacture**  Index pane, coatings, seals, frame and viewing side.
- **Reach**  Route beads on the correct face and preserve transmitted information through the clean area.
- **Intervention**  Replace the pane independently of frame staining and aged seals.
- **Challenge**  Switch sides and verify no dirt jumps between faces or obscures a protected view.

### Molded rubber

- **Manufacture**  Keep compound, contact patch, tread mould and mounting direction.
- **Reach**  Transfer grit only where actual compression or slip occurs. Move adhered material with the host.
- **Intervention**  Replace a tyre or seal independently of old marks on the fixed receiver.
- **Challenge**  Separate road residue from tyre history after a full rotation.

### Compacted gravel and soil

- **Manufacture**  Partition strata, compaction, inclusions and drainage boundary.
- **Reach**  Trace downhill transport into permitted sinks. Resolve tracks from actual contact width.
- **Intervention**  Reset churned soil only in the refill region and reroute later water.
- **Challenge**  Move a rock, check its shelter and test an unrelated trail for stability.


## 14 · Rebuild and receipt formats

### Reproduce the lab

Run from the root of a fresh extraction using Python 3.11 or later. Use the included requirements. Blender is needed for rendering. ImageMagick 7 is used only to produce the compact viewer and board. No installation of an engine is needed to run these local controls.

```sh
python -m pip install -r requirements.txt
python verify.py
python history/lab/check.py
python dot.py --inspect site.h_water
python dot.py --inspect site.h_replay
python dot.py --next
```

To reproduce the stock, run these commands in a working copy. The first two output folders must be new. Allow several GB of working memory for the intermediate grids. The supplied history/lab/inputs directory already contains the shader maps, four mesh sections, numerical proof and per-file digests. Use it directly in place of study-data for rendering without remanufacture.

```sh
python history/lab/stock.py study-stock
python history/lab/build.py study-stock study-data
python history/lab/check.py study-data
blender -b --factory-startup -t 8 --python-exit-code 1 -P history/lab/render.py -- study-data renders 1800 28 rain.wide dry.wide bypass.wide clay.wide rain.near dry.near bypass.near clay.near rain.foot dry.foot bypass.foot clay.foot
```

The last arguments are an explicit list of comparisons. A single rain.wide is sufficient for a smoke test. The scene is built in memory and writes the selected PNGs. For interactive Blender inspection, run the script without background mode and supply no comparisons after the sample count. The initial wall uses neutral clay and the camera is positioned inside the comparison loop, so a single named comparison is preferable for a ready-to-view scene. The wall is split at X 1500 and Z 700. Positions, normals and UVs use one source domain.

In a working copy only, substitute validated rerenders in history/lab/plates and the corresponding numerical data in history/lab/inputs. Regenerate the outputs using the following commands. The board needs Bash and DejaVu fonts. The viewer has no network dependency.

```sh
python history/view.py History-Lab-033.html
bash history/board.sh History-Study-033.png
python response/export.py
python history/export.py
```

The lab recipe is specific to this topology, size, crop, camera and event sequence. The replacement crop is a second mould run. Its five cells are merged through a declared transition. Editing the site to use a different domain also requires updating crop, sampling, camera, stamp and test bounds. The code does not parse arbitrary buildings or serve as a general 3D drainage simulator.

### File contracts

Each stage inherits DOT's exact evidence roles, separate reviewer, current pin, trial records, required human decisions and ordered card checks. All 03.3 cards require a pass. For an absent mechanism, submit the real negative, a separate positive tool control and the reason. The JSON files in history/forms have deliberately empty fields. They are not approval records.

| Stage and role | Format and automatic checks |
|---|---|
| h_brief and h_sources | Catalog checks apply at h_sources. Add the extra observation fields in history/forms to complete 01 observations. Allowed attribution values are observed, specified, measured and documented_absence. Use an accepted evidence kind from the question as well. The work list is available at h_brief. |
| h_contract · contract | JSON with site, tier, platform, renderer, camera, baseline, axes, mm and nonnegative budgets. Use one agreed definition of frame cost, residency, normalized seam difference, shimmer and absolute signal error. |
| h_hosts · hosts | JSON list of distinct host IDs with family, frame, integer born tick, exclusive end tick or null, and outgoing ports keyed by target ID. Use contact, fall, continuous or sealed. Cover exactly the configured site families. |
| h_ledger · ledger | JSON list in strictly increasing integer tick order. Serialize simultaneous causes by a reviewed tie rule. Include id, kind, owner, receiver, parents and persistence. Persistence is active, persistent, reset or absence. Parents must be earlier. A cross-host operation requires a nonsealed outgoing port. A fragment, residue, transfer or reset requires a parent. |
| h_water · balance | JSON with positive input and nonnegative retained, drained and outlet in common units. A dedicated positive test requires relative accounting error at most 0.000001. This is a numerical integrity constraint. |
| h_replay · trace | JSON with exact event_ids in order, ledger_sha256 and controls_sha256 bound to the submitted files. |
| h_replay · controls | NPZ containing the matched scalar challenge below. The actual site snapshot is a separate role. |
| h_partition · grids | NPZ containing a nonconstant normalized floating witness named truth and four two-dimensional pages a, b, c, d in lower-left, lower-right, upper-left and upper-right order. Increasing rows point up. Both sides own the same boundary sample. Reassembly must be exact. Include a crossing at both cuts in the first page. |
| h_repeat · repeat | JSON with at least two windows, seed_override_stable, planted_repeat_found and independent_context true, unexplained_repeats zero. Preserve actual crops and blind review separately. |
| h_cook · readback and runtime | NPZ with the decoded array alone. JSON binds that file and the grids by digest, matches target and site, checks normalized decoded error, four budgets, build label, client parity, collision and sightlines. Instrumentation and capture authenticity require external verification. |
| h_reuse · reuse | Same structured repeat record plus first, second and unchanged. The first must equal the contracted site. The second must be different. Additional roles carry the independent site and audit. |

**Matched scalar replay challenge**. All twelve planes must have identical 2D shape. Four boolean masks named reset, protected, eligible and edit each contain a positive and negative region. Eight floating planes named prior, memory, off, pulse, dry, rebuild, original and changed must be finite in [0,1]. Apply these to a deliberately isolated challenge, even where the actual site is clean.

- The prior plane has some earlier deposit within reset. Memory is zero inside reset, bit-identical to prior elsewhere and nonzero in the preserved control.
- Off and dry measure active water only and must be zero. Pulse reaches both renewed and older areas, skips prohibited and ineligible samples, and equals the independent rebuild.
- A planned change must alter at least one sample. The difference between original and changed must stay inside edit and outside protected. Include authorized downstream changes in edit before running the test.

The full wall proof uses a different set of raw diagnostics and a feathered boundary. Do not submit the lab NPZ for the production challenge. history/replay.py provides an ordered scalar composition helper and a registered crop detector. history/transport.py provides the projected transport example. Site teams must supply measured inputs, approved limits and actual decoded results.

**Review boundary**. The checks above validate selected numerical arrays and structured claims. Other evidence roles are checked for path, content identity, freshness and presence. A qualified reviewer evaluates the substance of those files, compares the candidate and planted defect and signs the decision. The planner does not certify capture provenance, evaluate artistic quality or run multiplayer clients.
