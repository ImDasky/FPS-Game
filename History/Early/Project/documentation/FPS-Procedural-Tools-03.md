> **Earlier edition, retained for research.** Paths, command examples and review rules refer to the original distribution. Use the root README and Physical-Surfaces-031.md for v2. All releases require the integrated planner.

# 03 / Procedural tool manufacturing

**Master dependency hierarchy for an original 20-player FPS**  
Production research, implementation notes and manufacturing cards · Revision 1.0 · December 20, 2026

**Start with this edit request.** Keep the doorway clear. Preserve the chipped brick I marked. Increase damage on the surrounding wall. Reduce the depth of every cut without moving a single one. Extend the wall by three brick lengths and tell me exactly which old marks changed.

This is the first job I would give DOT. Each sentence tests whether the artist retains control of a different decision. The tools needed to pass it are much smaller than a building generator. They are also useful when making a curb, a stair, a retaining wall or a concrete loading platform.

The principal output of this branch is an **editable operation with an explicit promise about what stays unchanged**. Branch 01 stores the grounds for a decision. Branch 02 makes a reusable shape, field, profile or sample. Branch 03 binds it to a surface, lets an artist change one property and proves which results changed. Finished materials and production kits can then depend on those interfaces.

> **Current disposition — study only.** The accompanying archive contains an original synthetic example, a Blender scene, numerical tests and a planning graph. It includes 117 checkpoint definitions across intake and 13 families. Several families are partial examples and two are specifications only. No actual depot was measured. No source image or commercial game content was imported. Artist approval, engine validation, a 20-player test and live DOT integration remain open.

Inside the companion archive the image is at `example/Depot-03.png`. Open `example/Depot-03.blend` to inspect the editable scene. Start with section 4 for the build sequence, section 6 for measured failures, section 7 for DOT orchestration and the manufacturing cards for the complete task list.

## 1. What actual teams did

The left two columns summarize public production material. The last column is a design decision for this project. The proposed staffing, task numbers, acceptance tests and measurements belong to this experiment.

| Source and locator | Publicly documented practice | Consequence for our pipeline |
|---|---|---|
| [Ubisoft, Far Cry 5, GDC session description](https://www.gdcvault.com/play/1025557/Procedural-World-Generation-of-Far) | The team needed automated large-area population and much finer local adjustments. Their tools covered biomes, terrain textures, water and cliff forms. | Every generator gets a bulk edit and a local exception test. A change to one bay must not scramble the next bay. |
| [Delta Force, GDC 2025, biome presets](https://media.gdcvault.com/gdc2025/Slides/Jiao_Hang_Delta%2BForce%2BPerformant.pdf#page=50) and [hand placement](https://media.gdcvault.com/gdc2025/Slides/Jiao_Hang_Delta%2BForce%2BPerformant.pdf#page=54) | Presets combine terrain, vegetation, decals and effects. Designers can retain substantial hand-placed vegetation while procedural rules fill nearby detail. The talk also covers placement validation and quality-dependent density. | Separate fixed gameplay structure, hand-authored landmarks and generated secondary dressing. The same pattern works on a doorway. |
| [Red Storm, The Division 2, Substance Player and scripting sections](https://magazine.substance3d.com/the-division-2-how-to-leverage-the-entire-substance-toolset-for-aaa-game-production/) | A reusable grime graph for modular buildings used geometry information including position and world normals. Artists could tune outputs. Scripts helped find missing graph references. | Give a wear tool actual host data. Publish controls and dependency checks with it. Test a second host. |
| [CD Projekt Red, Cyberpunk 2077, material library and microblends](https://www.adobe.com/products/substance3d/magazine/cyberpunk-2077-a-world-full-of-substance.html) | Coarser placement masks worked with finer height and normal data to give material boundaries detail. Reusable templates could be updated. | Preserve the decision about where damage occurs independently from the resolution used to shade it. |
| [Epic, City Sample, procedurally populated city](https://dev.epicgames.com/documentation/unreal-engine/city-sample-project-unreal-engine-demonstration?lang=en-US) | Houdini generates an intermediate point cloud. A project-specific Unreal rule processor uses it to create instances. | Make an inspectable placement table before creating geometry. An engine adapter can consume it later. |
| [Guerrilla, Horizon Zero Dawn, procedural placement](https://www.guerrilla-games.com/read/gpu-based-procedural-placement-in-horizon-zero-dawn) | Artists authored placement rules through a graph. GPU logic populated the world around the player. | Explicitly choose when a rule executes. For a small competitive map, start with offline generation for static structure. Qualify runtime generation by need and measured cost. |

For implementation, [SideFX TOPs](https://www.sidefx.com/docs/houdini/tops/intro) describes dependency-driven work items and [Wedge](https://www.sidefx.com/docs/houdini/nodes/top/wedge.html) describes varying attributes over multiple items. [Adobe parameter presets](https://experienceleague.adobe.com/en/docs/substance-3d-designer/using/substance-graphs/manage-parameters/parameter-presets) illustrate saving useful exposed settings. These are good models for DOT's work queue and artist presets. The included Python implementation runs independently of those products.

### Decide whether the operation deserves its own tool

Record a real edit and its manual cost, including repairs. Try the existing library and stock operations first. A one-off hero detail can remain hand placed. A repeatable operation earns a separate interface when it has independent users, an expensive recurring edit, a clear failure condition or a separate data owner. A low-level arithmetic operation can stay inside its parent.

Estimate the number of edits needed to recover the investment using build and maintenance time divided by the difference between manual and assisted time per approved edit. Include review, failed variants, cleanup and artist intervention on both sides. If the denominator is zero or negative, the value must come from a demonstrated quality or risk benefit. Leave this figure unknown until the first timed trial.

## 2. Turn reference records into tool inputs

For every exposed control, keep the question ID, source ID and revision, evidence region, scale, units, uncertainty, permitted use, any transformation, decision owner and downstream test. Choose one basis for each claim. A measured dimension can supply a physical input. A photograph without scale can establish topology or relative placement. A designer can specify a fictional dimension. Mark the distinction in the recipe record.

**Separate three kinds of dependence.** An upstream file can supply bytes used in production, evidence for a design judgment, or a comparison held back for review. Store those relationships separately. Source withdrawal should identify exactly what needs rebuilding, reconsideration or replacement in the comparison set.

| Reference or question | What DOT requests | Where the answer enters | State for the supplied depot |
|---|---|---|---|
| Q04, R01 | Joint convention, unit pitch and a second dimensioned run | Grid, face inset, repeat and terminal rules | Q04 requires review. R01 is missing. The study uses a 200 × 100 mm pitch. |
| R02 | Two independent areas with intact and damaged populations, plus scale | Inclusion probability, spatial correlation, frequency by edge class | Missing. The example probability is a chosen test input. |
| R03, R04, R05 | Section, relief datum and annotated eligible face boundaries | Host geometry, sign, support tests and masking | Missing. Straight rectangular hosts are assumed. |
| Q06, R07 | One identifiable break seen frontally and obliquely, a scaled depth profile and intact neighbor | Stamp shape and physical amplitude | Missing. The analytic branch 02 shape is reused. |
| Q08, R08 | Linked overview and detail of the same trace with verified source, path and interruption | Weathering routes and breakup | Missing. Two synthetic source positions drive a visual study. |
| Q01, Q02 | Canopy junction and compatible entrance construction | Trim, attachments and structural relationships | Both require review. The dressing is an original design. |
| Q07 | Controlled clean reflectance sample and processing record | Consumer material calibration | Missing. Colors and response in the scene are illustrative. |
| Q10 | Matched project-camera playbacks with and without a target | Visibility and release decision | Missing. The Blender view cannot supply this evidence. |
| Q09, Q11 | Eligibility and permitted use of third-party bytes | Asset ingest only when such inputs are used | The demonstration uses no external texture bytes. |

**Concrete return to branch 01.** To replace the synthetic chip frequency, photograph or survey eligible independent runs under the applicable acquisition permissions. Record total eligible edge length, counts by edge type, intensity, excluded regions and confidence. Identify intact controls under comparable exposure. If one run is used to fit the rule, reserve another for comparison. Do not count multiple views of one wall as independent sites.

Derive density using the right denominator. A fixed probability per eligible brick and a rate per meter of eligible edge describe different populations on half bricks. For a homogeneous independent-event model with rate λ per meter and eligible length L in meters, a possible probability of at least one event is 1 − exp(−λL). Check whether clusters, wall height, corner exposure or repeated impacts invalidate that assumption. The study deliberately uses one candidate per host with a constant probability.

**What the local planner reads.** It imports a copy of the branch 01 register and branch 02 planner, adds the existing R questions in memory and resolves just the chosen dependency set. The depot asks for seven branch 02 families. Ten primitive questions remain open, with four additional context or gameplay checks. Withdrawing S04 moves Q04 from review to a gap. No record in the original system is changed.

## 3. The exact dependency hierarchy

The numbers are stable addresses. Evaluate the dependency arrows to decide the order. A restriction on where something can be placed must exist before placement. This is why 03.05 precedes 03.02 for this job.

```mermaid
flowchart TD
    A["01 · Evidence"] --> B["02 · Primitives"]
    B --> L["03.01 · Layout"]
    L --> M["03.05 · Masks"]
    L --> P["03.03 · Profiles"]
    L --> H["03.04 · Height"]
    M --> S["03.02 · Scatter"]
    S --> C["03.07 · Chips"]
    S --> W["03.08 · Runoff"]
    H --> C
    P --> T["03.10 · Assembly"]
    C --> V["03.09 · Blending"]
    W --> V
    V --> X["03.12 · Bake"]
    T --> X
    X --> Q["03.13 · Verify"]
```

This diagram shows the main flow of the depot job. The machine graph also keeps the direct dependencies on layout and masks. The weather card uses the shared distribution conventions for source lanes. It does not take brick chip positions as drainage points.

| Request | Included operations | Distinct branch 03 checks |
|---|---|---:|
| Layout only, target 01 | Intake, layout, bake, verification | 37 |
| Damage only, target 07 | Intake, layout, ownership, distribution, height, fracture, bake, verification | 69 |
| Depot | Damage plus profiles, weathering, blending and assembly | 101 |
| Entire catalog | Depot plus microstructure and organic tools | 117 |

In the general graph, 03.09 includes any selected 03.06, 03.07 and 03.08 effects. Export joins terminal producers once. Verification follows the export. A new topology or consumer can require extra primitives. For instance, introduce branch 02 aggregate or machining traces when a brief actually calls for those controls. The current example does not require them.

**Commission the smallest independently testable operation.** Freeze the local axes and host ID scheme first. Let the layout tool produce a single full face, then a partial one, a staggered pair, two rows, an opening and finally the full bay. This ordering gives a failed fit a specific owner. A large facade should never be the first place that the team learns the joint was counted twice.

## 4. The production exercise, down to one chip

### 4.1 Author the control case

1. Establish X across the facade, Z upward, positive Y into the wall and the origin at the lower left of its front plane. The numerical recipe uses millimeters. Divide by 1,000 at the Blender boundary.
2. Freeze a 4,800 × 3,400 mm test wall and a 2,000 × 2,400 mm opening beginning at X = 1,400 mm. Reserve left, right and header slabs. The proposed proxy is 220 mm deep. Record the opening and proxy independently of rendered brick depth.
3. Lock a 120 mm quiet band on the wall around the opening. Add the sign region from (3,610, 1,560) to (4,520, 2,240) mm. These constraints suppress cut, exposure and runoff. They do not suppress base tones, hardware or all visual variation.
4. Choose a 200 × 100 mm pitch. Inset each side by 5 mm for a 10 mm joint between neighbors. A full face measures 190 × 90 mm. A half face measures 90 × 90 mm.
5. Shift alternate rows by half a pitch. Intersect each candidate with the wall and opening before applying the joint inset. Generate keys from uncut row and column. Record the surviving rectangle separately. The tile at a boundary can keep its identity even when its dimensions change.
6. Verify area accounting before insetting. The rectangular wall has 16.32 m² of frontal area. The opening removes 4.80 m². The resulting 11.52 m² must equal the sum of all clipped cell areas including joint allowances. Fractional pieces explain why the example contains 605 faces for 576 full-pitch equivalents.

### 4.2 Generate a placement table

For each host, identify its legal upper edge and propose one position. Derive independent values for position, inclusion, orientation, size, tint and setback from the seed, key and named stream. The key is local to a bay. Store the bay identifier with every exported table. The example hashes the seed and local cell key. Two identical bays with the same seed repeat. Assign deliberately different persistent seeds to adjacent bays and test the repeat over an actual run.

Keep at least 30 mm from each raw end. Conservatively test a 48 × 21 mm envelope around and inward from the upper edge. A center that misses a sign by 1 mm is inadequate if its full shape can cross the sign. The envelope is a bound for this stamp. A wider replacement must revise the bound and retest all hosts.

| Decision, in priority order | Action |
|---|---|
| Same host pinned and suppressed, stale host, invalid control or pin crossing protection | Reject the recipe with the affected key or reason. Never move the pin silently. |
| Generated support crosses a protected region | Keep the host and record the rejected event. |
| Artist suppressed the host | Keep the host and no event. |
| Artist pinned a legal event | Preserve position, flip and size. The host supplies the upper Z. |
| Ordinary candidate | Compare its persistent rank with the wear probability. |

In the default build, 91 hosts were protected, one was suppressed, one was pinned, 101 were selected by probability and 411 fell below the inclusion requirement. The resulting 102 events can be rebuilt from the recipe and verified against the saved placement table.

### 4.3 Trace one event through the system

The key `GATE-03 / r015c004` selects a staggered host in row 15. Its raw X interval is 900–1,100 mm. The face runs from 905 to 1,095 mm and ends at Z = 1,595 mm. The artist pinned X = 1,020 mm, a mirrored orientation and scale 0.977. Its conservative support runs from X = 996 to 1,044 mm and Z = 1,574 to 1,595 mm.

Read the 31 mm nominal length and 12 mm inward reach from the branch 02 chip definition. Transform a sample to local coordinates along and into the edge, mirror the tangent if requested, then divide both coordinates by the event scale. Evaluate the branch 02 analytic shape. Multiply its unitless magnitude by the event scale and the chosen depth. A 4 mm setting gives this particular event an upper bound of 3.908 mm.

Store positive removed depth divided by 6 mm. Use the maximum where duplicate cuts coincide. Restrict cuts to legal face area. Compute exposure by a smooth transition over the first 0.6 mm of removed depth. This is an artistic test response. Zero cut must give zero exposure. Do not infer dust, fresh wetness or impact history from that scalar.

### 4.4 Make weather a different operation

The fixture places two drainage sources along the wall top. Each creates a broad path and three thinner parallel strands with independent offsets, width and length. A small lateral drift breaks symmetry. Shape broad attenuation before adding a shared, physically scaled variation field. Clip at protected regions and voids. Save stain strength separately from removed material.

An actual runoff tool needs linked drain geometry, alternative flow at obstacles, material absorption and site evidence. Here the paths are synthetic. Clipping the field can allow a trace to reappear below an exclusion. The decorative pipes and input source positions are independently authored. Do not describe this example as fluid simulation or evidence of water damage.

### 4.5 Hand the result to a consumer

The Blender adapter builds the three backing slabs and a combined beveled brick mesh, creates a front projection, assigns illustrative clay and paint variants and adds the entry frame, canopy, pipes, service box, sign and guards. It checks the aperture against the brick source rectangles and other objects' evaluated bounds. It embeds three numerical maps. The chipped edges use shader bump. Geometry remains intact at those marks.

The default scene is a presentation fixture. Inspect the front and oblique views, then remove the sign, light and painted stripe to judge whether the underlying construction carries the quality. A good looking scene can mask a poor reusable tool. Test the bare tool first and compare dressing separately.

## 5. The contract DOT should enforce

### Artist controls

| Input | Accepted domain for this fixture | Allowed consequences |
|---|---|---|
| Wall span and height | Width 3,200–7,200 mm on 200 mm steps. Height 2,900–4,400 mm on 100 mm steps. | Host topology, world coverage, assembly and proxy may change. Review clipped hosts individually. |
| Clear interval | Aligned left and right edges, at least 1,000 mm returns and 1,200 mm width. Height at least 2,000 mm with at least 600 mm above. | Rebuild the structural layout and review visibility and traversal. |
| Quiet margin and custom rectangles | 0–300 mm margin. Ordered rectangles inside wall bounds. | Suppress affected events and clip weather. A conflicting pin stops the job. |
| Seed | Integer from zero through 2³¹ − 1 | Recompute generated event choices, color variation, setbacks and weather. Respect explicit edits. |
| Wear | 0–1 inclusion probability | Compare each stable rank to the new threshold. A higher value retains lower-density selections on unchanged legal hosts. |
| Depth | 0–6 mm | Cut magnitude and associated exposure may change. Preserve event positions and the coverage proxy. |
| Runoff and drains | Strength 0–1, up to 16 source positions within the span | Regenerate the stain signal. Preserve unrelated material identity and chip data. |
| Pins and exclusions | Unique surviving host keys. Pin specifies X in mm, flip and scale from 0.64 to 1. | Suppression affects one event. A pin retains the stated attributes even when probability is zero. |
| Bake resolution | 160, 320, 480 or 640 pixels/m | Recompute samples from physical coordinates. The host and event tables are invariant. |

These bounds describe the numerical exercise. The trim and signage have been visually reviewed only for the supplied example. Approval for other spans requires a fit test. In production, record whether every location uses normalized host coordinates, a socket, absolute world coordinates or a separate authored transform. The example fixes X in the bay and takes Z from the brick. Arbitrary pivots, mirrored bays and rotated surfaces need separate rules.

### Consumer data

The seven default PNGs are 16-bit linear grayscale data. U increases with X, the top row corresponds to high Z and samples are at texel centers. The default bake is 1,536 × 1,088. The scalar archive is a working set. Create target-specific packed formats only after actual import tests.

| Signal | Definition and use |
|---|---|
| solid | Wall slab coverage independent of joints. Use the geometry table for exact physical bounds. |
| face | Brick face occupancy after joint inset. Keep the stable cell identity in JSON. |
| quiet | Protected part of solid coverage. It governs the named effects only. |
| cut | Front-face removed depth divided by 6 mm. Inverted bump in the preview. |
| exposure | Unitless interior blend weight derived from cut. |
| stain | Unitless synthetic deposit influence. The preview modifies color. |
| tint | A normalized preview of nine per-brick assignments. The Blender material index reads the host record directly. |

A continuous mask, coverage and an integer identity respond differently to filtering. Never interpolate an ID to choose an owner. Decide if a particular mask represents a binary test at a point or fractional coverage over a pixel. When averaging a nonlinear exposure response, evaluate it at each subsample before averaging. Applying the response to averaged depth can produce a different result.

## 6. What failed, how it was isolated and what passed

The first problem was an incomplete artist override. An early pin kept X but inherited a fresh flip and scale from the changed seed. A visual review of the whole wall could easily miss it. The corrected record preserves all three attributes. The regression test compares the complete event across four alternate seeds.

The second problem was a mistaken expectation about locality. Extending the right end by 600 mm makes two previously clipped event hosts full-width. Their generated positions should be recomputed within the newly available interval. The test now compares old and new rectangles before judging drift. Only `r013c023` and `r025c023` changed among previously selected hosts.

### Baseline and controlled edits

| Edit | Faces | Events | Original events retained exactly | Observed outcome |
|---|---:|---:|---:|---|
| Default | 605 | 102 | 102 | 1,838 pixels of nonzero center-sampled cut. |
| Bake at 160 or 640 pixels/m | 605 | 102 | 102 | Same physical choices. Pixel counts and signal strength vary. |
| Depth from 4 to 1 mm | 605 | 102 | 102 | Only cut and exposure changed. |
| Runoff set to zero | 605 | 102 | 102 | Only stain changed. |
| Wear from 0.215 to 0.65 | 605 | 336 | 102 | Additional events nested around the originals. |
| Seed from 731 to 732 | 605 | 111 | 1 | The pinned event survived exactly. |
| Extend width to 5,400 mm | 707 | 122 | 100 | Two existing event hosts resized. |
| Suppress one more host | 605 | 101 | 101 | Exactly one event removed. |
| Wear, depth and runoff zero | 605 | 1 | 1 | Pinned record persists. No visible cut or deposit. |

The probe runs 144 coordinate cases from four seeds, four probabilities, three depths and three resolutions. It checks stable placement across depth and resolution and invariant proxy slabs. Separately, ten complete numerical cases generate all seven channels. One default Blender scene was rendered. Its report covers 124 objects and 605 brick rectangles. These are different kinds of evidence.

### The failure a stable placement table missed

A high resolution sample can still land on the wrong side of a sharp step. Many events in this wall line up at equal row heights. A common sample offset can systematically miss the deepest band of multiple chips, or overcount that band. Increasing resolution alone gave a nonmonotonic result.

The experiment integrates removed depth over the front face. Multiplying depth in mm by sample area in mm² gives a diagnostic in mm³. This is a mathematical measure of the relief signal. No solid volume was cut from the Blender mesh. The independent finer-grid estimate samples one analytic stamp every 0.025 mm and applies each event's cubic scale factor, since both lateral lengths and the amplitude scale together. Non-overlap and full containment make that sum applicable to this fixture. Halving the interval from 0.05 mm changed the estimate from 30,791.113 to 30,791.128 mm³.

| Pixels/m | Sample width | Center-sampled error | Area average error after 16-bit encoding |
|---:|---:|---:|---:|
| 160 | 6.250 mm | −25.484% | −0.0152% |
| 320 | 3.125 mm | −22.606% | −0.0042% |
| 480 | 2.083 mm | +15.382% | −0.0018% |
| 640 | 1.563 mm | +5.658% | −0.0010% |

The candidate samples a 10 × 10 lattice per intersected texel, only around each local support. It stores separately averaged depth and exposure. The tests read the actual encoded depth files back. The two map versions are kept separate in the archive. The Blender preview uses the original center-sampled maps. For a visual A/B trial, duplicate the scene and replace both matching 320 maps in the copy. Keep color management, camera, lights, bump scale and all other properties fixed.

**Limit of the correction.** The area result preserves this total to within 0.02% in the supplied cases. The grid steps align favorably with the designed joint heights. It remains possible to preserve the total while blurring a sharp edge, producing a halo at a joint or losing a small chip entirely. A coverage texel may straddle a boundary even when its center falls in mortar. Keep coverage and ownership separate. Before approval, offset sample phase, rotate the host, test additional stamp sizes and compare per-event peak, contour, grazing highlights, mips and motion at the target camera. Do not use a single scalar to certify visual quality.

## 7. How DOT should run six workers

DOT owns selection, the queue, dependency decisions and merge authority. Each worker receives a bounded write location, a frozen input revision, an expected comparison and a stopping condition. The letters designate proposed responsibilities. There is no verified DOT API or live worker dispatch in the companion kit.

| Seat | Creates | Explicit prohibition | Independent review |
|---|---|---|---|
| A · Layout and ownership | Pitch, keys, face partitions and exclusions | Do not change a clearance to improve fit. | Review B's rejected and retained candidates. |
| B · Distribution and organic tools | Candidate locations, ranks, stream labels, density and growth rules | Do not bake a particular material into the selection. | Review whether the same selection survives D's edits. |
| C · Geometry and relief | Sections, reference planes, proxy description, modular joins | Do not change gameplay bounds for decorative wear. | Audit A's fit on a partial host and return. |
| D · Surface effects | Damage, weather, layer ordering and blend controls | Do not compensate for a stale host by repainting the result. | Check E's decode orientation and physical depth. |
| E · Evidence and export | Register lookup, primitive revisions, packaging and isolated rebuild | Do not grant a missing source or review decision. | Trace actual dependencies for C's output. |
| F · Verification | Withheld fixtures, regression analysis, independent art comparison and disposition | Do not tune a generator against the withheld test during evaluation. | A lead or separate reviewer signs off the decision. |

### A plausible first sequence

1. DOT commissions the change request. E checks Q04 and R01. F reserves the malformed and changed-host fixtures. In a study, mark assumptions and keep experimentation in a separate workspace. Production starts with current released inputs.
2. A emits one full unit and one half unit. C checks the dimensions. DOT freezes the host schema and one representative aperture. No one is allowed to fill a missing field with a guessed unit.
3. Once the layout is stable, A authors mask logic and C prepares height and geometry in separate work packets. B can design exclusion tests against the frozen fixtures. Only run real distribution after selection semantics are settled.
4. B submits host decisions without pixel data. D checks a handful of accepted, suppressed and boundary cases, then requests a change in density. Keep the same stream keys in both runs.
5. D builds one chip consumer and a separate weather pass. C assembles the proxy and trim. E tests a numeric ramp before taking their files. F independently predicts which signals each edit may change.
6. E joins the selected terminal outputs and rebuilds in isolation. F compares identities, spatial change, resolution and actual appearance. DOT routes each failure to the earliest affected operation and submits only the revised dependency set for review.

The sequence describes real work and preparatory tests. The supplied scheduler is conservative. It proposes one eligible checkpoint per role, processes intake in order and waits for the selected branch 02 bundle before production operations. Run a narrower target to avoid unrelated holds. A production system can relax a bundle dependency after it can identify the exact files consumed. Independent design studies can proceed in the meantime.

### Example worker assignment

| Field | Value |
|---|---|
| Operation | 03.02.08, challenge locality of edge-event placement |
| Read | Frozen host rectangles, protective geometry, per-host seed policy, one pinned event, one suppressed event and a fixed depth |
| Write | A candidate placement table and a difference report under a unique attempt directory |
| Success | A wear increase preserves every previously selected legal event. One suppression deletes exactly one. Reversing evaluation order preserves all choices. |
| Rejection | Any unexplained change in location, scale, orientation, protected area, proxy or unrelated appearance |
| Return | Input fingerprint, changed keys and reasons, smallest failing recipe, verification commands, duration, peak memory if measured, deviations and work left untested |
| Stop | A missing key after a structural edit returns to A for migration. An illegal pin returns to the owner. A changed probability model returns to the evidence brief. |

**Repair procedure.** Preserve the failing revision. Minimize the example to one host or one changed field. Classify the fault as source, primitive, operator, representation, consumer or review. Change a single responsible input and rerun both the new regression and prior controls. If the same defect recurs after the proposed fix, give the archived counterexample to a different reviewer before spending another generation pass. Never bury a failed fixture by rerolling the seed or deleting the affected host.

### What the code actually enforces

The planner produces work orders, prerequisite keys, branch 01 follow-ups, upstream counts, proposed ready work and pending receipts. Accepted entries require distinct author and reviewer strings, an artifact, revision, decision record, acceptance flag and current input fingerprint. The final disposition also requires a human flag. A changed job recipe conservatively invalidates the bundle. A changed upstream record affects downstream eligibility. The numerical edit tests separately measure which visible results should stay fixed.

An input fingerprint in a local JSON file does not authenticate an approval. The review system must verify the files, reviewer identity, use permissions, consumer scope and actual evidence. The planner and generator run separately. The generator can create a study at any time and has no publication command. The current depot has zero accepted production receipts out of 219 branch 02 instances. The archive's test of a fully scheduled graph uses temporary mock records in memory.

## 8. Acceptance for a competitive FPS

**Stage one, numerical and authoring.** Verify cases at zero, nominal and maximum settings, conflicting and orphaned overrides, a host edit, order reversal, accidental write into the opening and a stale source. Reopen the candidate without the original build directory. Record exact files and costs. All 20 included automated tests passed in the recorded environment.

**Stage two, art review.** Use the same unobstructed camera path for a bare wall, dated reject, proposed baseline and proposed correction. Lock exposure. Compare silhouette and major value groups at encounter distance, material separation at a mid distance, and chip scale, joins, contact and reflected highlights close up. Ask a reviewer unfamiliar with the generator to identify repeated marks and visual competition with the target. Report image coordinates or clip times. Changing presentation lighting is a separate revision.

**Stage three, engine intake.** Confirm the project units and axis conversion using a ruler and one asymmetric ramp. Check normals, data color space, sampler, padding, compression, mip behavior and collision after cooking. Compare point and area maps under identical movement. Keep the protected gameplay proxy independent of material detail. The example has no packaged engine asset or validated collision mesh.

**Stage four, play.** Test the doorway from both directions with representative standing, crouched, sprinting and aiming views. Replay identical target-present and target-absent paths at three agreed ranges and multiple quality levels. Compare the first visible target frame, apparent cover, actual collision, authoritative line of fire and ability to read the silhouette. An unwanted one-sided visibility advantage blocks that use even if the art is otherwise excellent. Set the thresholds with the gameplay and art owners before comparing variants.

**Stage five, cost and scale.** First time a single bake and a manual equivalent. Then build a representative encounter, measure the incremental rendered client cost and memory on each selected hardware tier, and exercise a 20-connection match with relevant motion and effects. Track server frame times separately from the rendered client. Static surface edits generally need local art checks first. Revisit authoritative collision and visibility whenever those inputs change. Do not assign universal triangle, draw-call or frame-time budgets merely from lobby size.

**Release decision.** Record the allowed uses, origin, working version, costs, limitations, tests and restore path. Preserve the prior approved revision. A change to units, axis, key scheme, stream mapping or channel meaning requires an explicit migration and comparison. A local sign correction should stay local. A withdrawn primitive must identify all consumers of its revision and hold the affected results.

## 9. The next hard test

Give a fresh operator a loading-platform step using the same branch 02 chip. Require a different local frame, a returned corner, one no-wear strip, two deliberate marks and one late length edit. Ask them to complete it with controls and documented interfaces. Keep a manual control for repair time and appearance. The present front-plane code will need a surface-frame adapter. That is the point of the test.

If the placement rule survives and only the adapter changes, the library has a reusable tool. If the operator must edit placement logic for every corner, identify which assumptions belong to a host adapter. Only after that trial should the team decide how broadly to adopt this tool in the material and modular libraries.

---

## Manufacturing cards · complete checkpoint index

The following cards are generated from the same definitions as the planner. A check describes a required piece of evidence. Adjacent checks can be completed in one assignment. The index is a proposed production design. A prototype covers selected operations on the test wall. A bounded example exercises part of a family. Specification-only cards describe future work. No label implies full release.

### 03.00 · Tool commissioning

**DOT with E and F** · Shared procedure  
**Input operations** — New brief  
**Primitive families** — Inherited from selected job  
**Output** — A single named edit with an acceptance case

| Check | Work | Evidence to return |
|---|---|---|
| 03.00.01 | **Name the repeated operation** — Identify two consumers or a costly edit that justifies a tool. Time one manual baseline first. | Example input pair and one change request |
| 03.00.02 | **Describe the invariant** — In one sentence say what must survive every edit. Identify the gameplay, visual and source owners. | Protected geometry, timing and output list |
| 03.00.03 | **Resolve branch 01** — Request observed facts, measurements or a signed design assumption. Check use scope and revision per claim. | Reference questions with status |
| 03.00.04 | **Resolve branch 02** — Bind the smallest compatible primitive interface. Verify pivot, orientation, physical domain, range and border. | Pinned dependency record |
| 03.00.05 | **Choose the execution site** — Compare offline bake, editor generation and runtime generation. Prefer the cheapest stage that supports the requested edit. | Site choice with latency and platform reasons |
| 03.00.06 | **Specify controls** — Expose intent, units, valid range, default, failure behavior and invalidation for each input. Keep implementation constants private. | Editable recipe and validation examples |
| 03.00.07 | **Separate authorship** — Define protected regions, authored exceptions, procedural defaults and rejected conflicts. Give each write target a single owner. | Override precedence and ownership table |
| 03.00.08 | **Freeze adversarial fixtures** — Keep an empty, smallest, ordinary, changed-host, extreme, malformed and held-out case. Reserve comparisons before authoring. | Verifier-owned fixture manifest |
| 03.00.09 | **Plan staging** — Choose candidate path, review revision, known working version and rollback. Determine limits for time, memory and output count. | Bounded work packet |

### 03.01 · Pattern and layout

**A** · Prototype  
**Input operations** — 03.00  
**Primitive families** — 02.01  
**Output** — Coordinates, unit boundaries and stable identities

| Check | Work | Evidence to return |
|---|---|---|
| 03.01.01 | **Read the datum** — Resolve a common origin and tangent axes. Document any origin rebasing and negative coordinates. | Origin and axis control |
| 03.01.02 | **Separate pitch from face** — Compute module pitch, joint allowance and actual face size separately. Check the unit to engine conversion. | Dimension worksheet |
| 03.01.03 | **Resolve the repeat** — Derive parity, phase and minimum repeat. For a finite assembly define end treatment explicitly. | Valid and rejected layouts |
| 03.01.04 | **Reserve persistent keys** — Derive the key from the owning bay, row and uncut column. Avoid dependence on list order. | ID map including boundary pieces |
| 03.01.05 | **Subtract openings** — Clip the unit interval to solids before insetting joints. Specify behavior for tiny remnants and unsupported cuts. | Clipped interval table |
| 03.01.06 | **Build local coordinates** — Preserve the original cell coordinates as well as the surviving face rectangle for partial units. | Full and clipped unit probes |
| 03.01.07 | **Check topology** — Compare occupied area against the footprint less openings and joints. Reject duplicate IDs and unintended bridges. | Coverage and exclusion report |
| 03.01.08 | **Edit one dimension** — Extend the right edge by three pitches and inspect every old key. Identify which hosts actually changed. | Host-by-host difference record |

### 03.02 · Distribution and scattering

**B** · Prototype  
**Input operations** — 03.01, 03.05  
**Primitive families** — 02.02  
**Output** — Persistent candidates with decisions and reasons

| Check | Work | Evidence to return |
|---|---|---|
| 03.02.01 | **Define the domain** — Give each candidate a host, stable key, physical footprint and optional source group. Set a maximum per host. | Candidate table |
| 03.02.02 | **Assign random streams** — Give inclusion, center, size, turn and tint separate labels. Version the mapping from seed to value. | Stream dictionary and fixed-value tests |
| 03.02.03 | **Define density** — Separate probability, population cap and spacing. Pick either an expected proportion or exact count and declare the trade-off. | Density contract with empty and full fixtures |
| 03.02.04 | **Compute rank** — Evaluate at stable host coordinates. Do not advance a shared stream when a neighbor is edited. | Score repeatability and order reversal |
| 03.02.05 | **Apply exclusions** — Check footprint against protected geometry. Reject contradictions with authored placements before producing work. | Candidates grouped by rejection reason |
| 03.02.06 | **Resolve conflicts** — For variable footprints, use deterministic tie breaks and check neighboring cells across a boundary. Restrict to one per cell when that suffices. | Pairwise or partition proof |
| 03.02.07 | **Persist the result** — Write host, position, orientation, size, seed version and decision before rasterization or instancing. | Reusable placement table |
| 03.02.08 | **Challenge locality** — Change one exclusion, a seed and the requested density independently. Inspect retained elements and count collateral edits. | Locality and nesting report |

### 03.03 · Geometry and profile construction

**C** · Bounded example  
**Input operations** — 03.01  
**Primitive families** — 02.03  
**Output** — Swept or extruded parts plus dimensional controls

| Check | Work | Evidence to return |
|---|---|---|
| 03.03.01 | **Choose the section** — Identify visible contour, highlights, contact and collision. Use a box for a simple interval or a named profile for a sweep. | Section ID and use restrictions |
| 03.03.02 | **Normalize the local frame** — Set forward, up, outward, handedness and start pivot. Convert units once at the tool boundary. | One-meter witness and flipped-profile case |
| 03.03.03 | **Build the guide** — Order endpoints, resolve reversals, check singular tangents and retain meaningful corners. Reject a path shorter than its own stops. | Guide diagnostics |
| 03.03.04 | **Propagate the frame** — For a path keep a stable transported frame. Explicitly choose the behavior at a corner or abrupt tangent reversal. | Corner and twist views |
| 03.03.05 | **Join and terminate** — Classify caps, inside and outside corners and sockets. Resolve mitres or create documented compatible replacements. | Corner fixture pair |
| 03.03.06 | **Assign surface coordinates** — Preserve density per physical length and resolve phase on adjoining sections. Give data faces an unambiguous coordinate space. | Checker and orientation render |
| 03.03.07 | **Separate gameplay geometry** — Generate a clean proxy description or consume an immutable one. Detail displacement cannot silently change it. | Proxy fingerprint and envelope tests |
| 03.03.08 | **Transfer to a second span** — Compare cross-section, tangent direction and opening bounds. Test a corner separately from a longer straight host. | Second-host report |

### 03.04 · Surface height and relief

**C** · Bounded example  
**Input operations** — 03.01  
**Primitive families** — 02.04  
**Output** — Physical height, slope and depth layers

| Check | Work | Evidence to return |
|---|---|---|
| 03.04.01 | **Set the height datum** — Mark the intact plane and decide how values above or below it are encoded. Keep units with each layer. | Signed test ramp |
| 03.04.02 | **Fit primary relief** — Use physical distances and section widths. Build the macro shape without weather or microstructure. | Primary cross-section |
| 03.04.03 | **Reserve range** — Choose a common amplitude across presets. Flag overflow before encoding. Avoid normalizing each bake independently. | Decode table and saturated negative fixture |
| 03.04.04 | **Compose layers** — Use a declared operation for subtraction, addition, interpolation or replacement. Compare overlapping duplicates. | Two-layer truth table |
| 03.04.05 | **Set the boundary** — Define whether the edge wraps, clamps or extends to zero. Avoid leaking through a void or material transition. | Boundary probes |
| 03.04.06 | **Convert for shading** — Use separate lateral sample sizes on both axes. Check tangent convention with a known ramp under rotating light. | World-unit scale and orientation evidence |
| 03.04.07 | **Inspect distance behavior** — Recompute after lowering target resolution and changing view distance. A silhouette must use actual geometry where needed. | Before and after profile |
| 03.04.08 | **Hand over a reversible layer** — Return the neutral plane and depth contribution separately. Confirm zero strength restores the baseline. | Identity and reversibility test |

### 03.05 · Selection and mask composition

**A** · Prototype  
**Input operations** — 03.01  
**Primitive families** — 02.05  
**Output** — Separate hard ownership and continuous weights

| Check | Work | Evidence to return |
|---|---|---|
| 03.05.01 | **Inventory signal types** — Label discrete ID, boolean condition, coverage, physical distance, eligibility and visual influence. | Type contract |
| 03.05.02 | **Construct ownership** — Compute the solid footprint, then regions, part IDs and material interfaces. Resolve exact boundaries consistently. | Owner lookup and empty case |
| 03.05.03 | **Expand the protected region** — Apply a physical buffer around the opening. Add user boxes. Respect axes across coordinate transformations. | World-space overlay |
| 03.05.04 | **Test full support** — Reject an overlapping stamp even if its center is outside the forbidden zone. Use a conservative box first. | Grazing contact and overlap cases |
| 03.05.05 | **Apply precedence** — Resolve contradiction, protection, explicit exclusions, explicit pins and defaults in that order. Capture failure reasons. | Conflict table |
| 03.05.06 | **Build presentation weights** — Convert permitted effects into filtered blend data only after placement. Keep exact eligibility separate. | Weight and owner comparison |
| 03.05.07 | **Review leakage** — Test joints, openings, atlas boundary, colored edges and extreme mips. Treat a colored halo as an error even if averages match. | Maximum leakage and location |
| 03.05.08 | **Freeze consumer rules** — Publish address mode, neutral value, precision, permitted sampler and interpretation. Reject threshold lookup of filtered identity. | Import witness |

### 03.06 · Microstructure

**B** · Specification only  
**Input operations** — 03.02, 03.04, 03.05  
**Primitive families** — 02.06  
**Output** — Independently scaled fine detail and response

| Check | Work | Evidence to return |
|---|---|---|
| 03.06.01 | **Split scale bands** — Assign a physical range to base form, grain and aggregate response. Eliminate duplicate frequencies. | Frequency ownership chart |
| 03.06.02 | **Project the smallest feature** — Compare pixels at actual camera views against texels across the source patch and target maps. | Sampling and distance table |
| 03.06.03 | **Populate a clean patch** — Use approved size and density distributions. Preserve quiet areas and check repetition across boundaries. | Distribution overview |
| 03.06.04 | **Build independent controls** — Separate frequency, depth, rotation and response strength. Check that changing strength does not move a pore. | Control isolation test |
| 03.06.05 | **Respect surface classes** — Apply fine layers only on eligible materials and avoid doubling the edge transition or surviving paint. | Material isolation render |
| 03.06.06 | **Prepare fallbacks** — Compare true height, normal-only, aggregated roughness and no extra layer under matching illumination. | Ablation results |
| 03.06.07 | **Stress motion** — Replay near-wall sprint, sighted pan, oblique view and camera approach. Compare flicker, loss of contrast and stability. | Motion review |
| 03.06.08 | **Decide cutoff** — Record the earliest point at which fine detail is no longer beneficial. Verify on each quality tier. | Approved distance policy and cost |

### 03.07 · Fracture and damage

**D** · Prototype  
**Input operations** — 03.02, 03.04, 03.05  
**Primitive families** — 02.07  
**Output** — Stable edge events and exposed interior data

| Check | Work | Evidence to return |
|---|---|---|
| 03.07.01 | **Bind substrate and failure mode** — Choose eligible material and break type. Establish the maximum amount of permitted removal. | Break-to-host compatibility |
| 03.07.02 | **Align the pivot** — Map edge tangent, inward direction and height sign. Test both orientations and reject an inverted solid. | Local frame probes |
| 03.07.03 | **Select anchors** — Read stable candidate records. Preserve explicit support limits, exclusions, suppressed IDs and artist locks. | Accepted and rejected sites |
| 03.07.04 | **Evaluate the shape** — Evaluate a source field at physical coordinates. Apply size and orientation without stretching when the host grows. | Section against original stencil |
| 03.07.05 | **Combine cuts** — Use the intended overlap operator and cap the allowable cut. Double application must satisfy the documented rule. | Overlap fixture |
| 03.07.06 | **Derive associated signals** — Compute fresh interior, transition and dust influence from the same missing volume. Return zero when removal is off. | No-orphan-mask assertion |
| 03.07.07 | **Choose rendering representation** — Use a bump for shallow surface detail. Provide explicit mesh and collision review if the transform changes a gameplay contour. | Representation decision |
| 03.07.08 | **Check the variant** — Apply depth-only, seed-only and extension edits. Find any supposedly invariant anchor that moved. | Diff with affected host explanations |

### 03.08 · Weathering and contamination

**D** · Prototype  
**Input operations** — 03.02, 03.05  
**Primitive families** — 02.08  
**Output** — Local traces, exposure masks and environmental states

| Check | Work | Evidence to return |
|---|---|---|
| 03.08.01 | **Describe cause and state** — Separate a documented effect from a fictional event. Identify source, route, receiver and shielding. | Condition brief and basis |
| 03.08.02 | **Establish axes** — Define gravity and the host plane. Transform local drains into a consistent authoring frame. | Top and side witnesses |
| 03.08.03 | **Trace the carrier** — Generate the broad route independent of fine grain. Decide diversion or termination at blockages. | Plain path and obstacle examples |
| 03.08.04 | **Shape the profile** — Control reach, width and deposit gradient. Keep strength separate from route generation. | Cross-sections at three distances |
| 03.08.05 | **Introduce breakup** — Use a separately controlled correlated field. Compare with carrier-only output and test repeats. | Before and after patches |
| 03.08.06 | **Apply constraints** — Clip at voids and protected areas. Audit a local exception without recalculating unrelated selectors. | Mask leakage report |
| 03.08.07 | **Keep histories separate** — Distinguish wet appearance, old deposit, rust and coating loss. Do not reuse a dark stain as a wetness measurement. | Comparison matrix |
| 03.08.08 | **Review distribution** — Inspect three successive bays and the dry control. Reject repetitive marks or visual competition at sightlines. | Art review and local corrections |

### 03.09 · Material blending

**D** · Bounded example  
**Input operations** — 03.04, 03.05 plus selected effects 03.06–03.08  
**Primitive families** — 02.04, 02.05  
**Output** — A reversible combination of surface states

| Check | Work | Evidence to return |
|---|---|---|
| 03.09.01 | **Bind two base states** — Take an intact surface and an exposed surface. Name which input owns the original substrate, paint film and exposed interior. | Identity tests for both endpoints |
| 03.09.02 | **Align frames** — Convert both materials to the same physical units, UV direction and tangent convention. Record any deliberate scale shift. | Checker, ramp and tangent witness |
| 03.09.03 | **Order the operations** — Draw a small causal stack. Decide whether the cut reveals an existing stain, removes it or receives a later deposit. | Layer order and event history |
| 03.09.04 | **Choose the blend law** — Specify per-channel math for color, roughness, normals, height and coverage. Check transitions for invalid values or loss of normal length. | Transition profiles and specular sweep |
| 03.09.05 | **Compose the edge** — Use the coarse selection to locate the effect, relative height for the boundary and a bounded fine signal for breakup. Retain a fine-off comparison. | Magnified boundary with and without detail |
| 03.09.06 | **Respect exclusions** — Clip only signals the constraint owns. Confirm a quiet zone still has ordinary base material. | Independent overlay and difference image |
| 03.09.07 | **Create the low-cost version** — Remove secondary samples first. Compare silhouette, color grouping and target contrast under the same light and view. | Matched views and shader cost change |
| 03.09.08 | **Retarget** — Change the receiving surface without changing the damage event table. Flag every manual adjustment to the interpretation or range. | Second consumer and exceptions |

### 03.10 · Modular assembly

**C** · Bounded example  
**Input operations** — 03.01, 03.03  
**Primitive families** — 02.03  
**Output** — A dependency-safe arrangement of compatible parts

| Check | Work | Evidence to return |
|---|---|---|
| 03.10.01 | **Write the fit contract** — Register datum, bounds, socket transforms, compatible sides, symmetry and minimum clear interval. Mark optional modules. | Module manifest and clearance owner |
| 03.10.02 | **Partition structure** — Reserve opening, support, header, left and right returns. Establish which regions may resize and which must stay fixed. | Dimensioned structural plan |
| 03.10.03 | **Solve substitutions** — Choose full units and approved end pieces. Reject unsupported gaps. Do not stretch hardware to make the math fit. | Part counts, end condition and any unsolved interval |
| 03.10.04 | **Construct the shell** — Place proxy, main silhouette and major trim before small detail. Check transforms in the receiving coordinate system. | Geometry-only inspection |
| 03.10.05 | **Attach authored details** — Place signed-off hero anchors, then secondary items. Enforce socket fit and the no-crossing envelope of every part. | Attachment and overlap report |
| 03.10.06 | **Check neighbors** — Join two modules, inspect mismatched depths, caps, seams and duplicated details. Test an end, a corner and a mirrored alternative where permitted. | Neighbor fixture including a rejected case |
| 03.10.07 | **Compare edits** — Change opening size or bay length. Diff the set of affected parts and preserve surviving overrides. Flag missing hosts explicitly. | Change set and orphan list |
| 03.10.08 | **Hand off the proxy** — Publish gameplay-relevant dimensions and identifiers separately from render meshes. Require engine import and comparison before use in play. | Proxy record and integration ticket |

### 03.11 · Organic asset generation

**B** · Specification only  
**Input operations** — 03.02, 03.03, 03.05  
**Primitive families** — 02.11  
**Output** — Growth units, silhouettes and vegetation placement rules

| Check | Work | Evidence to return |
|---|---|---|
| 03.11.01 | **Define growth habit** — Select a species or designed analogue, age, season, site and stress. Separate evidence for branching, leaf form, scale and distribution. | Reference claims per trait |
| 03.11.02 | **Construct a skeleton** — Establish trunk and lateral branches with named nodes, attachment frames, taper and termination rules. | Bare skeleton with a scale witness |
| 03.11.03 | **Form the crown** — Distribute secondary branches respecting light, mass, gaps and negative space. Preserve key silhouette guides. | Three silhouettes, including backlit |
| 03.11.04 | **Make foliage units** — Connect leaf, twig and cluster primitives with explicit orientation, thickness proxy and atlas bounds. Keep pivot hierarchy for motion. | Isolated cluster and contact inspection |
| 03.11.05 | **Place with exclusions** — Bind roots to terrain and reason about canopy clearance separately. Preserve authored cover and test roots across host boundaries. | Terrain intersection and gameplay mask checks |
| 03.11.06 | **Build distance forms** — Compare individual leaves, clusters and simplified alternatives. Match projected coverage and major openings through each transition. | Matched-distance overlay |
| 03.11.07 | **Prepare motion** — Assign branch and leaf response independently. Check deformation against anchors and conservative bounds. Include a still baseline. | Wind-off and wind-on inspection |
| 03.11.08 | **Test visibility** — Review a moving target through the canopy across quality tiers. Block layouts that create a one-sided cover advantage. | Target-present comparison and cost estimate |

### 03.12 · Baking and export

**E** · Bounded example  
**Input operations** — Selected terminal outputs  
**Primitive families** — Inherited from selected job  
**Output** — A versioned consumer-specific candidate

| Check | Work | Evidence to return |
|---|---|---|
| 03.12.01 | **Freeze the job** — Resolve chosen graph terminals, source identities, tool versions, overrides, preset and consumer. Reject stale dependencies. | Immutable build request |
| 03.12.02 | **Classify channels** — Assign each output to metric scalar, color, vector, boolean or identity. Give units, neutral, encoding, range and sampler. | Output contract and decode example |
| 03.12.03 | **Set sampling** — Choose physical span, orientation, texel-center convention, dilation and boundary rules. Review samples per smallest feature. | Sampling worksheet and risk marks |
| 03.12.04 | **Make controls first** — Bake a known signed slope, alternating IDs, a zero field and a hard edge. Import or decode them through the same path. | Decoded control table |
| 03.12.05 | **Solve once** — Save persistent host and event data independently from each resolution. Record diagnostics and reasons for dropped events. | Geometry and placement manifest |
| 03.12.06 | **Bake channels** — Use one coordinate transform for all layers. Reject nonfinite values, unauthorized saturation, fringe leakage and incompatible shapes. | Per-channel ranges, dimensions and error locations |
| 03.12.07 | **Build the consumer format** — Keep archival data separate. Apply intended packing, compression, mips and geometry representation to disposable output. | Target profile and derived files |
| 03.12.08 | **Reopen in isolation** — Load without the author machine or cached links. Confirm dimensions, every dependency and reconstruction at sample points. | Reload report, checksums and missing-dependency test |
| 03.12.09 | **Compare rebuilds** — Build in a second fresh directory. Compare canonical data exactly where deterministic. Use stated numeric tolerances for rendered comparisons. | Difference report and approved tolerance basis |
| 03.12.10 | **Stage for review** — Keep an immutable known-good revision, proposed revision, dependency list and rollback path. Never replace approved content as a side effect of a bake. | Candidate manifest and restore rehearsal |

### 03.13 · Variation and quality verification

**F** · Bounded example  
**Input operations** — 03.12  
**Primitive families** — Inherited from selected job  
**Output** — A decision record with reproducible counterexamples

| Check | Work | Evidence to return |
|---|---|---|
| 03.13.01 | **Prepare the independent fixtures** — Retrieve the verifier's hidden case. Include malformed, nominal, near-boundary, max-cost and empty variants. Keep a previously failed case. | Versioned fixture list and prior reject |
| 03.13.02 | **Test repeatability** — Repeat the same recipe with different scheduling, worker order and cache state where applicable. Compare host data before pixels. | Rebuild checks and environment log |
| 03.13.03 | **Test single edits** — Change depth, density, individual exclusion, seed, resolution and host span one at a time. Declare the allowed changes before comparing. | Per-edit changed and unchanged sets |
| 03.13.04 | **Test interactions** — Sweep selected inputs in combination. Include coincident boundaries and degeneracies. Minimize a failure to the smallest reproducible recipe. | Sweep results and failing recipe |
| 03.13.05 | **Measure spatial quality** — Check coverage, directional bias, clustering, seam continuity and repeated features at the asset's real scale. Compare against measured or approved targets. | Distribution differences and representative crops |
| 03.13.06 | **Test art direction** — Compare a baseline, rejected variant and new candidate in fixed exposure, lighting and camera. Hide method labels until reviewers commit. | Recorded visual decision with regions and reasons |
| 03.13.07 | **Test in motion** — Inspect traversal, aiming, rapid turns and transitions under the real renderer. Record objectionable frequency bands, temporal breakup and readability. | Motion captures and defect positions |
| 03.13.08 | **Test integration** — Compare proxy, visual contact, target visibility, movement and authoritative collision. Select the smallest encounter that exercises the affected feature. | Client, server and platform comparison |
| 03.13.09 | **Measure cost and adoption** — Record author time, repair time, build cost and target frame, memory and streaming impact. Have another operator make an edit unaided. | Manual comparison and bottleneck report |
| 03.13.10 | **Record disposition** — Route failure to the earliest invalid assumption. Record accepted use, limitations, version and review owner. Require a recorded human release decision. | Revision-specific disposition and recovery instructions |
