> **Physical form reference from v2.** In v3, 18 additional stages per family govern material response. Refer to Material-Response-032.md and the live graph for the expanded work.

# 03.1 · Physical form manufacturing

**DOT / Original infantry FPS · Production system v2**

## The failure that changes the dependency tree

We could change a brick's pigment, pattern and damage mask while leaving most of its face perfectly flat. Every edge used the same bevel. A flat backing sat 18 mm behind the wall. The old checks confirmed that the pattern, masks and placements were valid. No one had to show what actually intercepted light.

The first deliverable for a weathered brick is now a dimensioned section through sound clay, a softened lip and an adjacent joint. Make one flat reject and one intended profile. Place them in the same rig. Only expand to a run after someone can point to the physical difference. Keep the rejected geometry for the next generator version.

The same rule applies to any feature. Identify what the player should perceive, what physically causes it and what observation could prove the implementation wrong. A sweater seam needs a moving shoulder. A smooth instrument housing needs a straight reflection across the flat land and a change at the recess. A scoring fix needs an event history that survives duplication and disconnect. The evidence changes with the claim.

### What comes from studio practice

- In [Remedy's material breakdown for Control](https://www.adobe.com/products/substance3d/magazine/control-how-one-senior-environment-artist-created-entire-brutalist-material-library.html), a wood-grain generator served both timber and board impressions in concrete. Apply that idea to one physical signal at a time. Share the board profile and local axes. Give wood and concrete different signs, amplitudes, finish and wear.
- [Riot's environment team](https://playvalorant.com/en-us/news/dev/the-art-of-valorant-map-environments/) describes playtesting the early layout and carrying its constraints into art production. Preserve the original sightline and movement test when adding a modeled reveal.
- [A DICE environment breakdown](https://80.lv/articles/001agt-dice-behind-the-art-of-battlefield-and-battlefront) discusses combining sculpted detail, baking and additional edge geometry in an earlier game. It is a useful reference for deciding where to spend geometry. The exact internal pipeline of any current shooter remains unknown.

The following contracts, stage counts, scripts and decisions are specific to this project. The technical references in the family cards support research into physical behavior. A link does not provide a measured dimension for this depot, calibrated pigment data or permission to extract a texture. The included samples are original synthetic studies.

## What changed at each branch

| Branch | New dependency | Evidence to preserve |
|---|---|---|
| 01 · Reference | State the decision and camera. Acquire dimensions, context and response separately. | Origin lineage, rights and action, control pair, measurement bounds, unknowns, held-out location |
| 02 · Primitive | Build the smallest feature with a physical cause. Define axes, pivot, sign, scale, exclusion, acceptable range and failure case. | Source curve or field, section, intact equivalent, deliberately wrong control |
| 03 · Tools | Put layout and stable identity before decoration. Give tools independent controls for manufacturing, placement, wear and finish. | One local edit, one seed change, host diff, opening and protected-area checks |
| 03.1 · Form | Assemble enough neighboring parts to see contact and cast shadows. Keep color and fine shading off. | Registered depth, neutral left and right views, oblique view, rejected design, intent-specific evidence |
| Surface finish | Assign separate responsibilities to geometry, height, normal, roughness, color and temporary dirt. | Unlit inspection, reflected-light comparison, view at normal distance, material ID record |
| Transfer | Reopen the exported bytes and then the cooked content. Keep asset, lighting rig and camera IDs from the master. | Scale, signed depth, peak and typical errors, mips, collision, motion, build and budget |
| Encounter | Test a second layout with a different owner and a planted failure. | Blind comparison, two team approaches, sprint route, rollback candidate and decision |

The pilot fixes the early color shortcut. B04, B06 and B07 now wait for brick.form. R06 also precedes fine relief and Q07 precedes clean pigment. Import B09 follows the transfer check. K05 waits for brick.decision, which includes the long-wall inspection, the visibility result and the separate Q10 evidence. A failed predecessor holds dependent work on the next planner run.

## How DOT issues work

Run `python dot.py concrete --next` to start a single material. Run `python dot.py --next` for the depot pilot. These commands read the actual working definitions and return at most one packet per available lane. For a long list, the packet shows precisely one inherited checkpoint. It also shows the surrounding decision so the worker can avoid solving a neighboring problem. A saved input pin identifies the revision. If it changes, the old checkpoint list no longer earns credit.

Use the same short cycle for every operation.

1. Name the receiving part and view. A worker making a tie recess needs a panel section, a camera range and a choice of plugged or open tie.
2. Hand over one input revision, a write location, a stop condition and one way the result could be wrong. Reserve all external source and engine files before work. The local planner cannot lock them.
3. Reuse a validated primitive when its units, sign, parameters and use match. Refer to its revision and evidence in the card record. If the bounds change, test the changed range.
4. Build the smallest missing piece. Record the operation, physical extent, neutral control, evidence path and unresolved question. Stop on missing scale, unavailable runtime or conflicting references.
5. Have another person or worker test the defect. A detector that cannot find the known failure has no standing to approve the candidate. Repair the detector before tuning the candidate.
6. Reopen in the next context. The next context for a profile can be one joint. For the full panel it is a corner, then a cooked build, then a moving player. Avoid making an early step depend on an entire level.
7. DOT validates the receipt, checks scope and advances only the branches whose inputs remain current. A human decides art intent, visual quality and release where marked. A receipt records that decision.

The six lanes are a concurrency limit. Within a material, profile and placement can proceed together after the shared parts. The joint waits for both. During review, the other lanes may work on independent material families or gameplay tasks. DOT coordinates, a designated reviewer challenges the work, and an outside human signs the marked decisions. A worker cannot review their own contribution.

## The first manufactured unit, in detail

For fired clay in this depot, give the following jobs separately. The demonstration values belong to this one specimen.

| Job | Build or decide | Check before handoff |
|---|---|---|
| 01 | Choose the exact stock, course, opening and nearest permitted view | Exclude a replacement brick and any repair from the clean sample |
| 02 | Trace two known spans in a rectified elevation | Record pitch separately from actual clay dimensions and joint size |
| 03 | Draw a cross-section from center to lip to mortar | Mark front datum, sign, scale and uncertainty. A dark line cannot set the depth |
| 04 | Create one full face and one closure | Match course height. Preserve the cut direction and local axes |
| 05 | Save an unwarped, undamaged master | A neutral render must still show an intentionally flat face |
| 06 | Give each face two broad curves and a twist parameter | Fit out the plane and check the remaining shape |
| 07 | Construct four independently controlled edge profiles | Preserve corners where a cut or contact should be sharp |
| 08 | Set each unit against the course datum | Compare neighboring setbacks and tilt. Confirm opening clearance |
| 09 | Make a separate bed, then tool horizontal and vertical joints | Check drainage path, joint intersections, lip coverage and gaps |
| 10 | Define protected areas, explicit pins and suppression edits | A changed random seed must preserve artist edits |
| 11 | Subtract one supported notch from a real edge | Check the cut in section. A painted chip is the negative control |
| 12 | Assemble multiple courses around one interruption | Keep adjacent IDs stable when a single unit changes |
| 13 | Inspect clay with two key directions and an oblique camera | Point to a real change in shadow width or occlusion. Verify the quiet control |
| 14 | Add pores, firing colors, roughness and local deposits in separate passes | Avoid double-counting a slope in the geometry and in the normal |
| 15 | Reduce the master and inspect decoded positions | Locate the worst miss. Inspect the local reference and receiving step |
| 16 | Add a return, a long run, motion and a second owner | Reject repeated scars, disappearing corners or changed cover |

### Variation across every square foot

Use several independent scales of cause. A firing batch can affect a group of bricks. A course has a common laying datum. A unit has its own pressure, face, lip and seat. A tool stroke follows a joint. One impact can intersect an edge. Water moves across courses. A pore belongs to a much smaller scale. Give each a stable identity, an extent and an allowed influence. Scope each change to the relevant object or world field. A single random tint per brick fails this test.

1. Place equal-size windows on matching bond phases. In the brick study the windows are 304.8 mm square with 400 mm shifts. Analyze only comparable interior samples. Separately inspect the edges and entire motives.
2. Compare a run with common finish and different physical forms. Freeze the forms and compare a second run of finish variations. If a duplicate disappears only in the colored version, fix the physical source first.
3. Plant a copy with a recognizable chip. Blind the reviewer to the seed map. Confirm the planted copy is found. Remove it and look again across a corner, along the approach and at a sprint.
4. Repeat with the new context and an intentional regular control such as a machined edge. Preserve regular bolt spacing, joints or panel sizes when the manufacturing process calls for them.
5. Record obvious repeated features, edit stability and protected areas. Low correlation alone can reward noise. The reviewer must explain which differences have a plausible cause.

### Five checks before reuse

| Question | Physical evidence | Typical repair |
|---|---|---|
| Does the form survive without maps? | Measure designated interiors separately from joints. Compare the intact and damaged sample. | Change a section, seat, local axis or support region |
| Does light interact with the right feature? | Swap the horizontal direction at fixed exposure. Track the same recess and a fixed pigment mark. | Repair shape, slope sign or a baked directional shadow |
| Does it hold up at a steep angle? | Inspect the actual return, silhouette, seam and contact. A geometric section can reveal a hidden gap. | Add a return or localized mesh. Preserve collision |
| Does reuse give away the generator? | Blind planted repeat, aligned windows and a second use with motion | Move the controlling event to the right host or scale |
| Does the receiver retain the right shape? | Reopen the reduced exchange and the cooked build. Check typical and worst errors, mips, motion, cost and readability | Restore a lost feature, adjust sampling or spend geometry locally |

For clear glass, judge the frame in clay and the pane with transmission, reflected grids and a target behind it. For fabric or rubber use rest and extreme poses. For directional materials check the actual axes. Selective pieces need both deliberately smooth and shaped areas. A single 2D depth grid cannot test an undercut, a back face, interpenetration or transmission. Supply separate sectional views, geometry and motion evidence for those claims.

## Results from this build

| Test | Observed result | What it establishes |
|---|---|---|
| Tilted planar interior | Broad span below 0.001 mm | Merely tilting a plane fails |
| Checker noise | 1.00 mm total span and under 0.001 mm broad span | High frequency detail can fool a single depth-span check |
| Revised brick crop | 1.63 mm broad span in the selected region | This crop survives the synthetic challenge |
| Smooth molded land | Near-zero span passes. Adding broad distortion fails | Flatness can be a requirement |
| Full brick study | 58 retained hosts, 12 recorded events and one pin. Median within-face span 2.3865 mm | Face shape survives removing tilt |
| Exported GLB | 28,508 triangles. 1,082,101 registered positions. Median error 0.246 mm, P95 0.951 mm, peak 2.596 mm | Maximum miss is at local X 3 mm, Z 429 mm. Inspect that edge before joining the next piece |
| Coverage study | At 320 pixels/m, signed error in integrated chip depth went from −22.606% to −0.0042% using a 10 × 10 area estimate and 16-bit storage | The specific small cut survives this numerical test. It does not establish engine filtering quality |

For the shape test, fit a least-squares plane to each mask in millimeters. Subtract the plane. Divide the Gaussian-filtered masked residual by the filtered mask to avoid pulling in zero-valued exterior pixels. Compute the 95th minus 5th percentile for the residual, the broad field and the difference between the two. Keep plane tilt as a separate metric. For transfer compare raw depths at the same coordinates so a shift cannot disappear into a second plane fit.

The synthetic control uses a 1 mm pitch and a 4 mm Gaussian sigma. The limits are diagnostic fixtures. Set real limits from the specified material, evidence uncertainty, viewing distance, renderer and platform before production. A percentage metric requires a nonzero denominator. For a smooth control use absolute tolerances, or normalize to a declared nonzero design tolerance.

The clay master is a front surface. Its perimeter, a full return, shader behavior on a target platform, player motion and a 20-player match need further work. The normal bake clamped 4,498 out of 4,320,000 texels near the tangent hemisphere boundary. Inspect those areas before adopting the transfer. The eight swatches support look development. Four remaining families have manufacturing instructions only.

## Twelve manufacturing cards

The named readings are starting points. Acquire the chosen stock and its controls through branch 01. Each sequence below is a work breakdown for one family. The full inherited card details, stage dependencies, evidence labels and reviewer flags ship with the planner.

### 01 · Fired clay and mortar

**Study included.** Start with `python dot.py brick --next`. The default route contains 407 inherited checkpoint uses.

**Reference lead** · [Brick Industry Association, Manufacturing of Brick](https://www.gobrick.com/media/file/9-manufacturing-of-brick.pdf)

**Control to reject** · Reject a flat card with a strong normal, uniform beveled blocks, identical broken corners or a repeated white deposit. Keep intentionally regular new construction as a separate stock.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Measure a run across whole and partial units, then a joint cross-section and side profile. Identify stock, laying pattern and a repair. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Make a reference bed, full clay face, half closure and local frame. Separate pitch from specified face size. |
| 04 · Shape | Model two section curves, a twist and four independently softened edges. Keep a completely planar control. |
| 05 · Place | Seat each unit against a common course datum with bounded setback and lean. Pin jamb clearances before fitting the end pieces. |
| 06 · Join | Form a separate joint bed. Drag a tool through it and permit isolated excess to cross a lip. Suppress breakthrough under sound clay. |
| 07 · Add history | Cut an edge notch where support and event history permit. Follow the shifted lip, expose the interior and keep the event when depth is zero. |
| 08 · Judge form | Inspect a course from its end. Trace the changing shadow width at the top and underside. Measure interiors after subtracting a fitted plane. |
| 09 · Finish | Add firing variation, interrupted cut traces and sparse mineral grains. Let one damp region cross several units without darkening every joint. |
| 10 · Transfer | Use geometry where the edge projects. Move small pores to the fine normal. Bake the lower mesh in its actual tangent frame. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Place a second return and repeat the same stock across a long run. Preserve corner clearance when quality changes. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 02 · Board-formed concrete

**Study included.** Start with `python dot.py concrete --next`. The default route contains 430 inherited checkpoint uses.

**Reference lead** · [American Concrete Institute, Specifying Architectural Concrete](https://www.concrete.org/publications/getarticle.aspx?m=icap&pubID=51734627)

**Control to reject** · Reject wooden color on a negative imprint, regular pinholes, black painted pits, floating aggregate and a perfect tie decal with the wrong parallax.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Record panel and board widths, seam profiles, tie spacing, finish class and void sizes. Photograph the same pour at two light angles. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Build the form board negative, tie cone, circular plug and a shallow isolated air pocket with a smooth reference patch. |
| 04 · Shape | Lay out the pour in construction order. Keep the panel plane continuous across individual impressions. Register a true edge before distress. |
| 05 · Place | Transfer wood grain with a chosen sign and bounded amplitude. Keep the formwork direction. Distinguish pour lifts from expansion joints. |
| 06 · Join | Define tie center, annulus, plug recess and construction seam. Fit one uninterrupted termination. Protect critical collision. |
| 07 · Add history | Distribute air pockets within a pour. For a broken rim remove paste first and reveal aggregate only in the lost region. |
| 08 · Judge form | Follow a highlight perpendicular to the boards. Check pocket depth and verify tie cones under reverse light. Confirm grain is shallower than panel structure for this stock. |
| 09 · Finish | Vary paste, mineral flecks and repair tone independently. Match roughness to the actual finish. Clean cast and polished stock are separate variants. |
| 10 · Transfer | Keep major recesses and corner loss in geometry at close range. Bake shallow imprints. Compare the historic rough variant with a new panel. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Wrap around a corner and interrupt at a door. Carry pour datums across the join without continuing a tie through the opening. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 03 · Layered wall plaster

**Study included.** Start with `python dot.py plaster --next`. The default route contains 399 inherited checkpoint uses.

**Reference lead** · [National Park Service, Preservation Brief 21](https://home.nps.gov/orgs/1739/upload/preservation-brief-21-flat-plaster.pdf)

**Control to reject** · Reject cracks stamped through every layer, exposed backing on an intact face, a blister with no lift and blanket coarse noise.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Capture a clean region, a patch and a break with exposed layers. Resolve coat count and substrate before assigning damage depth. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Make base, leveling coat, finish skin, patch feather and a trowel-edge profile. Assign thickness and coverage separately. |
| 04 · Shape | Flatten the major plane. Add broad, interrupted overlapping sweeps and one measured raised repair. Mark a quiet interior. |
| 05 · Place | Sequence sweeps against wall corners. End the pass where the tool would meet trim. Keep thin film variation separate from wall bow. |
| 06 · Join | Use signed heights for exposed layers. Compare intact, top-coat-only loss and a deep break exposing the backing. |
| 07 · Add history | Choose one damage origin and direction. Branch a small crack only as far as its layer permits. Limit curling to a detached edge. |
| 08 · Judge form | Rotate light parallel and across the trowel path. Check that smooth skim stays restrained and each chipped lip casts toward the correct side. |
| 09 · Finish | Assign independent values for chalk, rough backing and intact paint. Link exposed texture to actual remaining layers. |
| 10 · Transfer | Keep curled profiles at hero edges. Bake fine drag marks and distinguish a thin scratch from a deep break after mip filtering. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Terminate at a window return and at a patch. Test against the darkest character kit in indirect light. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 04 · Aggregate and bituminous pavement

**Study included.** Start with `python dot.py asphalt --next`. The default route contains 430 inherited checkpoint uses.

**Reference lead** · [FHWA, Distress Identification Manual chapter 1](https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/ltpp/13092/001.cfm)

**Control to reject** · Reject floating gravel, coarse shapes made from white flecks alone, mirrored potholes and sparkling high-frequency normals at distance.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Collect scaled patches for fresh, polished, raveled and sealed states. Record particle size spread, wheel paths and crossfall separately. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Make angular aggregate, binder contact, missing-stone pocket, repair bead and a section through a wheel channel. |
| 04 · Shape | Fix the support plane and broad road crown. Separate deformation of the route from surface-level grain. |
| 05 · Place | Distribute stones in graded sizes and orientations. Set embedment so that contacts are plausible. Group wear along traffic paths. |
| 06 · Join | Intersect binder and stone volumes. Preserve stable particle IDs. Give a patch edge its own cut and filler level. |
| 07 · Add history | For raveling remove particles and retain shallow pockets. For bleeding increase binder coverage. Do not apply both everywhere. |
| 08 · Judge form | Review at shoe height and a low sun angle. Confirm a pit is concave and stones remain partly embedded. Include a recently resurfaced control. |
| 09 · Finish | Split mineral glints, dusty voids, dark binder and any wet film. Carry stains across multiple aggregate units. |
| 10 · Transfer | Retain road-scale contours. Transfer tiny exposed chips to filtered responses. Measure highlights in motion before selecting the far variant. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Connect to curb, drain and patch edge. Check wheel-path continuity, player movement and target readability under wet and dry lighting. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 05 · Sawn timber

**Study included.** Start with `python dot.py timber --next`. The default route contains 407 inherited checkpoint uses.

**Reference lead** · [USDA Forest Products Laboratory, Wood Handbook chapter 3](https://www.fpl.fs.usda.gov/documnts/fplgtr/fplgtr113/ch03.pdf)

**Control to reject** · Reject wrapping the face image onto the end, knots that ignore grain, splits across all boards, repeating screw damage and unmotivated warping.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Identify species group, cut, face, end grain, moisture condition, board width and fastener locations. Collect a second cut as control. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Define longitudinal, radial and tangential directions. Build a growth-ring section, knot, milled edge and fastener seat. |
| 04 · Shape | Slice the growth field into the plank. Relate face and end grain, then add separate bow, cup and twist controls. |
| 05 · Place | Route fibers around knots. Distinguish saw direction from grain. Bind adjacent boards to different local origins and a shared fastening line. |
| 06 · Join | Fit two ends, board spacing and a fastener indentation. Inspect the actual joint at the corner and the alignment of a cut end. |
| 07 · Add history | Limit splits to plausible fiber trajectories and damage history. Keep a newly planed piece next to a weathered piece. |
| 08 · Judge form | Compare longitudinal and transverse profiles. Inspect end-grain continuity, fastener shadows and a raking view of cup. |
| 09 · Finish | Align the fiber response to local flow. Permit stain across boards while retaining individual finish, knots and grain direction. |
| 10 · Transfer | Retain silhouette and board lift. Filter the fine directional response in motion and inspect anisotropy across rotated UVs. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Transfer the same stock to a step and a vertical panel. Confirm fastener placement and that gravity-dependent marks change appropriately. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 06 · Coated sheet steel

**Study included.** Start with `python dot.py metal --next`. The default route contains 407 inherited checkpoint uses.

**Reference lead** · [Metal Construction Association, Oil canning in metal systems](https://www.metalconstruction.org/index.php/online-education/oil-canning-in-metal-roof-and-metal-wall-systems)

**Control to reject** · Reject metallic paint by default, rust around every edge, high noise on precision surfaces and dents through fasteners.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Record sheet gauge where known, folds, fasteners, protective finish, exposed metal and oxidation separately. Use a long reflected line. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Make an unbent sheet, bend section, seam, flange, recess, fastener head and coating stack. Mark which face is the contact side. |
| 04 · Shape | Construct bends and returns at physical scale. Bound broad waviness on unsupported flats. Keep a machined plane as the smooth control. |
| 05 · Place | Seat fasteners on the supported plane. Restrict dents to the local span. Mark protected fittings and sliding interfaces. |
| 06 · Join | Define steel, primer and paint ownership. Keep oxide and dirt separate. Inspect the cross-section of a scratch before changing color. |
| 07 · Add history | Use contact evidence for edge loss and a plausible source for a corrosion trail. A sound panel may have no exposed metal. |
| 08 · Judge form | Sweep a bright straight line across the panel. Inspect waviness, fold continuity, fastening and intact lands with color disabled. |
| 09 · Finish | Compare intact dielectric paint, exposed conductive substrate and dull corrosion under a reflection strip. Assess coating roughness separately. |
| 10 · Transfer | Preserve bends and functional recesses. Bake small abrasions and test filtering of sharp reflected lines in motion. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Reuse a panel beside a jamb and a smaller service box. Change the mounting pattern and recheck the fold, fit and reflections. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 07 · Bedded sandstone

**Study included.** Start with `python dot.py stone --next`. The default route contains 438 inherited checkpoint uses.

**Reference lead** · [National Park Service, Glossary of Historic Masonry Deterioration](https://home.nps.gov/orgs/1739/upload/book-glossary-masonry-deterioration.pdf)

**Control to reject** · Reject stripes confined to albedo, identical spacing, unrelated faces on a return and soft inflated noise replacing facets.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Identify stone type, bedding, block scale, joint orientation, tooling and weather exposure. Inspect a face and its return together. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Construct a 3D bedding datum, block section, splitting plane, exposed ledge, grain patch and contrasting lithology control. |
| 04 · Shape | Cut the block through the same strata on adjoining planes. Define primary facets and a separate worked face. |
| 05 · Place | Space bands nonuniformly. Let a fissure interrupt the rock and the same layer emerge at the correct point on the return. |
| 06 · Join | Resolve blocks, geological joints and actual mortar separately. Control thin ledges by bedding depth. |
| 07 · Add history | Use differential erosion and occasional delamination aligned to beds. Reserve a cross-cut break for an identified event. |
| 08 · Judge form | Follow the bed across a corner with reversed light. Inspect the slope of the ledges and where a broken flake interrupts them. |
| 09 · Finish | Vary mineral response within bands. Show a restrained freshly cut face and the exposed face. Prevent dark seams becoming painted shadows. |
| 10 · Transfer | Keep projecting shelves and holes that affect silhouette. Bake shallow grain with a separate distant response. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Assemble a wall end and a tread with the same material. Check that orientation, chipping and top-facing deposits remain consistent. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 08 · Injection-molded housing

**Study included.** Start with `python dot.py polymer --next`. The default route contains 366 inherited checkpoint uses.

**Reference lead** · [Protolabs, Injection Molding Guide](https://www.protolabs.com/resources/guides-and-trend-reports/injection-molding-guide-process-design-tips-materials/)

**Control to reject** · Reject a shell covered in stone noise, a painted screw recess, a parting line through a control and constant dirty wear on inaccessible areas.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Identify resin finish, pull direction, part split, thickness changes, fastening bosses and hand-contact zones. Record a smooth land. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Build a shell section, radiused corner, draft wall, parting line, recessed seat and fine mold-grain patch. |
| 04 · Shape | Shape the unbroken casing first. Validate the smooth plane and highlight before introducing small detail. |
| 05 · Place | Place mold features in local tooling coordinates. Put sink only over an evidenced mass change. Maintain clear fastener access. |
| 06 · Join | Resolve two shell halves and the clearance seam. Keep through openings independent of a cosmetic groove. |
| 07 · Add history | Allow a sparse contact rub and local scratches. Verify an unhandled control. Never add corrosion to bare resin. |
| 08 · Judge form | Use a moving strip reflection over the quiet land, with a second view across the lip. Reject both missing features and over-texturing. |
| 09 · Finish | Break reflection using a fine, bounded mold grain and local polish. Avoid coarse displacement on a smooth case. |
| 10 · Transfer | Keep silhouette, openings and seats. Transfer faint grain to roughness or a fine normal. Test near-camera mip behavior. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Place a second housing at a different angle. Compare seam registration, labels, contact and clearance in the intended animation. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 09 · Heat-treated glazing

**Workflow only.** Start with `python dot.py glass --next`. The default route contains 288 inherited checkpoint uses.

**Reference lead** · [National Glass Association, Optical distortion in heat-treated glass](https://www.glass.org/sites/default/files/2023-06/FB18-08_2023_Methods_Measuring_Optical_Distortion_Heat-Treated_Flat_Glass.pdf)

**Control to reject** · Reject opaque-looking transparent glass, excessive waviness, one-way tactical visibility and a reflected highlight fixed to the texture.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Identify single or multiple panes, edge treatment and frame depth. Capture straight reflected lines and a target behind the pane. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Make a pane section, ground edge, spacer, gasket and framed cutout. Keep single-surface approximations explicit. |
| 04 · Shape | Build the plane, perimeter and thickness. Allow only supported bow or roller-wave cues. Preserve an undistorted central control. |
| 05 · Place | Align the surface with both frame returns. Separate any manufactured wave from reflections in the environment. |
| 06 · Join | Verify the edge seal, frame and spacer. Ensure the intended number of layers and no duplicate coplanar faces. |
| 07 · Add history | Keep temporary dirt, permanent scratches and break state separate. A missing pane is a state change affecting gameplay. |
| 08 · Judge form | Inspect a reflected stripe grid and a target through the pane from both directions. A gray clay render only answers the frame question. |
| 09 · Finish | Test reflection, transmission and dirt under bright exterior and dark interior. Define a fallback for the intended renderer. |
| 10 · Transfer | Retain the silhouette and seal. Test sorting, quality tiers, temporal ghosting and a cheaper pane representation. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Compare opposite teams through the window under day and backlight. Confirm collision, visibility and break state agree. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 10 · Woven fabric

**Workflow only.** Start with `python dot.py fabric --next`. The default route contains 366 inherited checkpoint uses.

**Reference lead** · [CottonWorks, Weaving basics](https://cottonworks.com/learning-hub/weaving/weaving-basics/)

**Control to reject** · Reject projected weave sliding on the body, stitched shadows, constant folds on moving limbs, moiré and invisible hand contact.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Identify warp, weft, yarn spacing, seam allowance, layers, load and two extreme poses. Include an unstretched control. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Make yarn crossing, repeat, topstitch, fold section, hem and tension landmarks. Store the direction per pattern piece. |
| 04 · Shape | Fit pattern pieces to the posed body. Place broad folds from anchors and compression before applying weave. |
| 05 · Place | Map flow to the cut pattern. Maintain scale and direction across deformation. Break continuity only at a real seam. |
| 06 · Join | Resolve overlapping hems, contact with equipment and compression at joints. Check seam volume and stretch. |
| 07 · Add history | Use localized fray, fading or rubbing at high-contact regions. Keep a new garment variant. |
| 08 · Judge form | Inspect a neutral turntable and several extreme poses. Track fold motion, seam registration and silhouette through transitions. |
| 09 · Finish | Separate yarn response, fuzz and weave frequency. Test moving highlights with the principal directions marked. |
| 10 · Transfer | Retain structural folds and contact. Filter weave into the far response. Compare temporal shimmer on moving limbs. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Fit a glove and inspect finger flexion, then inspect a remote sleeve while sprinting. Repeat across team variants. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 11 · Molded rubber

**Workflow only.** Start with `python dot.py rubber --next`. The default route contains 407 inherited checkpoint uses.

**Reference lead** · [Canadian Conservation Institute, Rubber components](https://www.canada.ca/en/conservation-institute/services/conservation-preservation-publications/canadian-conservation-institute-notes/rubber-components-industrial-collections.html)

**Control to reject** · Reject a contact shadow crossing empty space, stretching through rigid anchors and random cracks on new stock.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Identify stock, profile, mold split, load, compression, aging and contact region. Compare loaded and unloaded states. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Build a lip, groove, rounded tread block, flexible section and compression stop. Include a new unaged control. |
| 04 · Shape | Set the neutral cross-section and volume. Profile the contact flattening as a separate state. |
| 05 · Place | Route molded pattern along the correct tangent. Place wear on the contact side, and deformation around anchors. |
| 06 · Join | Fit seal, jamb and adjoining surface. Test against penetration under maximum deformation. |
| 07 · Add history | Use supported cracking or polish at bends and load zones. Keep embedded dirt independent from cracking. |
| 08 · Judge form | Compare compressed and relaxed contact shadows and the visible gap with plain gray material. |
| 09 · Finish | Control smooth, rough and dusty response separately. Test a damp edge under a broad highlight. |
| 10 · Transfer | Keep meaningful grooves and silhouette. Bake fine grain. Recheck the gap at every LOD and deformation extreme. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Move the gasket to a second aperture or test tread in a walking cycle. Verify sound and ground contact stay synchronized. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

### 12 · Compacted gravel and soil

**Workflow only.** Start with `python dot.py soil --next`. The default route contains 397 inherited checkpoint uses.

**Reference lead** · [FHWA, Gravel Roads Construction and Maintenance Guide](https://www.fhwa.dot.gov/construction/pubs/ots15002.pdf)

**Control to reject** · Reject a color-only rut, floating stones, repeating tracks at every tile boundary and frame-dependent cover.

| Stage | Work for this stock |
|---|---|
| 01 · Acquire | Record crown, drainage, rut direction, aggregate sizes, loose shoulders and a clean cross-section. Separate dry from saturated state. |
| 02 · Set the brief | Approve scale, exclusions, sample regions and separate error budgets. Document uncertainty and a held-out example. |
| 03 · Make parts | Create a graded support, embedded stone, loose fragment, compacted strip and a runoff-channel section. |
| 04 · Shape | Fix major elevation and flow routes. Preserve the traversal surface separately from decorative grains. |
| 05 · Place | Distribute coarse clasts then fine fill. Respect gravity and exclusions. Assign burial depth and orientation before adding color. |
| 06 · Join | Resolve shoulder and curb contact. Test the boundary between compacted and loose material with a side view. |
| 07 · Add history | Carve a coherent rut and displace material to its edges. Route runoff according to slope. Reserve unaffected ground. |
| 08 · Judge form | Review a raking cross-section of the track, shoulder and drainage. Check for hovering fragments or false cover. |
| 09 · Finish | Add a dry dust layer, localized fines and dampness under the appropriate state. Avoid painting arbitrary puddles. |
| 10 · Transfer | Keep meaningful depressions and outlying stones. Bake small fragments and transition their response in motion. |
| 11 · Reopen | Reopen the cooked build on the named platform. Repeat the form test, move the camera and check cost, collision and mips. |
| 12 · Check reuse | Cross from gravel to concrete. Verify contact, collision, footstep type and cover parity between tiers. |
| 13 · Decide | Compare the known failure and the candidate in the receiving context. Record the verdict, scope, revision and rollback. |

