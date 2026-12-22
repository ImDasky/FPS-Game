> **Earlier edition, retained for research.** Paths, command examples and review rules refer to the original distribution. Use the root README and Physical-Surfaces-031.md for v2. All releases require the integrated planner.

# 02  /  Primitive asset manufacturing

**Master dependency hierarchy for an original 20-player FPS**  
Production research, operating procedure and test results · Revision 1.0 · 20 December 2026

**First assignment for DOT** — Make one edge break that can transfer from a brick jamb to a step. Deliver the undamaged shape, removed depth, exposed interior mask, local axes, scale, placement constraints and a second-use comparison. Make it possible to change the missing depth without moving the break or repainting the interior. Keep the result classified as a study until its source evidence and in-game behavior are reviewed.

A *primitive* in this project is the smallest editable asset that another person or tool has a reason to retrieve, replace or test separately. A reusable profile, a pattern with stable cell IDs and a clean damage stamp qualify. A blur buried in one graph usually stays inside its parent. A family of controls that places many stamps over arbitrary geometry belongs to branch 03. A finished representation of fired clay belongs to the material library.

### How to use this chapter

1. Read section 1 for documented production practices. The studio sources support particular techniques. The numbering, staffing, thresholds and software here are our proposed system.
2. Use sections 2–4 to commission a job from the reference register. Sections 5–6 walk through the worked example and the numerical findings.
3. Use section 7 for the six-worker protocol. Section 8 defines review, release and failure handling. Section 9 gives the first batch.
4. The manufacturing cards after section 9 give the step-by-step work for each family. The companion archive contains the machine-readable graph, source scripts, diagnostic fields, editable Blender scene and a read-only planner.

**Result boundary.** The numerical and geometry examples are newly authored synthetic controls. No external texture, photograph, scan or game asset was imported. The geometry and data checks ran locally. The kit has no measured depot chip, final material, human art approval, engine cook, 20-player test or live DOT integration. The branch 01 records remain unchanged.

---

## 1. What studios actually built

| Public production example | Documented method | Decision for DOT |
|---|---|---|
| [Red Storm, The Division 2](https://magazine.substance3d.com/the-division-2-how-to-leverage-the-entire-substance-toolset-for-aaa-game-production/), exposed tile breakdown | An artist derived individual tile data, gradients and random values, then reused an artist’s rotation node to vary mortar marks. The team also maintained graph dependencies with scripts. | Make the pattern and the identity of its elements available before scattering damage. Save the operator with its input dependencies. |
| [CD Projekt Red, Cyberpunk 2077](https://www.adobe.com/products/substance3d/magazine/cyberpunk-2077-a-world-full-of-substance.html), material library | Coarse placement masks were combined with small-scale blend textures containing height information and normals. Clean material templates could participate in many combinations. | A broad placement field and a fine boundary profile need different sampling rates and different owners. |
| [Insomniac, Sunset Overdrive](https://media.gdcvault.com/gdc2015/presentations/Olsen_Morten_TheUltimateTrim.pdf), The Ultimate Trim | Standardized trim layouts and normal-map bevel conventions carried edge detail across many models. | Specify the profile, UV orientation, padding and termination rule before authoring an atlas. Reserve geometry for actual silhouette and contact requirements. |
| [DICE, Star Wars Battlefront](https://media.gdcvault.com/gdc2016/Presentations/Brown_Kenneth_Hamilton_Andrew_PhotogrammetryStarWars.pdf), detail maps and vegetation | The team layered detail over scans and used hand-built foliage from isolated photography where scans were noisy. | Choose between measured inputs, manual reconstruction and procedural work at the feature level. Keep the source scale and the detail scale distinct. |
| [MachineGames, Wolfenstein II](https://gdcvault.com/play/1024845/Ruins-of-the-Reich-Debris), GDC session description | Ben Wilson describes a debris pipeline spanning tiling surfaces and piles of rubble, including custom nodes. The public abstract establishes the scope. | Test the same fragment description as an embedded footprint and as loose geometry. The recipes here are our own. |
| [Guerrilla, Horizon Zero Dawn](https://www.guerrilla-games.com/read/gpu-based-procedural-placement-in-horizon-zero-dawn) | An artist-facing graph defined procedural placement rules, executed on the GPU. | Keep the placement rule separable from the asset being placed. Our offline example uses CPU calculations. |
| [Splash Damage, Gears Tactics](https://www.adobe.com/products/substance3d/magazine/destroyed-beauty-texturing-gears-tactics-with-splash-damage.html) | Teams shared brushes, filters, patterns, material presets and export settings. | A useful library entry includes an export recipe and a known receiving context. |
| [Respawn, Apex Legends](https://www.adobe.com/products/substance3d/magazine/apex-legends-texturing-battle-royale-phenomenon-2019.html) | The team updated reference charts, acceptable ranges, examples and bake guidance for artists. | Publish calibration samples and known failure examples, with the intended surface group identified. |
| [Remedy, Alan Wake 2](https://blog.adobe.com/en/publish/2024/08/07/remedy-entertainments-environment-art-technology-workflow-alan-wake-2) | The environment team adjusted scan-based materials for consistency, also authored procedural surfaces and used height and painted masks to combine materials. | First compare adapting an eligible existing input, using a stock node and authoring a custom primitive. |

**What this does and does not establish.** These teams used related practices with different engines and constraints. There is no claim that they shared a twelve-part taxonomy, ran the proposed agents, or made every primitive from scratch. The practical lesson is visible in the interfaces between their tools. Record the shape, where it can occur, what it means, and what survives after import.

### Technical references for implementation

- [Adobe, Height to Normal World Units](https://experienceleague.adobe.com/en/docs/substance-3d-designer/using/substance-graphs/nodes-reference-for-substance-graphs/node-library/filters/normal-map/height-to-normal-world-units) covers physical dimensions and the OpenGL versus DirectX Y convention.
- [Epic, Using Texture Masks](https://dev.epicgames.com/documentation/unreal-engine/using-texture-masks-in-unreal-engine?lang=en-US) covers channel use and disabling sRGB for packed data masks.
- [Epic, Adding Detail Textures](https://dev.epicgames.com/documentation/unreal-engine/adding-detail-textures-to-unreal-engine-materials) describes close-range repeated detail. [Texture Asset Editor](https://dev.epicgames.com/documentation/unreal-engine/texture-asset-editor-in-unreal-engine) covers viewing individual mips and checking formats and memory.

## 2. Translate evidence into an order

### Two different authorizations

**Method study.** An original analytic pattern, made-up trial profile or test block can be built before the team knows the measured answer. Label the assumption on the recipe and every output manifest. Test the tools against a known input and a deliberate defect. A passing study authorizes technical learning.

**Production candidate.** Each physical or site-specific claim needs a supported observation for the requested use and a current reference release. The pack may also include an expressly chosen artistic parameter with a named approver. If a decision changes from measured to designed, revise the brief, record why and test the chosen range. Leave the unsupported physical claim open. The included planner implements the evidence-dependent route. It has no automatic exception for design choices.

### Reference intake

For each proposed feature DOT records a tuple of project, reference brief, revision, question, approved observation and requested action. It attaches the smallest relevant extract and a pointer to the full source. Separate four cases.

| Case | Example | Action |
|---|---|---|
| Supported for a specific purpose | A dimensional drawing gives the specified length of one unit | Permit only the claim and handling covered by the release. Recheck whether this describes the actual site. |
| Review pending | DEPOT-01 Q04, terminology and modular example | Give a second reader the source and ask them to distinguish face, joint and nominal dimensions. |
| Missing physical evidence | Q06, missing depth at one break | Request the same specimen’s scaled profile, reference plane and independent check. Make only a labeled trial profile meanwhile. |
| Missing source-file permission or verification | Q09, rendered preview versus actual file | Keep file ingestion on hold. The proposed numerical study uses no pixels from that source. |

Only carry questions that can change the current operation. Q07, calibrated clay color, belongs to a later color study. Q10, target visibility, belongs to the integrated encounter. Neither should stop authors from testing a standalone mathematical profile. If an operation begins to use the original file, add the file-use question and recheck provenance before proceeding.

### Questions sent back to branch 01

The supplied graph follows a conservative, evidence-dependent depot example. Eleven new R questions are proposals. The planner adds them to a working copy for reporting. Existing questions and observations remain pinned in the branch 01 snapshot. Q04 is at REVIEW. Q06 and Q08 are at GAP. All eleven R questions start at GAP.

| Family | Evidence needed for the illustrated production use | Precise follow-up |
|---|---|---|
| 01 | Q04 + R01 | Measure a run between equivalent points. Count the pitches, measure representative faces and joints separately, check a second span and record the bond. |
| 02 | R02 | Obtain separate comparable areas. Record physical span, cluster size, empty areas and whether repeats come from one specimen. |
| 03 | R03 | Cross-section through the host edge with tangent points, clear space and reference plane. |
| 04 | R04 | Section across the joint, showing shoulder, exposed depth and uncertainty. |
| 05 | R05 | Mark intact areas and potential break locations on the same host with return and seam exclusions. |
| 06 | R06 | Macro field with known extent, scale target, intact control, lighting and measurement limit. |
| 07 | Q06 + R07 | Match front and oblique views of one break to its profile. Include undamaged neighbors. |
| 08 | Q08 + R08 | Document source, path and dry comparison on a real assembly. A drawing of a gutter alone cannot establish deposition. |
| 09 | R09 | Obtain two scaled control patches. Define burial versus protrusion and count inclusions by size and area. |
| 10 | R10 | Confirm the process, pitch, feed direction and interruption points from a drawing or scaled observation. |
| 11 | R11 | Establish taxon or record unresolved identity, growth stage, attachment and both faces of a specimen. |

Each follow-up is a request for a decision. For example, Q06 does not ask for a larger folder of wall pictures. It asks for the vertical distance between intact and broken material at a marked section. A new image that still hides the return does not close it.

## 3. The manufacturing contract

Every new entry gets one short contract before the author works. A single owner can run a whole card. Split the assignment where a second person could consume the output independently or where a new test could reject it.

| Contract field | Example for the synthetic chip |
|---|---|
| Identity and scope | 02.07, bench-1, original analytic edge flake. Suitable only for testing placement and depth transfer. |
| Consumer | Jamb and step test sections, later a placement tool. No direct game import. |
| Source and basis | Chosen facet planes, Q06 and R07 unresolved. No external data. |
| Domain | 48 × 24 mm stamp, normalized pivot (0.5, 0.125). X follows the edge, positive Y goes into the solid. Zero represents no removal. |
| Depth | Dimensionless cut amount multiplied by 4 mm for this trial. The 31 mm length and 12 mm reach tune the formula. Measure the actual support separately. |
| Output meaning | One float field for missing depth. One coverage field derived from that cut. The mesh experiment evaluates the continuous function directly. |
| Border and overlap | Zero outside the stamp. The contact edge may be discontinuous at the host boundary. Use maximum removal in the demonstration. |
| Controls | Undamaged host, one cut, duplicate cut, changed span, invalid through-cut and removed triangle. |
| Edit boundaries | The author may edit local facets. Changing pivot convention, dimensions, host geometry or test tolerance requires a new recorded decision. |
| Acceptance | Check hard invariants, compare two spans, repeat in a clean folder, independently inspect and secure the intended use decision. |
| Rollback | Keep the last accepted recipe with exact inputs. An unapproved trial returns to its clean control. |

### Choose a representation before opening a tool

| Signal | Smallest plausible editable source | Reject that choice when |
|---|---|---|
| Repeating unit | Analytic function of local coordinates with stable row and column | Real headers and terminations cannot fit the repeat |
| Shape following a path | Dimensioned 2D section and guide | End treatment changes the topology |
| Missing or raised material | Scalar height above a known plane | An overhang, undercut or important silhouette is missing |
| Coverage or likelihood | Single scalar with a stated range and filtering rule | The consumer needs a discrete identity or vector direction |
| Assignment to a particular object | Integer or persistent ID | Any interpolation can produce a different valid ID |
| Surface grain | Small, repeated, physically sized field | It aliases in motion or double-counts the base material |
| Fragment or silhouette | Neutral mesh, editable outline or stamp | The consumer needs actual contact or a back side that the representation lacks |

### Production routes to the same interface

**Procedural route.** Start with analytic coordinates and one clean shape. Expose only controls with interpretable effects. Freeze intermediate previews before combining the next contribution. Preserve the editable graph and its referenced subgraphs.

**Sculpt route.** Start from an intact proxy and aligned duplicate. Lock datum, dimensions and primary silhouette. Sculpt the main break on one layer and secondary planes on another. Bake against the undamaged reference where projection is unambiguous. Mark hidden areas rather than filling them with invented measurements. Preserve the sculpt and cage.

**Capture route.** Check permission for the exact source file. Apply the approved scale and orientation, separate base form from the intended signal, document any removal of lighting or perspective, and keep a raw comparison. Validate a held-out distance. Return to 01 when resolution or access is insufficient.

**Reuse route.** Test a built-in primitive or accepted library item with the same controls, host and extent. Save a parameter preset if it passes. A fork is justified when the interface or target behavior differs, and the parent stays identifiable.

## 4. How families depend on each other

The numbering is a catalog. The dependency graph lets geometry, profiles, distribution and unrelated organic work proceed independently. The planner resolves only the requested families. These edges represent the example jobs, not universal prerequisites for every item in a family.

| Job | It consumes | First use of that dependency |
|---|---|---|
| 01, 02, 03, 04, 11 | Own brief and evidence | Independent roots. 11 is unnecessary for a brick doorway. |
| 05 edge band | 01 cell field | Step 2, source the region |
| 06 pore patch | 02 distribution | Step 4, create a population |
| 07 masonry break | 03 blank, 04 depth convention, 05 edge permission | Steps 2, 6 and 8 respectively |
| 08 weather trace | 05 eligibility, 02 breakup | Steps 3 and 5 |
| 09 aggregate | 02 positions | Step 5 |
| 10 feed marks | 04 section, 01 repetition convention | Steps 3 and 4 |

A parent can enter integration trials after the independent clean rebuild at 02.12.06. A child cannot receive release approval until the applicable parent releases at 02.12.13 are current. This allows an early fit test without waiting for a final art verdict on every dependency.

**Do not build all eleven libraries first.** For the first candidate, request 07. The example resolves 01, 03, 04, 05 and 07. One standalone study of a flake does not need an entire city, a foliage atlas or a first-person weapon. If an approved parent already exists, bind its verified receipts. The templates cover multiple uses. For a different dependency, such as a ceramic chip anchored to a manually drawn spline, revise the graph instead of manufacturing a brick grid.

## 5. Worked manufacture · one chip, two hosts

### Phase A — make the undamaged control

1. Define a local section. The test solid spans 120 × 60 × 40 mm. Its top plane is Z = 40 mm and its front is Y = 0. The second host is 180 mm long with the same depth and height. These are small material test blocks.
2. Generate a top surface at 0.5 mm spacing and triangulate it consistently. Use a bottom rim that matches the perimeter vertices. Close the sides and bottom. Keep the front row free to carry the cut.
3. Check signed volume, triangle area and edge pairing. Repeat with a face removed and all triangle orders reversed. Both corrupted versions should fail. Reopen the OBJ in another tool and check its units.
4. Make the control and cut specimens share the same coordinate convention and camera. The longer host uses the same absolute pitch. The cut does not scale with UV width.

### Phase B — make one negative form

1. Place the pivot halfway along the edge. Define local X from that pivot and Y inward. Treat the solid side explicitly.
2. Build four sloping limits in normalized local coordinates. Use the lowest permitted removal to create a faceted flake. In this experiment the left, right, back and shallow facet each constrain the same cut. A small analytic perturbation breaks perfect planarity. The values are deliberately chosen controls.
3. Clamp negative removal to zero and maximum removal to one. Preserve a meaningful open contact boundary. Reject a parameter set that punches through the test block.
4. Store the field independently. At each valid sample use `finished height = intact height − cut amount × allowed depth`. The trial maximum is 4 mm.
5. Derive the exposure control from a smoothed ramp over the first 15% of the normalized cut. Keep this choice visible. It is an artistic transition, with no claim about a real fracture’s color or porosity.
6. Where two versions of the same stamp overlap, take the greater depth. Duplicate placement then cannot double the cut. A deliberate sequential fracture would need a different model.
7. Use the same analytic source when generating the actual mesh and the numerical stamp. The OBJ samples the function directly, so its volume check does not verify a rendered displacement shader. Test that import separately.

### Phase C — attach to the parent surface

The demonstration pattern is a 1,600 mm square with 200 × 100 mm pitch, eight columns, sixteen courses, a 10 mm joint and a half-pitch shift on odd rows. These dimensions are synthetic and do not supersede the architectural evidence.

- Compute the course from Y. Shift X by half a pitch on odd courses, then compute the column. Use floor so negative coordinates behave correctly.
- The wrapped row and column define a persistent cell ID. A brick split across the boundary belongs to the same cell. Derive margin inside the face from its four sides, with half the joint subtracted.
- Generate one candidate per cell. Pick a position along its upper edge away from corners. Probe 2 mm in from the pivot and require the correct cell ID and positive margin no greater than 12 mm. The probe tests the anchor. It does not describe the entire chip footprint.
- Rank candidates by a seeded field and slight jitter. Keep 24 for the test. Record position, cell and local axes before any texture is baked.
- Evaluate the cut using millimeter coordinates, wrapping horizontal displacement when the unit crosses the tile edge. Clip the result to the intended owner and the interior of the face. Bake separate trial outputs at 512 and 2,048 pixels.
- Confirm that the same 24 IDs get nonzero depth, no output falls on mortar, and stamping the entire list twice gives the same result. This fixture covers only top-edge placement on a straight, repeating pattern. Arbitrary rotations, intersections and real returns remain open.

### Phase D — review the exported result

The source tests give about 530.301 mm³ removed on both hosts. A held-out 150 mm span was also tested numerically. Blender 4.3.2 independently read the three saved OBJ meshes through the supplied script. It checked for repairs, counted non-manifold edges and estimated volume.

| Fixture | Span | Triangles | Analytic recipe sampled on mesh, removed mm³ | Blender, removed mm³ | Open or non-manifold edges |
|---|---:|---:|---:|---:|---:|
| Control | 120 mm | 59,760 | 0.000 | 0.019 | 0 |
| Jamb test | 120 mm | 59,760 | 530.301 | 530.320 | 0 |
| Step test | 180 mm | 89,280 | 530.301 | 530.303 | 0 |

The control’s small nonzero result illustrates import and numerical error. The Blender check permits 0.1 mm³ absolute difference in this fixture. That is an engineering tolerance for this data path, not a manufacturing tolerance or measurement of a real brick.

The orange area in the Blender scene is diagnostic coloring. Both cut blocks have the same cross-section. The test establishes length independence only. Both share a flat section and a single author. A release still needs a second operator, an unfamiliar host such as a returned jamb, a reference-matched profile and the intended in-engine viewing conditions. The meshes are dense inspection fixtures without game UVs, LODs or collision.

## 6. A failure worth keeping

**Hypothesis.** The artist can place chips by reading an edge mask at any level of detail and accepting values above 0.5.

For this test 65,536 candidate positions remain fixed. Begin with a 256² binary field and average 2 × 2 groups at each reduction. At the same positions sample the reduced field by nearest lookup. Compare a strict threshold with the original physical test. These are candidate counts, not the number of placed chips.

| Field width | Mean value | Selected by cutoff | Correct positions missed | Incorrectly added |
|---:|---:|---:|---:|---:|
| 256 | 0.3125 | 20,480 | 0 | 0 |
| 128 | 0.3125 | 2,048 | 18,944 | 512 |
| 64 | 0.3125 | 0 | 20,480 | 0 |
| 32 | 0.3125 | 0 | 20,480 | 0 |

The mean value never changed. At 64 pixels, 62.5% of values were exactly 0.5. Simply switching the comparison to “greater than or equal” would select too much. Averages can preserve area while destroying eligibility under a hard threshold.

**Decision.** Save physical anchors or evaluate membership before downsampling. Filter continuous visual weights for presentation. Never use a filtered cell number to identify a brick. The fixed physical test preserves 20,480 eligible positions across the diagnostic. The separate 24-chip test demonstrates stable placement at two output sizes. Neither test simulates Unreal’s precise texture sampling, compression, temporal filtering or camera.

**Escalation path.** If the full-size field is wrong, reopen 01 or 05. If only a filtered reading fails, change the consumer or filtering policy. If the correct placement still looks repetitive, review the shape set, distribution and variation. A failing anchor test is not a reason to regenerate beautiful chip shapes.

## 7. Staffing and handoffs for DOT

| Seat | Output they own | First depot task | Cross-check |
|---|---|---|---|
| A · Patterns and masks | Coordinates, IDs, selections and manufacturing repeats | Author one staggered cell and the joint partition | Confirm B’s placement cannot modify cell identity |
| B · Signal and sampling | Distribution, wavelength, density and filtering | Prepare the 256→128→64 failure case with a physical oracle | Verify the placement transfer independently |
| C · Geometry and sections | Blank, profiles, dimensions, pivot and export | Build the intact host, return prototype and section controls | Confirm D’s subtraction uses the right side |
| D · Sculpt and surface detail | Facets, exposure transitions, organic shapes, wear | Work from the break evidence or isolate an explicit study | Identify one different host requiring a new solution |
| E · Library and build | Reference receipts, tool versions, provenance, reproduction | Open Q06 and R07, record the missing profile and prepare clean build | Reproduce from a fresh folder |
| F · Independent verification | Negative controls, comparison, regression, budget reports | Reserve one unseen span and a bad input before authoring | Reject unsupported claims and test the integrated result |
| DOT | Priorities, ownership, accepted interfaces and handoff | Define the disputed decision and issue bounded packets | Check the reviewer is independent and affected releases remain current |
| Human lead | Artistic direction and experiential decisions | Approve or revise evidence scope and realism targets | Play the integrated result before accepting it for gameplay |

**Parallel scheduling.** Run A, C and D on independent fixture sources while E resolves the missing references. B prepares tests using a placeholder field. F owns the holdout and adversarial checks. Once a parent has passed its technical rebuild, enable its first declared integration step. Keep one editor per binary or graph, or isolate candidate branches. Only the integrator updates the shared host. Run fewer workers when fewer independent decisions are ready.

**Cadence.** One assignment can include a whole section and its tests. Checkpoint IDs are a tracking method. They do not prescribe 113 separate agent calls. For costly work, group the clean control, primary candidate and deliberately broken variant in the same build. Compare all three in one review. A single passing screenshot cannot substitute for missing evidence.

### Example operation packet

| Field | 02.07.06 · Build the stamp |
|---|---|
| Inputs | Bench-1 recipe, local frame, accepted or study-only facet sketch, depth convention and synthetic host |
| Allowed edits | Chip calculation and its export mapping in an isolated work area |
| Protected inputs | Camera, unit conversion, host, reference rows, reviewer controls, pass thresholds |
| Expected output | Editable function or graph, linear cut field with units, pivot annotation, center and two off-center sections |
| Author checks | Zero behind contact plane, no cut beyond host, correct depth sign, finite range, clean reload, matching regions |
| Reviewer checks | Independent depth and shape comparison, deliberate axis inversion, two host spans and one unseen section |
| Stop | After two failed attempts at the same symptom, report the earliest failing step, affected inputs and the smallest follow-up. Keep passing components. |
| Disposition | Technical study only until the current reference and release conditions pass |

### Handoff record

Every submission includes task instance, source and destination, exact input pin, author, reviewer, parent revisions, command or graph recipe, outputs, tests run, failed tests, checks not run, cost and the next unresolved decision. DOT records an accepted checkpoint only after opening the evidence. Keep proposals isolated from release records. The scripts check the structure of those records and cannot authenticate the people or inspect an external approval.

## 8. Validation, publication and change control

### Hard failure and judgment are separate

| Layer | Critical test | If it fails |
|---|---|---|
| Provenance | Required claims, versions and actions are current | Return exactly the question that failed to 01 |
| Numeric | Domain, direction, measurable scale, pivot, seam, overlap and protected zones | Repair the earliest calculation that fails |
| Export | Round trip the actual file, channel and compression | Correct encoding, color interpretation or tool preset |
| Host | Compare to an unchanged reference section and collision proxy | Repair mapping, edges or geometry ownership |
| Appearance | Compare neutral light, grazing light, contact shading and intended lighting at matching exposure | Identify whether shape, shading or placement explains the mismatch |
| Motion | Same camera path, aims, sprint, near-wall pass and controlled target appearance | Adjust frequency, contrast, blend or detail distance |
| Performance | Compare render cost, texture memory, streaming and shader work against a plain control | Replace the expensive contribution or reduce scope |
| Usefulness | Have another worker use it without the author’s private context | Repair the contract, source dependency or documentation |

**Decision rule.** A failed required technical check stops release for the affected use. When technical tests pass, compare the candidate blind against the target and a known reject. Record which image region or time interval supports the judgment. An excellent close-up cannot compensate for hiding a player at the tested sightline. The human lead sets the actual platform and visual thresholds.

### Unreal integration checklist

1. Pin the engine and receiving material versions. Use a simple test scene with a unit ruler, neutral wall, step and doorway. Record mesh scale and UV orientation.
2. Import scalar data through a known test profile. Resolve whether a 16-bit file stays at that precision after import and cook. Disable color transfer on data. Confirm the actual sampler type, channels, address mode and compression.
3. Present a stepped numeric ramp and compare decoded readings. Confirm positive and negative relief with simple controls. Convert a height profile using both physical span and amplitude. Inspect the tangent-space Y convention using a known slope.
4. In the texture inspector and packaged client, test the intended mip chain. Include seams, derivative changes, mirrored UVs, oblique angles and short camera motion. Differentiate coverage, IDs and continuous weights.
5. Use a real traversal and compare with a target-present and target-absent version. Freeze gameplay collision first. A decorative edge must not introduce a false line of fire or change the height at which a target becomes visible.
6. Measure the incremental cost on selected hardware. A primitive that affects only offline authoring needs a build cost and a downstream material check. It does not need its own 20-person match. Batch encounter-level tests after integrating a meaningful set.
7. Re-run the representative encounter with 20 active connections. Trace the rendered client separately. Retest server collision and hit consistency for changes that affect synchronized gameplay. A purely local roughness input does not warrant a new network feature.

### What an entry must preserve

Keep source version, tool environment, exact dimensions, unit conversions, output meaning, pivot and orientation, allowed parameter domain, seed stream names, dependencies, retrieval terms, stable IDs, permissions, previews, known failures, sample consumer, owner and restore procedure. Store immutable masters separately from disposable bakes.

A changed length unit, pivot, value sign, channel meaning or coordinate system breaks the interface. Publish a separate incompatible revision and migrate deliberately. A new preset can remain additive when previous outputs are reproduced. A changed implementation that alters existing results needs downstream comparison even if the interface is identical.

**Withdrawal rehearsal.** If a host profile loses approval, block its release and identify which chip placements use that version. Preserve a generic abstract cut that does not depend on the withdrawn input. Hold dependent consumers where the released result actually uses the disputed source. The demonstration planner errs on the side of rechecking declared dependents. Production needs an authoritative record of the files actually consumed.

## 9. The first run and its stopping point

1. Commission a single physical edge break with a changeable depth. Make the negative controls first. Query the saved evidence and return the specific missing questions.
2. Run the analytic studies while preserving the distinction between assumed and measured. Review the numeric plate, then the actual Blender scene, then the transfer experiment.
3. Decide whether the desired wall needs one atypical break or a population. If the first-use case is a unique mark, leave it as a stamp. If several contexts need the same placement rule, send the accepted interfaces to branch 03.
4. Before expanding the library, have a different artist apply the interface to a returned edge without changing the underlying signal. Measure repair time, unsupported assumptions and defect locations. Keep, narrow, split or discard the entry according to that trial.

**What the kit proves.** It produces the synthetic scalar fields, checks a geometry transfer, catches a filtering failure, demonstrates stable host IDs, exercises a clean rebuild and propagates evidence holds in a local planner. It does not prove that a series of agent calls will produce studio-quality art. The next decisive evidence is an independent in-engine comparison against a chosen and documented target.

---

## Manufacturing cards · full checkpoint index

There are 113 distinct checkpoint definitions. The common intake and validation cards are instantiated separately for each selected family. The middle cards contain 90 family-specific steps. The full example resolves 343 instances if all eleven families are selected, or 157 for the chip dependency tree. These totals describe checks and reuse of common controls. They are not agent counts, estimates or a minimum amount of work to make an individual stamp.

**Codes** — D is the sculpt and wear worker. DOT is the coordinator. A through F refer to the seats in section 7. H records a human decision. The first two digits always identify this branch. The optional family prefix before a slash in the planner disambiguates repeated common checks.

### 02.00 · Commission and eligibility

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.00.01 · DOT | **Identify the consumer** — Name the product, requested signal, game camera and revision. Avoid manufacturing unused inventory. | Consumer and use |
| 02.00.02 · E | **Recover the branch 01 decision** — Check evidence, approved actions and source revisions. Record what is known versus a design choice. | Observation IDs and exceptions |
| 02.00.03 · A | **Decide whether to build** — Try an existing primitive, a built-in node or an approved preset. Explain the unmet need before adding another item. | Reuse, adapt or create decision |
| 02.00.04 · C | **Choose representation** — Compare coverage, curve, mesh, scalar, vector, stamp and parameter set. Declare the cheapest adequate form. | Representation and fallback |
| 02.00.05 · B | **Reserve a sampling budget** — Choose physical span, target resolution, near and far sizes, mip range and acceptable loss. | Scale calculations |
| 02.00.06 · DOT | **Define the contract** — Set input versions, units, sign, axes, anchor, expected range, border behavior, editable controls and exclusions. | Versioned specification |
| 02.00.07 · F | **Construct controls** — Plan zero, known positive, known negative, mirrored, repeated and unsupported examples. Write at least one check that must fail. | Test fixture and thresholds |
| 02.00.08 · DOT | **Isolate the worker** — Bind an author, an independent reviewer, exclusive write paths, a limited attempt budget and a rollback point. | Dispatch receipt |

### 02.01 · Patterns and cell identity

**Downstream use** — Joint generator, bond variants and course alignment.

**Reference questions** — Q04, R01.

**Bench examples** — `01_cell_ids`, `01_face`.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.01.01 · A | **Define the repeat** — Record bond, axis convention, face size, joint width and the distinction between module and face. | Dimension drawing with endpoints |
| 02.01.02 · A | **Find the smallest repeat** — Solve integer column and row counts. Preserve stagger parity and identify special ends, half units or headers. | Repeat dimensions and a rejected odd-course case |
| 02.01.03 · A | **Build local coordinates** — Subtract the course offset before computing column and fractional position. Use floor for negative indices. | Boundary probe table including negative coordinates |
| 02.01.04 · A | **Assign identity** — Wrap row and column by repeat counts. Give one split cell the same ID on both sides. Preserve discrete labels. | ID grid with duplicate and collision tests |
| 02.01.05 · A | **Partition the surface** — Compute margin to the nearest side. Define ownership of exact boundaries. Split clay, mortar and intentional openings. | Mutually exclusive masks with no unexplained holes |
| 02.01.06 · A | **Expose useful fields** — Supply row, column, local UV and inward distance to requesting consumers. Document invalid values outside a face. | Typed output schema |
| 02.01.07 · A | **Exercise variations** — Compare full and half offsets, minimum admitted joint, different pitches and a mirrored module. Keep identity separate from wear. | Parameter sweep and unsupported cases |
| 02.01.08 · A | **Verify assembly** — Tile in both axes, sample across the corner and join two separately placed modules. Confirm phase at the building grid origin. | Repeat sheet and corner test |

### 02.02 · Noise and distribution

**Downstream use** — Variation selectors, chip placement and aggregate scatter.

**Reference questions** — R02.

**Bench examples** — `02_variation`.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.02.01 · B | **Name the phenomenon** — Identify what varies, over what distance and which areas stay quiet. Separate location likelihood from strength. | Target patch dimensions and exclusion zones |
| 02.02.02 · B | **Choose a field model** — Use independent cell values for unit differences, correlated fields for broad patches and sparse points for isolated events. | Model comparison against a simple control |
| 02.02.03 · B | **Define seed ownership** — Use separate streams for position, shape, orientation and strength. Anchor them to a persistent ID or local coordinates. | Seed table and recipe version |
| 02.02.04 · B | **Construct one band** — Generate a truly periodic lattice if the consumer tiles. Document period, interpolation and coordinate transform. | Single-band field and seam probes |
| 02.02.05 · B | **Add justified bands** — Introduce one band at a time. Test amplitude and wavelength separately. Avoid a finer band than the output can retain. | Band ablation strip |
| 02.02.06 · B | **Shape the distribution** — Fit occupancy, clustering and protected zones. A continuous weight needs a separate selection rule before it places objects. | Histogram and selected point preview |
| 02.02.07 · B | **Challenge the boundaries** — Verify occupancy at edges and across repeated blocks. Exercise zero, full and masked density. | Border samples and bounds report |
| 02.02.08 · B | **Prove independent variation** — Keep placement fixed while changing strength. Check that a new material tint seed cannot relocate a chip. | Repeat run, different seed and unaffected-output comparison |

### 02.03 · Geometry and profiles

**Downstream use** — Jamb, step, trims, gaskets and calibration blanks.

**Reference questions** — R03.

**Bench examples** — `03_roundover`.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.03.01 · C | **Select representation** — Decide which features need silhouettes, depth, contact, highlights or only shading. Confirm gameplay ownership. | Mesh, profile or shading decision |
| 02.03.02 · C | **Set axes and anchor** — Record units, origin, long axis, outward normal, handedness and snap plane. Add a one-unit size check. | Marked datum and pivot |
| 02.03.03 · C | **Construct a section** — Start from a measured or explicitly designed profile. Use a few line and arc segments. State tangent breaks. | Editable section and endpoint coordinates |
| 02.03.04 · C | **Build the blank** — Extrude or sweep through a short span. Cap ends, preserve intentional hard edges and keep vertex order stable. | Neutral blank, end view and dimensions |
| 02.03.05 · C | **Treat boundaries** — Model the return, mitre or stop. Test inner and outer corners with a mirrored part and uneven spans. | Pair of actual corner fixtures |
| 02.03.06 · C | **Fit the bake** — If baking, assign consistent UV orientation, hard edges, cage distances and target tangent basis before evaluating highlights. | Cage or explicit non-baked route |
| 02.03.07 · C | **Test topology** — Reject degenerate faces, broken winding, open edges on solids, duplicate surface layers and unacceptable intersections. | Mesh statistics and shaded inspection |
| 02.03.08 · C | **Challenge transfer** — Fit a new span or host without stretching the profile. Compare physical radius and the protected collision plane. | Second-use before and after |

### 02.04 · Height and depth profiles

**Downstream use** — Recesses, trim ridges and joint relief.

**Reference questions** — R04.

**Bench examples** — `04_joint`.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.04.01 · C | **Define zero** — Specify the intact plane, positive direction, depth range, edge axis and local dimensions. | Signed section with physical units |
| 02.04.02 · C | **Classify the section** — Distinguish concave, flush, recessed, tooled and broken forms. Choose one observed or designed family per specimen. | Named section with contrary example |
| 02.04.03 · C | **Make the primary profile** — Build a simple cross-section with editable width and depth. Exclude grain and damage. | Cross-section data at center, lip and boundary |
| 02.04.04 · C | **Shape the transition** — Control shoulder width, continuity and asymmetry. Compare the profile with a straight ramp. | Difference curve and slope limits |
| 02.04.05 · C | **Extend into a field** — Sweep along a guide or sample distances in physical units. Correct non-square pixel footprints. | Profile agreement on two aspect ratios |
| 02.04.06 · C | **Define overlap** — Specify min, max, sum, replace or masked blend for this physical effect. Test stacking the same contribution twice. | Pairwise overlap checks |
| 02.04.07 · C | **Derive normals for review** — Use physical height and lateral sample pitch. State tangent Y convention and clamp or wrap behavior. Use raised and recessed controls. | Normal orientation test under moving light |
| 02.04.08 · C | **Judge representation** — Check for lost thin lips after filtering and missing silhouette. Escalate an undercut to geometry when a single height cannot encode it. | Resolution comparison and exception decision |

### 02.05 · Masks and stamps

**Downstream use** — Placement zones, brush alphas and shared selections.

**Reference questions** — R05.

**Bench examples** — `05_edge`.

**Technical dependency joins** — Family 01 at step 2.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.05.01 · A | **Define semantics** — Assign one meaning, clear value, range, bit depth, interpolation and default outside the domain. | Channel contract |
| 02.05.02 · A | **Source the region** — Start from a verified polygon, cell label, distance field, material ID or known geometry. Preserve parent revision. | Raw source overlay |
| 02.05.03 · A | **Generate a band** — Threshold physical inward distance and intersect with the correct region. Keep a separate corner selector where needed. | Selection over labels, including empty case |
| 02.05.04 · A | **Split hard and soft** — Keep categorical membership exact. Author a second falloff for gradual transitions. State whether coverage is multiplied before or after filtering. | Two named outputs |
| 02.05.05 · A | **Set the pivot** — For stamps mark the contact point, forward and inward axis, physical footprint and safe border. Define rotation and mirroring rules. | Orientation and padding test |
| 02.05.06 · A | **Check exclusions** — Test mortar, gaps, beyond-edge pixels, protected trim and empty masks. Verify that a gray weight cannot become a discrete ID. | Leakage counts and counterexamples |
| 02.05.07 · A | **Exercise consumers** — Use the same field to display an overlay and to mask a test cut. Compare edges after resampling and changing resolution. | Registered previews |
| 02.05.08 · A | **Confirm packaging** — For data textures confirm linear sampling and intended mip behavior in the receiving tool. Measure packing artifacts independently. | Per-channel import comparison |

### 02.06 · Microstructure

**Downstream use** — Clay pits, leather grain, casting and coating relief.

**Reference questions** — R06.

**Bench examples** — `06_pores`.

**Technical dependency joins** — Family 02 at step 4.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.06.01 · B | **Separate scales** — Define a physical swatch size and isolate the small band from the base height and large contact damage. | Band ownership diagram |
| 02.06.02 · B | **Budget sampling** — Compute texels per feature and projected screen width at near, approach and far cameras. Identify unresolvable marks. | Sampling worksheet |
| 02.06.03 · B | **Build one pore** — Specify cavity mouth, rim, depth, aspect and physical pivot. Compare a pit against an inverted bump. | Isolated cross-section |
| 02.06.04 · B | **Build variation** — Create a small distribution of sizes, depth and orientation. Preserve empty areas. Check against multiple independent source regions. | Patch comparisons and range table |
| 02.06.05 · B | **Tile the detail** — Wrap primitives across boundaries by position. Preserve scale and handle mirrored surfaces intentionally. | Offset and multi-repeat tests |
| 02.06.06 · B | **Choose response** — Decide what belongs in normal detail, broad roughness or an aggregate approximation. Avoid double-counting the same relief. | Response-only comparisons |
| 02.06.07 · B | **Stress filtering** — Inspect angle changes, texture mips, motion and alternate sights. Remove unstable energy instead of sharpening every scale. | Motion strip with detail on and off |
| 02.06.08 · B | **Set distance behavior** — Identify the distance or mip at which the effect stops helping. Keep a cheaper fallback and measure it in the target material. | Distance rule and cost delta |

### 02.07 · Fractures and edge damage

**Downstream use** — Reusable missing-volume stamps and mesh notches.

**Reference questions** — Q06, R07.

**Bench examples** — `07_chip`, `07_exposure`.

**Technical dependency joins** — Family 03 at step 2, Family 04 at step 6, Family 05 at step 8.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.07.01 · D | **Select a failure mode** — Separate brittle flake, compressed dent, gouge and crack. Choose a matching substrate and visible condition. | Named break with exclusions |
| 02.07.02 · D | **Reconstruct the intact edge** — Align the unbroken comparison and determine the original planes. Keep the host shape separate from the removed portion. | Intact control with contact axis |
| 02.07.03 · D | **Define local frame** — Set tangent along the host edge, inward coordinate, height normal, pivot and physical bounds. Mark which side is solid. | Orientation diagram and mirrored test |
| 02.07.04 · D | **Block the negative volume** — Carve one dominant facet. Check the outline and depth before any breakup. Flag unsupported dimensions as designed. | Low-detail cut profile |
| 02.07.05 · D | **Shape secondary facets** — Introduce subordinate fracture planes with a visible change in direction. Preserve the dominant break when viewed small. | Primary-only and refined profile |
| 02.07.06 · D | **Build the stamp** — Store removed depth as a positive amount and pair it with a stated subtraction rule. Fade at internal limits and leave the open contact edge meaningful. | Depth field and unit conversion |
| 02.07.07 · D | **Derive exposure** — Generate the fresh interior and transition from the same final removal. Do not repaint the footprint independently. | No exposure outside the cut |
| 02.07.08 · D | **Fit to the host** — Intersect eligible anchors with the selected host edge. Check placement orientation, collisions and overlap policy. Keep structural gaps intact. | Surface and silhouette variants |
| 02.07.09 · D | **Test transfer** — Apply to a second host with a different span at the same scale. Compare volume, depth, profile and bounds. Then challenge a genuinely different shape. | Difference report and domain limits |
| 02.07.10 · D | **Request artistic judgment** — Compare with measured or chosen break families under glancing light and in motion. Reject a recognizable stamp repeated across a wall. | Timecoded review and targeted revision |

### 02.08 · Erosion and weathering

**Downstream use** — Local streaks, gradients, dry zones and wear controls.

**Reference questions** — Q08, R08.

**Bench examples** — `08_runoff`.

**Technical dependency joins** — Family 02 at step 5, Family 05 at step 3.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.08.01 · D | **Name a possible cause** — Locate source, pathway, receiver and protected areas. Separate a documented occurrence from an invented scenario. | Cause sketch with competing explanation |
| 02.08.02 · D | **Define space** — Declare local, world or object coordinates and gravity direction. Use an anchor that survives changes to tiling. | Anchor on rotated fixture |
| 02.08.03 · D | **Create the carrier** — Draw a path, distance from exposure or accumulation envelope without texture detail. Stop or redirect at interruptions. | Plain field over an assembly |
| 02.08.04 · D | **Design the cross-section** — Vary width along a path and decide where deposition, pooling, fading or clean edges are expected. | Cross-section samples and limits |
| 02.08.05 · D | **Add controlled breakup** — Multiply or perturb only inside eligible zones. Keep fine breakup independent of the route and direction. | Carrier plus isolated breakup |
| 02.08.06 · D | **Separate histories** — Keep moisture, dry residue, loss of coating and old repairs independently controllable. Do not equate darkness with physical wetness. | State matrix |
| 02.08.07 · D | **Control repetition** — Compare adjacent bays. Put site-specific marks in object masks. Flip or rotate the host and check gravity remains plausible. | Multi-bay and rotation review |
| 02.08.08 · D | **Review over time** — Compare intact, typical and exceptional presets under consistent lighting. Preserve readable soldier silhouettes. | Three controlled comparisons |

### 02.09 · Particles and inclusions

**Downstream use** — Mortar aggregate, grit and loose fragment footprints.

**Reference questions** — R09.

**Bench examples** — `09_inclusions`.

**Technical dependency joins** — Family 02 at step 5.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.09.01 · B | **Define physical state** — Choose embedded, protruding, loose or airborne. Keep simulated particles outside the static source definition. | State and receiving material |
| 02.09.02 · B | **Identify one inclusion** — Outline and profile one unit with a known or provisional diameter. Decide what happens at the host plane. | Isolated specimen and anchor |
| 02.09.03 · B | **Define size classes** — Set size bins, count per unit area, area coverage and outlier limits independently. Distinguish radius from diameter. | Histogram with units |
| 02.09.04 · B | **Build a shape set** — Provide distinct silhouettes and orientations, not merely scaled copies. Check their behavior on a simple plane. | Shape strip and orientation limits |
| 02.09.05 · B | **Place candidates** — Select permitted regions and spacing. Specify overlap and union rules. Wrap boundary-crossing footprints for tiled patches. | Centers and exclusion overlay |
| 02.09.06 · B | **Resolve height** — Record burial depth and precedence where elements intersect. Use a mask when no independent height is supported. | Intersection sections |
| 02.09.07 · B | **Choose geometry cutoff** — Compare the largest grains as mesh and as surface detail. Assess contact shadows, draw cost and readability in motion. | Transition and proxy rule |
| 02.09.08 · B | **Transfer density** — Double the physical area without scaling grain diameter. Verify average count and coverage over several seeds. | Area-normalized comparison |

### 02.10 · Manufacturing marks

**Downstream use** — Machining pitch, forming marks, mould seams and seam profiles.

**Reference questions** — R10.

**Bench examples** — `10_feed`.

**Technical dependency joins** — Family 01 at step 4, Family 04 at step 3.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.10.01 · A | **Identify the process** — Separate as-made marks from service wear. Identify a likely tool, direction of travel, start and stop evidence. | Process hypothesis or artistic choice |
| 02.10.02 · A | **Define a path** — Set the local tool axis and phase origin. Record whether one part should share phase with the next. | Motion diagram and reset rule |
| 02.10.03 · A | **Build one cycle** — Create one groove or raised trace. Declare pitch, depth and duty cycle, then inspect the section without noise. | Single-cycle curve |
| 02.10.04 · A | **Repeat in units** — Fit a controlled train to a test length. Preserve pitch when the host changes length or UV scale. | Measured peak spacing and run length |
| 02.10.05 · A | **Add bounded variation** — Decouple lateral drift, depth variation and skipped marks. Preserve feed direction and intended pitch distribution. | Baseline and perturbed signal |
| 02.10.06 · A | **Resolve interruptions** — Test cutouts, bent edges, mirrored parts, seams, ends and different fabrication passes. Avoid random marks across unrelated pieces. | Start and stop overlays |
| 02.10.07 · A | **Review reflections** — Rotate a highlight across and along the grooves. Test for unstable high-frequency highlights and interaction with roughness. | Directional response and motion check |
| 02.10.08 · A | **Define reuse** — Approve a specific process family and physical range. A turned ring requires a polar mapping test even when the section transfers. | Second-part evidence and exclusions |

### 02.11 · Organic primitives

**Downstream use** — Leaf alpha, midrib, secondary veins and related silhouettes.

**Reference questions** — R11.

**Bench examples** — `11_leaf`, `11_veins`.

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.11.01 · D | **Choose a specimen** — Separate species, growth stage, damage and front or back. Require appropriate authority for a named species. | Specimen record or explicitly synthetic study |
| 02.11.02 · D | **Set anatomical landmarks** — Mark attachment, apex, blade centerline, width progression, curvature direction and scale. | Guide curve with origin |
| 02.11.03 · D | **Build the main silhouette** — Fit a simple outline. Inspect at small size before adding marginal variation or holes. | Clean coverage mask |
| 02.11.04 · D | **Trace branching** — Place the midrib, origins of secondary branches and taper. Let the graph explain where branches join and terminate. | Topology overlay on the blade |
| 02.11.05 · D | **Coordinate relief** — Generate veins and transition fields inside the same outline. Keep transmitted light, color and height separate. | Containment test and response limits |
| 02.11.06 · D | **Plan alpha behavior** — Separate leaf coverage from atlas padding. Test silhouette coverage at successive mips and against bright and dark controls. | Coverage report |
| 02.11.07 · D | **Add natural variation** — Change curvature, width and local damage under constraints. Preserve attachment point and anatomical identity. | Variant lineup and reference limits |
| 02.11.08 · D | **Test in context** — Fit on a simple card and group. Review wind pivot, mirrored normals and distant breakup in the intended renderer. | Card and cluster comparison |

### 02.12 · Primitive validation and standardization

| Check · owner | Operation | Required evidence |
|---|---|---|
| 02.12.01 · F | **Verify origin** — Check every referenced input, version, allowed action, missing file and inherited restriction. Keep synthetic and measured results distinct. | Dependency audit |
| 02.12.02 · F | **Inspect storage** — Check filenames, linear or color data, channel semantics, numeric bounds, unsupported values, signed ranges and precision after export. | Round-trip error table |
| 02.12.03 · F | **Verify shape** — Measure physical extents, profile height, orientation and pivot. For solids include boundary, normals, degenerate faces and self-intersection checks. | Mesh or section report |
| 02.12.04 · F | **Try a wrong input** — Demonstrate that a known seam, flipped axis, wrong unit or broken reference triggers rejection. | Negative-control evidence |
| 02.12.05 · F | **Test inheritance** — Exercise empty, minimum, typical, maximum and incompatible values. Confirm protected areas and unrelated outputs remain unchanged. | Variation table |
| 02.12.06 · E | **Reproduce independently** — Build from clean files on a fresh path. Compare numeric output with a declared tolerance. Exclude unstable timestamps from artifact comparisons. | Environment and difference record |
| 02.12.07 · F | **Check filtering** — Review seams, aliasing, ringing, motion, level transitions and leaking channels at target settings. Check data after cooking. | Mip and route evidence |
| 02.12.08 · C | **Validate the host** — Measure actual collision, gameplay edge, silhouette and occlusion against the control in the intended build. | Host report or reviewed exclusion |
| 02.12.09 · E | **Verify reference transfer** — Match observation to claim. Identify strongest mismatch and identify where it first appears in the recipe. | Annotated comparison |
| 02.12.10 · F | **Perform a second use** — Ask a new author to apply the released candidate to another case. Record edits, time, incompatibilities and an untrained view. | Transfer evidence |
| 02.12.11 · F | **Check cost** — Measure incremental memory, shader, geometry and render time against the baseline in a representative encounter. Separate source and runtime costs. | Profile delta and budget owner |
| 02.12.12 · H | **Judge the art** — Blind comparison with the target and a known reject. Assess visual plausibility and player readability in motion. Record approved envelope. | Named artistic decision |
| 02.12.13 · DOT | **Freeze the interface** — Pin source, seed, outputs, version, reference release, test record, toolchain, exclusions and ownership. Publish only approved uses. | Immutable release manifest or hold |
| 02.12.14 · E | **Test a withdrawal** — Withhold one source revision and list affected consumers. Verify unrelated work continues and rollback uses an allowed version. | Impact and rollback rehearsal |
| 02.12.15 · DOT | **Handoff to branch 03** — Supply stable socket meanings, defaults, minimum examples and unsupported combinations. Keep an accepted baseline for future changes. | Consumer receipt |
