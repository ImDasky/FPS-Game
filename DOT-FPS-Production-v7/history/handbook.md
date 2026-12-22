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
