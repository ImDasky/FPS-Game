# 03.2 · Material response and surface composition

**DOT • Depot pilot • Production system v3**

The first work order is a pair of physical samples and one question. Can we distinguish a dark fired patch from a damp one after moving the light? Make that distinction on the same registered face before asking a worker for a wall, a texture atlas or a general rain shader.

This chapter adds 18 stages, 120 individual operations and 13 specific instructions for each of 12 material families. The executable planner connects them to branches 01, 02, 03 and 03.1. Sections on evidence, tests and implementation describe the supplied system. Studio examples describe public work on the named projects. The numerical limits, work assignments, game scale and task counts are project decisions.

## Start with the proof

Open Response-Lab-032.html and alternate between Damp and Film. Compare the joint on the brick with the paint beside the upper fastener on the steel. Switch the key. The strip light stays fixed, so a reflection of that strip may stay visible when the key moves. Change the strip or camera separately to test the reflection itself.

The original masonry master supplies a 400 × 260 mm area, with X from 720 to 1120 mm and Z from 1450 to 1710 mm in the opening frame. This includes the pinned r015c004 event. The metal uses the previous 360 × 228 mm shaped panel. Each stock has one fixed pose and camera. Material inputs are sampled on a 0.25 mm grid. Physical surface vertices stay at the original 1 mm spacing. These are working scales for this study.

| State | Change made | What must stay fixed |
|---|---|---|
| 01 · Stock | Apply the control stock. The panel, including its fasteners, receives continuous test paint. | Host geometry, chip, dent, panel fold and UV frame |
| 02 · Service | Add mineral deposits on the brick. On the panel reveal primer, bare steel, oxide, a scratch and transported residue. | Physical shape, illumination, perspective and identity |
| 03 · Damp | Change the apparent base response on eligible porous regions using a separate uptake field. | Roughness, normals, metal coverage and absence of a top film |
| 04 · Film | Add a reflecting interface with independent coverage, normal, index of refraction and roughness. | All substrate inputs from state 03 |

The service label describes a material experiment on the existing geometry. The fresh steel control still has the dent. The first state does not reverse a physical impact. To test a new impact, commission a second shape from 03.1, then repeat these states.

The work is synthetic. Moisture uses artist-directed paths and the signed relief of the surface. It does not calculate capillary transport, fluid conservation or drying time. The liquid is a thin coat approximation. Planar pools, transparent panes, layered fabric and broken returns need separate models. Only brick and metal have the four-state study. The other ten families have work instructions.

## How documented studio practice informs the design

| Public source | Documented practice | DOT implementation |
|---|---|---|
| [Activision, Real-World Measurements for Call of Duty Advanced Warfare](https://research.activision.com/publications/archives/real-world-measurements-for-call-of-dutyadvanced-warfare) | Real-world measurements informed both game inputs and the team's intuition about plausible values. | Keep a known stock sample and a reference rig. Record why a value is plausible, including uncertainty. |
| [Danny Chan and Michal Iwanicki, Reflectometer Material Capture](https://www.activision.com/cdn/research/Reflectometer_Material_Capture.pdf) and [Activision overview](https://research.activision.com/publications/2024/11/Reflectometer_Material_Capture) | A reflectometer developed during WWII sampled directional response. The paper discusses separate calibration for diffuse and specular reflection and fitting the reduced model. | Keep observations apart from inferred shader parameters. Use measured angles for fitting and untouched angles for testing. A photograph alone cannot identify all parameters. |
| [DICE, Brown and Hamilton, GDC 2016](https://media.gdcvault.com/gdc2016/Presentations/Brown_Kenneth_Hamilton_Andrew_PhotogrammetryStarWars.pdf) | The scan workflow used object-space normals and cavity information to help remove ambient lighting. The team also demonstrated reusable multichannel detail. | Keep the source capture, removal mask, cleaned color and uncertain regions separately. Preserve real pigment changes. |
| [CD Projekt Red, Cyberpunk 2077 material pipeline](https://www.adobe.com/products/substance3d/magazine/cyberpunk-2077-a-world-full-of-substance.html) | Shared material templates, object-specific masks and fine blending masks with normals let artists iterate on a stock independently. Their authoring preview and engine were deliberately aligned. | Store surface stock, local coverage, edge breakup and preview calibration independently. This system makes an offline pack. It does not reproduce their compute-based runtime. |
| [Activision, Practical Multilayered Materials in Infinite Warfare](https://research.activision.com/publications/archives/practical-multilayered-materials-in-call-of-dutyinfinite-warfare) | Complex surfaces can be treated as several media with distinct response and physical attributes. | Separate adjacent material coverage from stacked media. A clear interface can remain over a visible substrate. |
| [Activision, Material Advances in Call of Duty WWII](https://research.activision.com/publications/archives/material-advances-in-call-of-dutywwii) | The team related average normal length to gloss when building mips and treated cavity occlusion as a rendering problem. | Keep pre-normalization statistics, compare to supersampled shading and test a cheaper baseline independently. The prototype uses its own heuristic. |
| [Remedy, Control material library](https://www.adobe.com/products/substance3d/magazine/control-how-one-senior-environment-artist-created-entire-brutalist-material-library.html) | A wood generator was reused for timber and board impressions on concrete. | Share the board geometry signal. Let each receiving material own its response, sign, finish and wear. |
| [Riot, The Art of VALORANT Map Environments](https://playvalorant.com/en-us/news/dev/the-art-of-valorant-map-environments/) | The environment team describes progressing from a playable layout through art blockout and production while protecting layout and performance. | Preserve the original target route and graybox comparison when a more reflective finish enters a contested space. |

These sources establish individual techniques. They do not disclose the complete current Battlefield or Call of Duty production pipeline. The process here combines transferable ideas into an original workflow.

## The assets that come before a material

Every line below can be a separately revised asset. Author each primitive against a positive control, a deliberately wrong input and the first receiving sample. Give DOT the interface so one material can reuse a tool without inheriting another material's style.

| Reusable input | Minimum deliverable | Smallest test and reuse rule |
|---|---|---|
| Camera and light fixture | Scale, rig ID, pose, light extent, exposure and working transform | Recapture fixed neutral and specular standards. Recalibrate after changing the lens, rig or processing. |
| Calibrated observation | Source ID, region, raw samples, valid range and uncertainty | Independent repeat and a reserved angle. Never replace observations with fitted values. |
| Material section | Layer names, physical order, opacity, thickness if known, normal orientation and possible breaches | Draw a single cut from untouched stock to its deepest justified exposure. |
| Ownership field | Stable IDs, boundary coordinates and mutually exclusive fractions for currently visible stock | Full coverage, zero coverage, overlap, empty support, mirrored seam and moved host |
| Batch palette | Linear swatches with distribution, batch and allowed range | Two neighboring parts share a lot but retain individual variation. Preserve a clean sample. |
| Inclusion primitive | Local axes, physical size distribution, density, sign and allowed host | One visible grain, one subpixel grain, one forbidden area. Share its placement rule separately from its color. |
| Interface coupon | One smooth planar target, one curved target, material class, F0 or IOR, roughness and a declared shader | Compare a narrow strip at several view angles. A flat plate alone cannot establish the entire lobe. |
| Residual slope | Signed height or tangent correction, pixel pitch, basis and parent surface digest | Flat input identity, U and V sign ramps, mirrored island, strong-detail case and a rotated receiver |
| Broad damage footprint | Contact or exposure source, wear depth, protected faces and edit history | One deep breach plus a neighboring intact region. Change one event and check the unrelated IDs. |
| Fine boundary | Short signed edge profile, residual detail normal and support width | Break up the transition without introducing coverage in either pure interior. |
| Removal model | Order of loss, abrasion field and upper-layer thickness | Sweep a moving cut through one real section. Keep a partially exposed intermediate. |
| Transport record | Source, downhill or contact path, receiver, shelter, termination and relative time | Remove the source, rotate the host and block the path. Preserve older fixed damage. |
| Deposit stock | Independent reflectance, grain, coverage, support and removal eligibility | Compare dirty, brushed and washed areas under two lights. Inspect thickness at grazing angle. |
| Uptake policy | Per-owner eligibility, magnitude bounds and a dry reference | Damp porous control and sealed control, both with zero free film |
| Film interface | Surface coverage, optical model, independent normal and optional support depth | Switch it off while keeping uptake constant. Restore it over dry sealed paint. |
| Encoded sentinel | Color midpoint, scalar midpoint, known stepped normal, conductor extremes and thin edge | Send through the same cook path as the asset. Inspect decoded values, orientation and reduction. |
| Distance control | Reference radiance, phase, level, angular cases and motion path | Compare filtering methods on held-out cases. Reject oversmoothing and unstable highlights separately. |

A reusable primitive needs a stable identifier, revision, coordinate frame, physical units, declared valid interval, source scope, owner, generator revision, seed namespace, input digests and receiving use. If a prior unit meets that interface, record its revision and the transfer check. Request a new unit only where the old contract fails.

## Where 03.2 attaches

1. **01 collects all six material evidence groups.** FORM and CONTEXT establish the stock and the physical environment. RESPONSE, LOBE, STACK and CHANGE answer separate response questions. The planner surfaces downstream questions at intake so the collector can make one considered acquisition.
2. **02 creates reusable signals.** Retrieve profiles, masks, local frames, manufacturing traces, inclusion populations and filters. Separate the source field from its use on a specific asset.
3. **03 generates placements and tools.** Preserve stable IDs, deterministic individual edits and the coverage-aware bake from the earlier correction. Branch 03.2 never derives physical identity from pixel brightness.
4. **03.1 approves form without maps.** A failed section, silhouette or contact goes back to its source. Color cannot rescue it. The response contract binds the SHA-256 of the approved depth array.
5. **03.2 composes and challenges response.** Build independent branches for pigment, interface class, fine relief and service history. Merge only after their own tests. The brick pilot also routes B04 through B07 into this join.
6. **03.1 handles the geometric transfer and cook.** The response package must be complete before export. After cooking, 03.2 verifies actual channel readback, angular comparisons, rendering cost and tier. The existing repetition test and the new receiving encounter precede the final material decision.

The previous edition bundled the response in a single finish step. That step is now the human package review. The new response checks run before and after it. A corrected angular observation invalidates the fit and affected descendants. It can leave a sound mesh and unrelated material regions valid. A changed template or approval policy can invalidate more work. Never copy old approval pins to a new definition.

### Reference work order

| Record | Minimum usable evidence in this project | If unavailable |
|---|---|---|
| FORM | Dimensioned or measured stock and uncertainty | Use an explicitly synthetic study only |
| CONTEXT | Observations from two independent origins | Obtain another origin. A recrop does not count. |
| RESPONSE | Calibrated patch, chart, profile, illumination and processing record | Use qualitative appearance guidance without numerical production approval |
| LOBE | Calibrated angular series with three or more distinct angles, radiometric scale and source extent | Collect more angles. Broad area lights can hide narrow lobes. |
| STACK | Measured, specified or direct on-site section with an identifier | Record an explicit single-medium section if supported. Do not invent an intermediate layer. |
| CHANGE | Matched state and control IDs, source or documented exclusion | A clean or sealed design may use an absence control. No manufactured damage is required. |

For a real capture, preserve the original raw data and an unmodified record of the lens, aperture, shutter, gain, light placement, scale and capture time. Include a matte neutral reference with known reflectance and a specular control. Record the light source's angular size at the sample. Avoid exposure compensation between conditions. Calibrate the response if changing exposure is necessary. Reject clipped, blurred, contaminated and unregistered regions. An automatic grade can hide a mismatch.

A cross-polarized pair can help isolate surface reflections for suitable materials. Record the polarizer states, correct for different transmission, register the pair and inspect leakage. A polarizer does not turn a metal, fabric or translucent sample into a clean diffuse measurement. Where the scattering assumptions fail, retain the angular evidence and investigate the proper model. A display screenshot cannot supply absolute albedo or F0.

**The test rig needs a concealed comparison.** Decide the stock, light, angle, patch and motion cases used for fitting and the ones withheld. The planner requires distinct fit and held-out IDs and checks that the numeric reference stays fixed. Whoever controls the raw evidence must actually withhold the reserved observations. The planner cannot keep a file secret from a worker with read access.

## Working rules for composition

### 1. Assign the physical cause first

An exposed steel scratch has a measurable support region. Its origin is loss of paint and primer. The weight for bare steel shrinks again where oxide covers it. A brown streak can extend below the damage without exposing any steel. The steel response must stop at the true metal boundary even when the stain continues. Conversely, a transparent upper film can reflect light while the steel beneath remains visible.

For mutually exclusive visible regions, enforce nonnegative weights and a sum of one. In the supplied metalness representation, the conductor field equals the sum of exposed conducting weights. The opaque core of a painted coating is insulating. Fractional metalness can represent mixed pixel coverage at a boundary. A transparent water or varnish interface needs its own treatment. It is outside that ownership sum. See [Epic's physically based material inputs](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine).

For an opaque top layer, use one minus its coverage to suppress the layer below. Repeat in stack order. A height-based transition can modify the boundary only where both materials are eligible. Use a shared physical datum. Never compare unrelated normalized black-to-white height ramps as physical elevations. A simple edge control is to multiply fine breakup by four times the coarse coverage times its complement. That factor vanishes at both endpoints. Preserve explicit protected areas afterward and run an overlap test.

### 2. Work in the right numeric space

Decode stored color into a declared linear working space before compositing and filtering. With sRGB primaries and the sRGB transfer curve, an equal mix of black and white encodes to about 0.735, approximately code 188 out of 255. Encoded midpoint 0.5 decodes to about 0.214 linear. A shader reading roughness 0.5 as color could therefore receive a dramatically different control.

Base color storage uses sRGB in this bridge. Masks, roughness, metalness and normal encodings use linear data. Do not gamma-correct a scalar merely because it travels in an RGB file. A mixed normal is a vector operation. A mix of two lobes may require two evaluations. Arithmetic averaging of the roughness values does not generally reproduce their angular response.

The study's custom RGB pack is **film weight, roughness, metallic**. The red channel is never ambient occlusion. For glTF metallic-roughness delivery, explicitly route roughness into green and metalness into blue, use linear sampling and keep the film in a supported separate interface or a documented approximation. Do not automatically bind this file to an occlusion slot. See the [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) and [Epic's texture mask guidance](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-texture-masks-in-unreal-engine).

### 3. Give every frequency one job

Use geometry for silhouette, contact, large occlusion and visible parallax. Measure what remains in the receiving frame. For signed residual height in mm with pitch in mm, differentiate in the local horizontal and vertical axes. Normalize the vector built from the two negative derivatives and a positive unit Z. The sign control is a ramp with known uphill direction along each texture axis.

When two detail fields describe additive heights in the same frame, combine the heights before differentiation. When secondary detail belongs on an already oriented tangent surface, reorient it over the base. See [Barré-Brisebois and Hill, Blending in Detail](https://blog.selfshadow.com/publications/blending-in-detail/). When one material replaces another, mix by the coverage policy instead. Check a mirrored seam and the final triangulation. The portable maps in this package use tangent +Y. Test the actual target convention and flip once if the result requires it.

Store subpixel statistics before renormalizing downsampled normals. A field of alternating steep slopes and a perfectly flat surface can have the same normalized average normal. Their highlights need different treatment. The study compares a plain roughness mean with a tunable approximation using the root of the mean squared roughness plus 0.45 times the loss of mean normal length, clamped to the unit interval. That coefficient is an experiment. It has no standing as a project-wide physical constant.

### 4. Test reflection at more than one angle

For a simple smooth dielectric boundary in air with real index n, the normal-incidence reflected fraction is ((n−1)/(n+1))². For n equal to 1.5 this yields 0.04. This is a starting model with assumptions. Absorbing conductors and layered or scattering materials need different evidence. Keep renderer-specific specular sliders separate from physical F0.

The numerical probe uses a one-channel direct specular lobe with isotropic GGX, separable Smith masking, Schlick Fresnel and alpha equal to roughness squared. It omits multiple scattering, diffuse light, self-shadow, area lights and complex layers. For background see [Physically Based Rendering, Roughness Using Microfacet Theory](https://www.pbr-book.org/4ed/Reflection_Models/Roughness_Using_Microfacet_Theory).

The deliberately wrong pair (roughness 0.59, F0 0.113665) matches the normal-incidence peak of the generated control (0.46, 0.042) under this model. At that direction the peak scales as F0 divided by roughness to the fourth power. Five angles were used for a joint fit after adding a small deterministic perturbation. Three other angles, 8°, 41° and 68°, were reserved. The recovered pair was approximately 0.45969 and 0.04204. Its worst relative error on those angles was 0.82%. The incorrect pair reached about 406%. Relative errors inflate in dim parts of a lobe. Inspect absolute error too. These results verify the probe's ability to expose an ambiguity. They do not measure the rendered brick, steel, or an actual game engine.

### 5. Write a history, then apply weather

Order always matters. Dust applied yesterday may be removed by rain today. Dust applied after drying may sit on a dried stain. Use an event ID, source, influence, reachable region, protected region and a recorded position in the timeline. Every event must state which channels it can modify, which must remain invariant and how to restore the prior state. A change in roughness should leave stock IDs alone.

In this study, the service layer includes a prior deposit history. The damp control changes the underlying apparent color without changing its roughness or metallic coverage. The film control changes the upper reflection while preserving that damp base. This isolation makes an error traceable. Actual materials can change several properties together. Calibrate those couplings after proving their independent controls. For porosity, wetting and surface films see [Sébastien Lagarde's wet surface analysis](https://seblagarde.wordpress.com/2013/03/19/water-drop-3a-physically-based-wet-surfaces/) and [his discussion of directed weather effects](https://seblagarde.wordpress.com/2014/05/03/weathering-and-aging-effects/).

### 6. Preserve the receiving game

Set a budget with the target platform and a known encounter before adding layers. Record the active material permutation, pass timings, texture residency, cold-stream behavior and peak frame cost. A 20-player limit does not establish a GPU budget. Include the view with the most visible players and overlapping effects. Compare a matched quiet route and a full match. Recheck motion after the lower quality tier selects its own representation.

Bake stable layers when the measured result permits. Keep a parameter or a mask dynamic only when the designer needs the change in play. Consider separate materials for physically separate parts. Check the draw-call tradeoff on the actual target. [Epic's layered materials guidance](https://dev.epicgames.com/documentation/en-us/unreal-engine/layered-materials-in-unreal-engine) explains why blending several evaluated layers has a cost.

For a wet doorway, test a stationary target, no target and a moving target. Use both team approaches, bright and dark positions, sprint and aim, cold and warm streaming, and matched lighting. Compare detection, false positives, exposure recovery and the collision and shot result. A different impact sound or footstep is a design decision. Preserve gameplay material tags through cosmetic state changes unless the gameplay contract explicitly changes.

## What the diagnostic results actually show

| Probe | Result | Decision |
|---|---|---|
| Sixteen Blender frames | All sixteen decoded RGB buffers are distinct. A planted metadata-only variant is rejected. | Keep a pixel comparison for every known active toggle, plus an intentionally unchanged control. |
| Brick after service | Visible coverage averages 82.03% clay, 14.17% lime and 3.80% deposits. | This is one synthetic recipe. Approve a different stock from evidence. |
| Sheet after service | Exposed conducting fraction averages 1.86%. Opaque paint, primer, oxide and deposits occupy the rest. | Check metalness against visible coverage, especially at the scratch and fastener. |
| Damp transition | Mean change in linear RGB across the entire brick patch was 0.02555. The coated panel changed by 0.00067. | Preserve a distinct response on sealed paint. The two fields and their exposures differ, so their ratio is not a material property. |
| Wet export, reopened | Maximum absolute linear RGB component error was 0.00360 or less. Largest scalar error was below 0.00197. Normal direction differed by at most 0.358°. | The 8-bit interchange files survived this fixture. Compression, streaming and engine conversion remain untested. |
| Filter trial | The candidate reduced mean absolute error in 17 of 18 brick cases and 10 of 18 sheet cases. | Keep the simple baseline. The correction needs stock-specific investigation, especially around the sheet's narrow reflection. |

The filter test compares a 512 × 512 sample per stock at levels 1, 3 and 4 with two grid phases and three light angles. It filters full-resolution direct specular radiance as the target and compares it to shading the reduced inputs. All samples use the same dielectric F0 to isolate slope and roughness. The test is deliberately narrower than a full metal shader. Its counts are comparisons over these 18 conditions, not a statistical estimate of quality in a game. A candidate that loses at a critical angle needs a deliberate choice, even with more wins overall.

The first steel render created different PNG files with identical image content. The scene was still showing the final state. The current renderer reopens the packed project, activates the requested scene and verifies the five state switches before rendering. The new test decodes the image content as a separate check. Pixel differences by themselves do not establish artistic correctness. A change in sampling noise could create a difference. Keep the same seed, match framing, inspect the designated regions and compare unchanged controls.

## DOT operating sequence

The live entry point remains dot.py. The pilot contains 82 original tasks and 31 stages per bound family. The default brick, metal, polymer and fabric bindings produce 206 tasks. Running all twelve families produces 454. A single surface uses 13 earlier stages plus the 18 new ones. The 120 response cards are reusable definitions. Do not ask a worker to make 120 new assets every time.

| Lane | Main responsibility during 03.2 | What the worker must leave untouched |
|---|---|---|
| A | Material regions, event source, deposition and removal | Global shader, media reflectance and receiving geometry |
| B | Interface model and highlight fit | Base palette and exposure of the control rig |
| C | Fine slope, frames and transition detail | Approved plate geometry, gameplay collision and pinned IDs |
| D | Pigment, coating and water behavior | Independent measurements and acceptance thresholds |
| E | Calibration data, channel assembly, filtering and export | Review verdicts and game balance decisions |
| F | Contract, independent comparisons, cooked tests and encounter review | Producer's candidate files and hidden reference observations |

DOT coordinates the lanes and resolves dependencies. An independent second reviewer is still required for work authored by F. Human sign-off applies at marked decisions. Each scheduled lane receives a single operation with a source revision, allowed path, a challenge, an expected artifact and a stop condition. The local planner does not start sessions, authenticate reviewers or reserve files between polls.

**Example dispatch after the contract.** A can partition visible stock while E registers the capture. With both accepted, D can prepare clean pigment, B can classify interfaces, C can establish fine relief, and A can route a historical event. The lobe fit waits for interface and detail. Water waits for the event and the finish stack. Dust waits for the event and the support boundary. E assembles only after all inputs and the existing brick tasks have passed. F evaluates the held-out rig before E filters and packs. Unused lanes may process independent material families.

### A single dispatch inside the water branch

| Field | Value for the example |
|---|---|
| Task | brick.r_water |
| Card | 03.2/r_water/02 · Test pore uptake |
| Dependency receipts | brick.r_event and brick.r_coating with their exact upstream revisions |
| One edit | Change the absorbed state on the approved porous mask while setting free film to zero |
| Protected inputs | Form, placement, host IDs, roughness, upper interface, conductor coverage, exposure and seeds |
| Positive control | A marked porous region changes in the calibrated direction |
| Negative control | Apply the same operation on a sealed protected patch and detect the leak |
| Output | Uptake-only comparison, region measurements, protected differences and the exact recipe revision |
| Stop | No supported uptake sample, a changed host, unregistered controls or a failed invariant |

The next operation tests the upper film with the substrate fixed. Any intentional coupling comes later. If the contract explicitly excludes water, run a dry, disabled or prohibited-state challenge and record the supported absence. Do not manufacture wet content or mark an unrun job as passed.

### Planner and evidence formats

Use a new state snapshot when migrating from v2. Run the commands from the package root.

```sh
python dot.py
python dot.py brick --next
python dot.py brick --inspect brick.r_water
python dot.py --inspect metal.r_lobe
python dot.py --state run/state.json --next
python dot.py --state run/state.json --json
python response/lab/check.py
python response/lab/probes.py
python verify.py
```

The inspect command reveals all operations and their affected descendants for planning. It never dispatches or bypasses a dependency. The next command returns only the current available card per lane. The state helper and independent receipt procedure are in README.md. The text definitions in response/steps.txt and response/stock.txt are the authoring sources. The response/hierarchy.json file is an export. Rebuild the exports with python response/export.py after edits.

**New evidence shapes.** Start with the incomplete records in response/forms. Do not substitute the demonstration's numbers for prospective production budgets.

- **r_contract** binds the family and exact approved depth, sampling convention, platform, renderer, tier, rig, exposure, receiving use and basis. The JSON owner mapping is ordered to match the labels in the signal archive. Each value is a conductor flag, zero or one. Reserve separate view IDs for fit and holdout. Set maximum linear component errors, angular error in degrees, absolute radiance error, mip error and shimmer budgets, material GPU time in ms and resident memory in MiB. Record test definitions and units with the basis.
- **r_capture** returns a raw index, calibration and series. Each observation has an ID, angle from the normal in degrees and nonnegative linear reference RGB in the agreed radiometric units. Record light size, scene normalization and visible specimen as part of the calibration. Use three or more angles. The production owner should add samples covering the peak and tail as needed.
- **r_mix** returns a signal NPZ plus graph and ablation records. Use finite normalized float arrays named base, roughness, metallic, normal and film. Color and signed +Y tangent normals use H × W × 3. Other scalar fields use H × W. Use a Unicode vector labels in owner order, an H × W × K array weights with one exclusive weight per visible medium, boolean masks allowed and film_allowed, and a normalized absorbed field. Arrays start at the bottom left with row direction +V. Include a reviewed sidecar for special transport such as glass or cloth. For a pane, coverage still belongs to the pane even if light transmits through it.
- **r_angles** returns the frozen reference series with observed linear RGB and the source signal digest. Add a candidate frame and a deliberately different reject frame as nonblank PNGs. They must share dimensions. Preserve literal equality where an unchanged control is intended, and put that comparison in the ablation record instead. The automatic check catches an identical active pair. It cannot tell whether the rendered difference has the right cause.
- **r_filter** supplies a complete level × phase table, sequence evidence and breakpoint rationale. Record peak absolute linear error against an area reference, leaks and a predeclared motion statistic. One possible shimmer measure is the 95th percentile of frame-to-frame change in luminance error after aligning corresponding visible points, excluding disocclusion. State the chosen measure and keep it fixed.
- **r_pack** binds three 8-bit RGB witness PNGs, a bundle manifest and decoded comparison. The checker reads the PNG bytes, converts base to linear, decodes signed normals and checks every component against the signal. Additional masks and specialized lobes belong in versioned supporting records or the engine asset. The RGB bridge is an interchange witness and cannot express an arbitrary multilayer shader by itself.
- **r_runtime** requires an actual build and platform matching the cook, renderer and tier, measured costs, current bundle and readback hashes, angular records and mip checks. The readback NPZ must expose the five normalized fields at the registered full-resolution domain. Reproject if needed and retain the reprojection evidence. The production owner must verify that the readback actually came from the target.
- **r_encounter** holds the scope for review against the second use, route and player observations. It does not replace the 20-player performance and human playtest tasks.

The other stages require hashed evidence files and independent trials. Typed validators check the records above. Reviewers still judge the actual art, special transport, exposure history, visibility and authorship. A task approval is a claim about a particular revision in a named context. Reuse across a different camera, platform, stock or wear range needs a transfer check.

### Defect routing

| Symptom | First owner to inspect | Decisive check |
|---|---|---|
| Wet appearance disappears when the key moves | r_capture and r_pigment | Examine unlit base and a registered angular series before altering the shader |
| Whole metal panel looks like tinted steel | r_ids and r_optics | Compare intact paint to pure bare steel and oxide. Inspect conductor coverage |
| Highlight inside a chip points the wrong way | r_relief and r_pack | Render the U and V ramps before and after import |
| Rust goes through primer at the first scratch | r_coating | Sweep depth through the section. Check topmost surviving material |
| White rim follows the mask | r_edge and r_pack | Compare all decoded channels at an aligned partial-coverage strip |
| Damage vanishes at distance | r_filter and r_runtime | Measure coverage across mips, shifted samples and the cooked route |
| Small features sparkle or become plastic | r_lobe and r_filter | Compare the supersampled highlight with both plain and corrected filtering |
| A wet turn hides a moving target | r_encounter and B11 | Replay both approaches with a target present and absent before increasing detail |
| Worker returns a new filename with an unchanged render | r_angles and the render harness | Compare decoded pixels, evaluated shader switches, seed and camera |

When a defect repeats, preserve the failed file and a legitimate control. Add an entry to regressions.json for the owning stages and any specific pilot tasks. Add a test that fails on the old sample. Verify the repair does not harm the control. Replan, then recheck every impacted consumer including the second context. The rule belongs where the cause first becomes observable.

## Operation register

Each stage lists its short ID, dependencies within the same family, lane, challenge and evidence roles. Prefix the stage with a stock key such as brick. The live pilot also inserts the existing B04 through B07 jobs into the brick composition join. Within a stage, issue one numbered card per packet. Use the negative control and the relevant stock instruction below together.

### 01 · Freeze the response contract

**r_contract** · Lane F · Needs form · Human review

**Test to defeat** — A threshold was chosen after seeing the result.

**Files** — contract · held_out · rig

| Step | One operation | Return |
|---|---|---|
| 01 · Name one surface claim | Choose one observable, one distance and one consumer. Give each other claim a separate owner. | Claim ID and receiving view |
| 02 · Lock the upstream form | Resolve 03.1 surface, section, pose, host IDs, real extent and sign. Hash the exact depth file. | Master digest and axes |
| 03 · Mark inspection zones | Reserve one intact region per material, a boundary, a failure and the smallest visible feature. Preserve an untouched test area. | Labeled masks in world coordinates |
| 04 · Specify color handling | Name input encoding, working primaries, transfer curves, exposure convention, display transform and numeric comparison space. | Color and exposure manifest |
| 05 · Select the lighting model | Choose the project shader and version. Record lobes, supported transport, normal basis, double-sided policy and reduced tier. | Shader permutation and exclusions |
| 06 · Set error budgets | Use repeat captures and projected visibility to predeclare color, normal, scalar, angular and frame-cost tolerances. Stop if uncertainty exceeds need. | Limits with units, statistic and reason |
| 07 · Freeze held-out views | Separate fit, challenge and independent review frames. Lock view IDs and do not tune on the holdout. | Disjoint capture lists |
| 08 · Build the adversary | Prepare a known-bad stock sample and a valid restrained control before authoring. | Failure recipe and control |

### 02 · Calibrate and isolate the stock

**r_capture** · Lane E · Needs r_contract · Human review

**Test to defeat** — A compressed photograph with a baked glint passes as diffuse albedo.

**Files** — raw_index · calibration · series

| Step | One operation | Return |
|---|---|---|
| 01 · Reopen originals | Compare file bytes, capture notes, permissible action and lineage to the reference register. Exclude preview and generated examples. | Source and action list |
| 02 · Locate scale | Trace two physical spans. Record disagreement and estimate resolution at the finest feature. | Pixel pitch and uncertainty |
| 03 · Record rig geometry | Name light size, spectrum or source, direction, distance and camera settings for each exposure. Document polarization if present. | Pose and illumination table |
| 04 · Correct instrument response | Use dark and neutral controls. Characterize exposure scaling and flat-field falloff before comparing patches. | Black offset, gain and reference residual |
| 05 · Reject clipped samples | Inspect individual channels for saturation, hot pixels, shadow floor and interpolation artifacts. Flag holes explicitly. | Valid-pixel mask |
| 06 · Register the series | Align the same physical points across lights and states. Check a corner, a central feature and the control patch at full size. | Transform and registration residual |
| 07 · Isolate apparent base | Compare light directions and any aligned polarization pair. Flag residual glare, metallic reflection and subsurface contamination. | Candidate base and uncertainty mask |
| 08 · Separate cavity shading | Use measured shape and ambient evidence to locate illumination. Preserve real material discoloration. Leave unrecoverable pixels unknown. | Before and after under reversed light |
| 09 · Fit response on known stock | Compare angular samples to the named shader. Save fitted parameters, fit conditions and unexplained residuals. Hold ambiguous fits. | Linear observations and predicted series |

### 03 · Partition the visible materials

**r_ids** · Lane A · Needs r_contract · Independent review

**Test to defeat** — A dark joint is classified by brightness and switches material when relit.

**Files** — regions · exclusions · ownership

| Step | One operation | Return |
|---|---|---|
| 01 · Name the media | Identify every visible substrate, finish, coverage boundary and distinct upper interface. Put hidden layers in the section only. | Layer inventory |
| 02 · Build the dependency order | Trace from supporting material through losses, surviving films and deposits. Separate side-by-side coverage from a transmissive stack. | Ordered section and overlap types |
| 03 · Project stable host IDs | Read source cell, part, triangle or panel IDs and map them into the master frame. Keep area coverage separate from integer IDs. | Host raster and border policy |
| 04 · Place material regions | Use the cross-section and exposure record to establish core regions. Exclude partial coverage from pure samples. | One unambiguous sample per medium |
| 05 · Protect interfaces | Block wear, moisture or decals where the reference requires finish continuity, clearance or deliberate masking. | Per-event permissions and denied sample |
| 06 · Trace the corner | Follow a cut, seam, penetration and back-facing edge to the next module. Specify where coverage must stop or continue. | Return view and UV ownership |
| 07 · Assert coverage | Sum exclusive weights at source resolution. Test an all-empty and all-full input and the protected patch. | Holes, overlaps and default behavior |

### 04 · Manufacture intrinsic color

**r_pigment** · Lane D · Needs r_capture, r_ids · Independent review

**Test to defeat** — A highlight, mortar shadow or occlusion gradient remains in the pigment.

**Files** — base · palette · unlit

| Step | One operation | Return |
|---|---|---|
| 01 · Read a clean swatch | Sample calibrated linear colors inside a single material. Exclude highlights and invalid coverage. Record median and spread. | Color swatches and sample count |
| 02 · Build one neutral stock | Write a flat material at measured central tendency. Compare to the clean swatch under neutral exposure. | Unlit baseline |
| 03 · Scope the batch | Link broad variation to pour, growth, firing or manufacturing lot. Preserve shared behavior within that lot. | Batch seed and paired neighbors |
| 04 · Add local constituents | Place one inclusion population with its own abundance, size band and support. Compare the footprint to the camera pixel. | Constituent mask and area fraction |
| 05 · Expose cut faces | Use loss depth and material identity to reveal a different stock when justified. Do not paint a bright line around every edge. | Intact versus cut cross-section |
| 06 · Check chroma independently | Vary hue or value only where the sample supports it. Plot outliers by owner without hiding them in the combined histogram. | Per-owner distribution |
| 07 · Remove illumination leakage | Relight the same texels. Check for a stationary bright spot, crevice darkening and repeated directional gradients in the base channel. | Unlit differences and reject |
| 08 · Check linear composition | Mix a known two-color step at half coverage. Compare decoded linear result against blending encoded color as a negative control. | Midpoint and error |

### 05 · Define the interface response

**r_optics** · Lane B · Needs r_capture, r_ids · Independent review

**Test to defeat** — Conductivity follows the hidden backing. A transparent surface is modeled as dark opaque paint.

**Files** — interface · coupons · secondary

| Step | One operation | Return |
|---|---|---|
| 01 · Classify each interface | Distinguish conductor, insulating material, absorbing layer, open coverage and scattering medium. Name the uppermost visible interface. | Model per medium |
| 02 · Set the dielectric control | For a simple lossless dielectric in air use a measured or supported IOR. Compare its normal-incidence F0 with the renderer convention. | IOR and parameter conversion |
| 03 · Set the conductor control | For exposed metal use spectral or RGB reflectance appropriate to the renderer. Suppress dielectric diffuse there. Use a nonconductor control if no metal exists. | Conductor chip or documented exclusion |
| 04 · Resolve covered metal | Separate paint, oxide, primer and any bare metal. Keep a clear upper film independent of the conducting substrate. | Binary core masks with mixed edge samples |
| 05 · Check special lobes | For a pane inspect transmission and thickness. For cloth inspect directional sheen. For coated stock separate top and lower reflection. Record absent features. | Specialized test or scoped exclusion |
| 06 · Check limiting cases | Compare a black environment, uniform environment, normal angle and grazing angle. Flag gain or loss unexplained by the model. | Response curves and reference spheres |

### 06 · Divide surface detail by physical scale

**r_relief** · Lane C · Needs r_ids, r_capture · Independent review

**Test to defeat** — A low-frequency slope is counted in both geometry and the normal map.

**Files** — bands · tangent · detail

| Step | One operation | Return |
|---|---|---|
| 01 · Inventory the spectrum | List silhouette, resolved surface, fine normal and subpixel variation in mm. Estimate projected footprint at each required distance. | Band allocation table |
| 02 · Lock the projection | Set UV direction and handedness against physical axes. Check a known rising step along both axes. | Signed X and Y ramp fixture |
| 03 · Subtract resolved shape | Evaluate the actual receiving surface at source locations. Compute residual height or a matched tangent-space correction. | Aligned residual and cross-section |
| 04 · Build one fine feature | Manufacture one pore, fiber, machining trace or grit impression with a named amplitude, width and spacing. | Reusable scalar primitive |
| 05 · Construct the tangent frame | Use the final triangulation, UV seams, normal splits and agreed tangent generator. Test mirrored islands and rotated UVs. | Basis diagnostic and seam images |
| 06 · Compose slopes | For additive height in one metric frame combine before differentiation. For secondary tangent detail reorient it over the base. For replacement mix by coverage and normalize. | Flat, reversed and strong-detail controls |
| 07 · Isolate self-shadowing | Separate modeled occlusion from any missing microcavity contribution. Compare on and off under diffuse and indirect light. | Cavity responsibility record |
| 08 · Test reduction at a seam | Compare the high surface, reduced surface without the residual and reduced surface with it. Look for double edges and normal sign errors. | Triplet and measured angle error |

### 07 · Fit highlight shape and direction

**r_lobe** · Lane B · Needs r_optics, r_relief · Independent review

**Test to defeat** — Roughness copied from inverse color looks convincing under one light.

**Files** — sweep · fit · control

| Step | One operation | Return |
|---|---|---|
| 01 · Fix the reference light | Measure the apparent angular size and record tone mapping. Keep intensity and incident direction comparable. | Light geometry |
| 02 · Sample the peak | Measure a series on either side of the specular direction in linear units. Preserve clipped or missing sample flags. | Angular samples and uncertainty |
| 03 · Fit the width | Compare peak shape, half-width when defined and off-peak energy against renderer predictions. Hold F0 fixed in the first pass. | Width, shoulder and tail residual |
| 04 · Break ambiguity | Vary roughness at fixed normal, then normal amplitude at fixed roughness. Take a second light size or viewing direction. | Pair of controlled sweeps |
| 05 · Map causal variation | Use supported polishing, firing or finish variation. Preserve independent pigment-only and response-only patches. | Material-local roughness field |
| 06 · Test orientation | Rotate a directional specimen relative to the light. Keep the highlight direction tied to fibers or machining where required. | Tangent alignment and rotation evidence |
| 07 · Check the holdout | Use an unseen angle or specimen. Record deviations by owner and return to acquisition for an ambiguous fit. | Untuned response error |

### 08 · Build a reusable transition

**r_edge** · Lane C · Needs r_ids, r_relief · Independent review

**Test to defeat** — Full-resolution grime masks erase a seam or make all edges equally noisy.

**Files** — macro · micro · transition

| Step | One operation | Return |
|---|---|---|
| 01 · Draw the broad footprint | Use an object-specific coverage field in the right coordinate space. Keep artist pins and no-change areas. | Coarse boundary mask |
| 02 · Build a small edge primitive | Make one breakup shape and a compatible residual normal. Give both a physical size independent of mask resolution. | Reusable fine boundary sample |
| 03 · Align relative heights | Establish a shared datum, sign and transition width. Use height only where contact order permits it. | Two intersecting sections |
| 04 · Bound the correction | Confine edge breakup to a transition band. Fix weights at zero and one and exercise a reversed mask. | Endpoint test and changed region |
| 05 · Match every channel | Use the same final ownership for color, normal, roughness and conductivity. Keep upper films separate. | Channel alignment and edge strip |
| 06 · Test at reduced mask resolution | Compare the reference transition to the smaller mask plus local detail. Check texel drift at a seam. | Close and distant strips |

### 09 · Resolve finish, loss and exposure

**r_coating** · Lane D · Needs r_edge, r_optics · Independent review

**Test to defeat** — A scratch skips a required intermediate layer or reaches the substrate everywhere.

**Files** — sequence · breach · intact

| Step | One operation | Return |
|---|---|---|
| 01 · Draw one stack | Order the actual layers at a named section. Reject an invented coating when the stock is unfinished. | Thickness or explicit priority |
| 02 · Prepare the intact material | Build the fully covered appearance. Keep underlying layers editable but hidden under opaque coverage. | Intact reference chip |
| 03 · Advance a breach | Sweep a loss field through the approved depths. Observe first contact, exposed intermediate layer and exposed substrate. | Progressive cut samples |
| 04 · Separate chemical change | Keep conversion such as oxidation distinct from a transported stain. Require support and an event history for both. | Oxide versus runoff record |
| 05 · Model transparent coverage | If a clear interface survives, verify the upper lobe and attenuation below it. Check absence at zero coverage. | Coat comparison and controls |
| 06 · Inspect an exclusion | Apply maximum wear around a protected interface. Rebuild after moving the host. Retain its protected footprint. | Negative placement trial |

### 10 · Map service history onto the asset

**r_event** · Lane A · Needs r_ids · Independent review

**Test to defeat** — Random dirt appears on every cavity despite a missing source.

**Files** — event_graph · drivers · override

| Step | One operation | Return |
|---|---|---|
| 01 · Name one event | Record location, time or sequence, intensity, source and unaffected equivalent. Label designed events as such. | Event ID and history |
| 02 · Choose its frame | Use host coordinates for fixed damage, gravity and world axes for drift, current pose for contact. Check rotated parts. | Coordinate bindings |
| 03 · Define reachability | Start from a source or contact. Restrict motion by seams, shelter, slope and barriers. Record where transport stops. | Source, path, sink and unreachable zone |
| 04 · Apply exclusions first | Block impossible effects, then apply explicit edits and defaults in order. Keep any conflict visible. | Conflict trial and precedence |
| 05 · Separate event streams | Change the wear seed without moving the water source, pigment or artist pin. | Changed-field digest list |
| 06 · Replay the event | Switch off the source and rebuild the pre-event state. Preserve known past effects as a different record. | Before, after and reset |

### 11 · Build particulate and deposit layers

**r_dust** · Lane A · Needs r_event, r_edge · Independent review

**Test to defeat** — Dirt is exactly ambient occlusion or removal is applied twice.

**Files** — settling · removal · residue

| Step | One operation | Return |
|---|---|---|
| 01 · Specify the material | Describe the particulate, its color, scale, footprint and response as its own stock. Distinguish efflorescence from loose dust. | Constituent swatch |
| 02 · Place the supply | Use a plausible origin, transport and exposure. Mark one shielded region as a counterexample. | Supply mask and shelter |
| 03 · Estimate retention | Combine orientation and ledge support with the local adhesion rule. Measure vertical versus horizontal behavior. | Retention field |
| 04 · Apply removal | Use handling, wash, abrasion or cleaning in the specified order. Verify a protected edit and a washed path. | Remaining mass proxy or coverage |
| 05 · Resolve deposits | Separate loose particles, fixed staining and material transported from another host. Change only channels that each mechanism owns. | Isolated outputs |
| 06 · Inspect grain size | At grazing view check whether thickness needs actual geometry. Return thick material to 03.1. Avoid a silhouette painted as dust. | Reduction decision |

### 12 · Separate absorption from free liquid

**r_water** · Lane D · Needs r_event, r_coating · Independent review

**Test to defeat** — A universal dark glossy multiplier wets even protected paint.

**Files** — uptake · surface · dryback

| Step | One operation | Return |
|---|---|---|
| 01 · Declare exposure | Assign a source, shield and drain. Identify porous, sealed, discontinuous and excluded media separately. | Water eligibility and policy |
| 02 · Test pore uptake | Change the absorbed state at zero free film. Measure the color change inside porous and sealed controls. | Absorbed-only response |
| 03 · Test the upper interface | Hold substrate fixed and vary only film coverage. Define the interface lobe and its own normal behavior. | Film-only response |
| 04 · Check flow continuity | Trace one upstream contribution through a joint and one boundary that should interrupt it. Redirect drips at real discontinuities. | Contact and drainage inspection |
| 05 · Check low points | Allow standing liquid only where support, level and drainage permit it. Inspect a vertical negative control. | Puddle test or reason for exclusion |
| 06 · Test drying | Remove free film while retaining absorbed moisture. Then restore the dry state. Store irreversible residue separately. | Dry, damp, film and reset sequence |

### 13 · Compose and reopen the channel set

**r_mix** · Lane E · Needs r_pigment, r_lobe, r_dust, r_water, r_coating · Independent review

**Test to defeat** — A source change rewrites a channel that belongs to another cause.

**Files** — signal · graph · ablation

| Step | One operation | Return |
|---|---|---|
| 01 · Establish a neutral graph | Set every contribution to its identity state. Resolve source digests, color transforms and coordinate scales. | Identity outputs |
| 02 · Evaluate exposed coverage | Normalize exclusive visible components only. Resolve ambiguous overlap by priority and measured depth. Fail when all supports vanish. | Per-component weights |
| 03 · Compose the response | Blend colors in linear space. Check scalar ownership and normal orientation. Document any approximate averaging of dissimilar lobes. | Linear bases and explicit approximations |
| 04 · Apply interfaces | Evaluate an upper layer with its own response where appropriate. Inspect transmitted or reflected light under glancing illumination. | Separated upper and lower contribution |
| 05 · Toggle each cause | Disable one effect at a time without changing seeds, camera or exposure. Compare intended and forbidden differences. | Change matrix and protected masks |
| 06 · Rebuild unchanged input | Rerun the frozen recipe. Confirm physical coordinates and preserve upstream IDs. Log nondeterministic differences. | Rebuild comparison |

### 14 · Challenge the fit and look

**r_angles** · Lane F · Needs r_mix · Human review

**Test to defeat** — A grade hides a mismatched highlight or an independent angle is silently dropped.

**Files** — angular · candidate_frame · rejected_frame

| Step | One operation | Return |
|---|---|---|
| 01 · Calibrate the test room | Reproduce a gray chip, dark control and specular standard. Save the incident light and scene-linear scale. | Calibration residuals |
| 02 · Inspect intrinsic channels | Disable lighting, bloom, grading and temporal effects in the diagnostic view. Verify orientation and clipping. | Raw channel contact sheet |
| 03 · Move one light | Match camera and exposure while reversing the key. Lock all other sources. Identify a glint that moves and a pigment feature that stays. | Paired illuminated views |
| 04 · Move the camera | Hold the light and specimen fixed. Capture the specified normal and glancing views. Compare the same world points. | Paired camera views |
| 05 · Use a second environment | Evaluate a broad sky, a narrow reflected strip and a busy environment. Identify treatment-specific failures. | Per-rig comparison |
| 06 · Measure unseen samples | Read per-zone scene-linear channels at the withheld angles. Check the worst error as well as typical error. Include a deliberately wrong fit. | Sample table and rejected curve |
| 07 · Decide the look | Ask an independent reviewer to identify the defect without the seed map. Record unresolved exaggeration and the receiving context. | Named art decision |

### 15 · Test the distance representation

**r_filter** · Lane E · Needs r_angles · Independent review

**Test to defeat** — Broad roughness stays constant after steep normals vanish and the asset sparkles in motion.

**Files** — pyramid · sequence · breakpoints

| Step | One operation | Return |
|---|---|---|
| 01 · Project footprints | Use actual FOV, aspect ratio and viewing distance to estimate a pixel footprint. Include a steep view with anisotropic projection. | Near, middle and far footprint |
| 02 · Reduce base independently | Filter radiometric color in linear space. Re-encode for storage. Compare a dark and light checker to its intended average. | Decoded checker |
| 03 · Reduce surface orientation | Filter signed normals, retain the pre-normalization length or a distribution statistic, then renormalize. Reject opposing or zero means. | Average slope and lost variation |
| 04 · Fit a distant response | Compare against supersampled radiance under two lights. Tune a roughness correction only if it improves the declared metric. | Candidate and baseline errors |
| 05 · Preserve area at edges | Track thin layers, conductor coverage and masked cutouts. Inspect bleed into gutters and independent atlas neighbors. | Coverage and border statistics |
| 06 · Shift sample phase | Change grid origin and density. Check a moving diagonal line with filtering enabled. Measure shimmer and feature dropout. | At least two phases and two levels |
| 07 · Choose the tier | Pin where detail moves from geometric to shaded to filtered. Record what is sacrificed and its gameplay effect. | Tier transitions and rollback |

### 16 · Bind typed texture delivery

**r_pack** · Lane E · Needs r_filter · Independent review

**Test to defeat** — A gamma-decoded scalar map and swapped roughness channel produce a plausible but incorrect material.

**Files** — base_png · normal_png · pack_png · bundle · decode

| Step | One operation | Return |
|---|---|---|
| 01 · Name every texture | Choose semantic names and separate RGB color from linear data and tangent-space vectors. Keep alpha meaning explicit. | Slot manifest |
| 02 · Choose channel allocation | Specify component, bit depth, precision need, compression target and intended sampling per slot. Split incompatible mip or addressing policies. | Channel ledger |
| 03 · Author the ramp | Put neutral normal, sign ramps, color midpoint, scalar midpoint and conductor extremes through the same export path as the asset. | Sentinel source |
| 04 · Reopen exported bytes | Read actual files. Decode their values and compare each field to the source at registered coordinates. Check full and empty areas. | Decoded signal and per-channel error |
| 05 · Version the variants | Hash each packed map with the parameter table, master ID, UV convention, tier and renderer. Rebuild a missing file to test detection. | Content digest set |
| 06 · Estimate runtime exposure | List samplers, active layers, switches, memory with mips and material instances. Mark estimates until the target build is profiled. | Provisional cost sheet |

### 17 · Verify the cooked response

**r_runtime** · Lane F · Needs cook, r_pack · Human review

**Test to defeat** — The cooked build streams a wrong mip or another shader permutation.

**Files** — readback · runtime · platform

| Step | One operation | Return |
|---|---|---|
| 01 · Reopen a cooked target | Pin platform, renderer, material permutation, quality tier and imported source hashes. Include actual shader and texture settings. | Build ID and import log |
| 02 · Read the sentinel back | Read raw channels before post-processing. Check known midpoint, orientation, signed detail and channel routing. Inspect sampler mode. | Decoded reference and channel errors |
| 03 · Inspect the mip chain | Capture near and distant levels in motion. Include a cold stream, a warm pass and a budget-constrained case. | Resident mip IDs and time series |
| 04 · Check material response | Repeat the authoring rig and unseen angle on the receiving build. Compare linear observations at registered sample positions. | In-engine sample table |
| 05 · Check specialized behavior | Inspect opacity, cloth action, grazing metal, depth sorting or steep terrain as relevant. Include the fallback tier. | Stock-specific check |
| 06 · Profile the worst view | Measure GPU pass delta, memory and stutter using the agreed route and frame window. Compare the locked baseline on matching hardware. | Measured cost and regression |

### 18 · Review the receiving encounter

**r_encounter** · Lane F · Needs repeat, r_runtime · Human review

**Test to defeat** — An attractive specular flash obscures a player or changes a surface cue.

**Files** — route · gameplay · verdict

| Step | One operation | Return |
|---|---|---|
| 01 · Rebuild a second use | Hand the approved stock and a different host to another worker. Change the event history without rewriting the material generator. | Independent build and edit diff |
| 02 · Compare gameplay | Use matched camera paths, gear, teams and lighting. Test target visible and absent under each intended condition. | Detection and false positives |
| 03 · Inspect temporal effects | Sprint and turn through a highlight. Check aliasing, ghosting, exposure recovery, visual noise and distracting repeated events. | Route with frame numbers |
| 04 · Check physical identity | Compare collision, server result, footstep type, impact cue and material tags with the prior gameplay fixture. Require explicit design approval for a change. | Cue and proxy comparison |
| 05 · Record the limit | Name usable range, platform, quality tier, pose and damage state. List excluded uses and known defects. | Decision, scope and rollback |

## Family-specific work orders

Apply the common tests above with the following stock-specific controls. The two demonstrated families have original synthetic studies. The other ten are specifications. A technical reading from 03.1 can guide observation. Submit actual evidence for every material used.

### Fired clay and lime joints

Run `python dot.py brick --inspect brick.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Match a sound face, spall interior, lime bed and dusty lip across lights. Measure an intact dry control after the wet pass. |
| r_ids | Distinguish fired skin, exposed body, bedding, lime squeeze and old residue. Use the 03.1 joint field and pinned event. |
| r_pigment | Vary firing by batch and unit. Give pale grog and charcoal flecks distinct populations. Keep the tool stroke in the mortar. |
| r_optics | Keep clay, grog, lime and crystalline residue insulating. Test a glossier fired patch without raising metallic. |
| r_relief | Use the residual face grain around real lips. Keep spall silhouette and bed depth on the 03.1 mesh. Audit steep flank stretching. |
| r_lobe | Sweep a narrow strip across vitrified skin, fresh break and mortar. Fit separately before assigning within-unit variance. |
| r_edge | Let trowel residue cross only supported margins. A break must expose the actual cut region, including a partial brick. |
| r_coating | Treat the fired skin as stock history. Expose ceramic at a spall. A surface sealer is an optional separate treatment with its own evidence. |
| r_event | Trace a leaky joint from above and a separate impact from the retained chip event. Keep the adjoining protected jamb unchanged. |
| r_dust | Compare a downward stain, mineral crust and loose upper-lip dust. A salt bloom needs a source and drying history. |
| r_water | Let the porous joint and clay take up different amounts. Test damp matte clay without a film and a wet stripe that crosses a course. |
| r_runtime | Inspect pin r015c004 and the nearest return. Look for bright mortar fringes or sparkling pores during a sprint. |
| r_encounter | Repeat the long wall across two bays. Check a player passing from dry brick to the brightest wet stripe. |

### Board-formed concrete

Run `python dot.py concrete --inspect concrete.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Find a continuous pour with a tie recess, a repair, a smooth panel and an edge where aggregate is visible. |
| r_ids | Separate paste, exposed aggregate, plug, patch and coating. Assign a board impression to paste unless wood actually remains. |
| r_pigment | Share a pour tint across boards. Give the repair a separate batch. Add individual stone colors only to exposed aggregate. |
| r_optics | Compare clean paste and sealed paste with a strip light. Treat visible metal ties as separate conducting regions. |
| r_relief | Use negative board relief and air pockets. Test the sign against the timber master. A large blowhole needs geometry. |
| r_lobe | Fit untouched paste, tool-polished ridges and abrasive loss against separate sample curves. |
| r_edge | Follow the broken paste front. Expose stone within the cut and continue formwork marks across a panel only where the pour supports it. |
| r_coating | Decide whether the finish is bare, sealed or painted. Sweep through any actual coating before the cement matrix. |
| r_event | Start runoff at the form joint or real outlet. Preserve dry cover beneath a projection and a sound control. |
| r_dust | Trace separate lime streaks and dry powder. Limit sediment to receiving ledges and distinguish it from pale aggregate. |
| r_water | Measure absorption in exposed paste against the seal. Check for a film on a sealed patch with no comparable pigment change. |
| r_runtime | Resolve thin board grooves and tie highlight without distant striping. Inspect low-angle temporal stability. |
| r_encounter | Move a target past a bright repair and a recessed tie. Test whether lighting obscures the doorway edge. |

### Layered wall plaster

Run `python dot.py plaster --inspect plaster.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Capture intact finish, chalk, exposed skim and backing at the same break. Record which layer actually peels. |
| r_ids | Index backing, bond layer, skim, finish and paint. Separate a hollow edge from a dark painted stroke. |
| r_pigment | Assign individual stock colors to each exposed layer. Track prior paint separately from a yellow moisture stain. |
| r_optics | Measure the highest surviving finish. Exposed chalk and matte skim should retain their own response beneath surviving paint. |
| r_relief | Keep lifted flakes in the section. Use short negative scratches and directional trowel ridges only for unresolved relief. |
| r_lobe | Compare worn satin paint against granular dusty backing with identical light width. |
| r_edge | Walk from intact skin across the lip and into substrate. Use a fine breakup mask only near the peel boundary. |
| r_coating | Increase loss from zero through paint, skim and backing. Verify that a shallow scratch cannot reveal the deepest layer. |
| r_event | Distinguish a rising damp front near the floor from a leak at a window. Preserve a painted repair of known age. |
| r_dust | Accumulate chalk below a friable break. Separate a persistent stain from loose material removed by a wipe. |
| r_water | Compare sealed paint to exposed absorbent backing. Verify the damp halo stops or changes at surviving paint. |
| r_runtime | Check alpha erosion, bright edge halos, normal inversion and the thickness of a lifted lip at grazing view. |
| r_encounter | Check that a repeated peeled patch does not create a false navigational landmark in the second room. |

### Aggregate and binder

Run `python dot.py asphalt --inspect asphalt.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Collect an intact road, wheel-polished strip, binder-rich repair and raveled edge under dry and damp conditions. |
| r_ids | Partition binder, exposed stone, fines, patch and optional paint. Keep empty pits distinct from dark binder. |
| r_pigment | Use a stone population inside a shared aggregate distribution. Give binder a separate aging signal. |
| r_optics | Measure the dark binder and stone independently. Keep traffic paint and any reflective beads as distinct media. |
| r_relief | Separate profile, aggregate lift and tiny grain. Check raised stone shadows before generating fine normals. |
| r_lobe | Compare the highlight on polished aggregate, broken facets and fresh binder with unchanged base color. |
| r_edge | Test a saw-cut repair, a raveled transition and a paint stripe. Preserve stones only where embedded. |
| r_coating | Set paint coverage and loss over road stock. Preserve the binder where no stones have emerged. |
| r_event | Drive compaction and wear from wheel tracks. Distinguish a repair boundary from the route of traffic. |
| r_dust | Collect dust at protected margins and grit in depressions. Remove it along traveled tracks using a distinct event. |
| r_water | Compare an absorbed dark patch, wet exposed aggregate and a supported pool. Water level must respect the crown and drain. |
| r_runtime | Use steep street views. Inspect sparkling aggregate, disappearing paint coverage and moving wet glints at distance. |
| r_encounter | Repeat the cross-street route from both teams at backlight. Compare the standing target and the low silhouette. |

### Sawn timber

Run `python dot.py timber --inspect timber.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Capture face, end and edge from one cut. Add a finish sample, a planed control and a worn high-contact strip. |
| r_ids | Separate earlywood, latewood, knot, cut end, fastener and finish. Preserve the longitudinal frame around a knot. |
| r_pigment | Slice the same growth field on face and end. Distinguish sapwood, stained grain and end absorption. |
| r_optics | Test bare wood against varnished stock. Preserve the underlying grain under clear finish. Use a separate fastener material. |
| r_relief | Orient fibers around the knot. Keep saw traces in the cutting frame and long grain in the wood frame. |
| r_lobe | Rotate the strip relative to grain. Compare apparent highlight length along and across the board before choosing anisotropy. |
| r_edge | Carry growth through the cut. Keep stain continuity where supported but stop the face projection at end grain. |
| r_coating | Breach clear varnish before altering fibers. Test an intact glossy coat and a worn, exposed contact stripe. |
| r_event | Link polishing to hand or foot contact. Rotate one board without rotating gravity-dependent stains. |
| r_dust | Accumulate debris in the board gap only when accessible. Remove on walked and handled strips. |
| r_water | Compare exposed end uptake with sealed face beading. Check drying near the fastener seat and under an overlap. |
| r_runtime | Inspect UV rotation, grain aliasing, the knot and the anisotropic highlight at a distance. |
| r_encounter | Reuse the same stock on a stair and vertical panel. Check step visibility and physical footstep identity. |

### Coated sheet steel

Run `python dot.py metal --inspect metal.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Register one undamaged panel, a through-scratch, primer, bare metal, attached oxide and a transported streak. |
| r_ids | Separate paint, primer, conductive steel, oxide and deposit. Treat a clear wet interface as a second lobe. |
| r_pigment | Use the paint color on covered regions. Use metal reflectance on exposed regions. Keep rust particles independent of dark steel pits. |
| r_optics | Check opaque paint and rust with metalness zero. A pure steel core is conducting. Compare coverage at the boundary. |
| r_relief | Keep folds, fasteners and broad oil canning in geometry. Use orange peel, scratch shoulders and oxide grain in the residual. |
| r_lobe | Sweep a tall reflection across the folded seam and dent. Compare paint, bare steel and porous oxide peaks independently. |
| r_edge | Drive chips from contact and edges. Inspect an isolated scratch at high magnification. Ensure roughness and metal boundaries coincide. |
| r_coating | Advance wear through the paint and primer. Separate steel conversion from oxide-colored runoff on intact paint. |
| r_event | Trace a scratch through the panel and a separate streak under the upper fastener. Exclude the protected mounting face. |
| r_dust | Keep transported rust-colored debris insulating even where the underlying material is conductive. |
| r_water | Hold intact sealed paint color fixed as the upper film changes. Permit uptake only on eligible exposed regions and deposits. |
| r_runtime | Check scratches at two mip levels, conductor leakage, reflected stripe continuity and a stationary light on moving equipment. |
| r_encounter | Inspect a coated jamb while peeking in both directions. Verify the gloss does not overwhelm the silhouette or conceal cover. |

### Bedded sandstone

Run `python dot.py stone --inspect stone.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Record clean bedding, a cleavage plane, a fresh break and a damp control with axes marked. |
| r_ids | Partition cementing matrix, exposed grains, mineral bands and any true surface crust. Do not derive material solely from height. |
| r_pigment | Follow bedding through a cut with low-frequency variation along each band. Use a separate grain population. |
| r_optics | Treat ordinary sandstone as insulating. Isolate exceptional reflective mineral inclusions only with supporting evidence. |
| r_relief | Bind coarse ledges to bedding. Reorient mineral grain on a fresh fracture and avoid a double relief at the lip. |
| r_lobe | Compare tooling-polished faces with granular breaks. Spot-check isolated glints against repeat captures. |
| r_edge | Terminate weathered skin at the cut. Continue the internal bedding across the return in the stock frame. |
| r_coating | Distinguish genuine crust from shaded stone. Breach the crust locally and inspect the lighter fracture. |
| r_event | Route erosion along weak interfaces and runoff down the installed face. Preserve a newly dressed comparison. |
| r_dust | Separate mineral bloom from a natural pale band. Check orientation and an unaffected neighboring block. |
| r_water | Test unequal uptake along beds and at a fresh break. Allow a surface film only while water is available. |
| r_runtime | Check grazing bands and glint stability under reduction. Inspect at a rotated corner. |
| r_encounter | Test a sandstone edge against player silhouettes and confirm that decorative erosion cannot widen the shot gap. |

### Molded housing

Run `python dot.py polymer --inspect polymer.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Measure a flat land, mold texture, parting line, recess, worn touch point and clean comparison shell. |
| r_ids | Separate bulk resin, molded grip, opaque marking, insert and any real top finish. Keep precision lands individually addressable. |
| r_pigment | Use shared resin tint. Add localized color only for supported printing, weld marks or damage. |
| r_optics | Treat ordinary resin as insulating. Inspect a metal insert separately. Require direct evidence for transmission or scattering. |
| r_relief | Keep recesses and split lines in shape. Scale mold stipple in local coordinates. Reserve an untextured flat control. |
| r_lobe | Compare hand-polished regions to untouched texture using a reflected stripe. Test gloss change without color change. |
| r_edge | Protect lettering and fit faces. Restrict grip transitions to the molded insert area. |
| r_coating | Establish whether color is integral. A scratch on solid colored polymer must not reveal a fictional metal backing. |
| r_event | Use actual handling and holster contact. Freeze the seam and verify that moving a part moves its contact mark. |
| r_dust | Trap a limited amount of debris where a recess is exposed. Clear actual handled regions without blanketing every seam. |
| r_water | Test beads against a sealed control. Distinguish transient water from an oily handling film. |
| r_runtime | Inspect the near-camera reload, decal filtering, straight reflections and a smooth land through motion. |
| r_encounter | Compare the same shell in a bright doorway and a dark interior. Keep the sight picture and interaction cue clear. |

### Heat-treated glazing

Run `python dot.py glass --inspect glass.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Take matched transmitted and reflected scenes with a straight grid, known target behind the pane, frame edge and backlight. |
| r_ids | Distinguish pane, seal, gap, spacer, frame, applied print and open aperture. Transmission is not a coverage hole. |
| r_pigment | Separate tint through a measured thickness from dirt on a surface. Preserve the untinted baseline. |
| r_optics | Name front and rear interfaces and renderer approximation. Compare reflection, absorption, distortion, transmission and a clear aperture. |
| r_relief | Keep a smooth control. Bound supported bow or roller wave from the reflected grid. Separate grime normals from pane distortion. |
| r_lobe | Walk a strip across the pane. Evaluate reflected and transmitted contrast separately against a known background. |
| r_edge | Inspect seal and spacer. Ensure one surface represents each intended interface and no duplicate plane darkens the frame. |
| r_coating | Specify any film and which side carries it. Confirm it can be removed without changing pane geometry or the exterior scene. |
| r_event | Place a wipe, print or impact on the correct side. Treat pane removal as a gameplay state handled upstream. |
| r_dust | Compare the wiped path and dusty boundary in both directions. Keep printing fixed relative to the glass. |
| r_water | Model beads or sheets on the exposed side only. Reject porous-style darkening of the entire clear panel. |
| r_runtime | Check sorting, multiple panes, depth, target ghosting, fallback rendering and view-dependent tactical visibility. |
| r_encounter | Measure target visibility from both teams under reversed backlight, with intact, dirty and absent states when applicable. |

### Woven fabric

Run `python dot.py fabric --inspect fabric.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Capture weave scale, warp direction, a fold, a loaded seam and an extreme pose with light aligned across and along fibers. |
| r_ids | Separate cloth body, yarn directions, stitching, printed area, reinforcement and exposed lining. |
| r_pigment | Distinguish yarn tint, printed dye and fading. Keep shadowed folds out of the unlit color. |
| r_optics | Test fabric sheen with a glancing light. Use transmission or backscatter only when supported by this textile. |
| r_relief | Keep major folds on deforming geometry. Align yarn normals in the moving tangent frame. Check UV compression at the knuckle. |
| r_lobe | Rotate the yarn under a grazing strip and measure the broad sheen. Compare worn touch points in the same pose. |
| r_edge | Stitch across a true seam. Ensure the thread stays attached as the pose changes and the pattern aligns at cuts. |
| r_coating | Distinguish a printed film from dyed fiber. Test a worn print against exposed underlying cloth. |
| r_event | Bind abrasion to contact in the rest frame. Update compression by pose without sliding old stains. |
| r_dust | Put dust in exposed fibers and protected folds. Compare a brushed patch against the plain weave. |
| r_water | Test wicking along yarn and seam. Separate saturation from droplets on treated fabric and inspect drying. |
| r_runtime | Check moiré, skinning, sheen direction, roughness filtering and the silhouette through reload and sprint. |
| r_encounter | Swap teams, gear pose and distant quality tier. Confirm motion readability and no material-based identification advantage. |

### Molded rubber

Run `python dot.py rubber --inspect rubber.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Capture untouched molded skin, compressed rib, handled area, fresh cut and chalked or aged control. |
| r_ids | Distinguish compound, mold skin, marking, cut and insert. Keep active contact tagged independently of permanent damage. |
| r_pigment | Separate base compound from chalking, contamination and transfer. Preserve plausible color through a cut. |
| r_optics | Treat the rubber body as insulating. An insert or surface film has its own response. |
| r_relief | Keep ribs and silhouette in geometry. Use fine molding texture and align the residual with deformation. |
| r_lobe | Compare polished contact, unworn skin and dusty areas under a strip in relaxed and compressed poses. |
| r_edge | Inspect a grip seam and insert under deformation. Protect sliding interfaces and honor contact. |
| r_coating | Verify integral coloring before adding any finish. Expose the same compound unless the section establishes another layer. |
| r_event | Separate reversible compression, old abrasion and material transfer. Replay the unloaded pose. |
| r_dust | Test dust left between ribs against handling removal on the high contact land. |
| r_water | Compare transient film on an impermeable sample to a dusty groove retaining moisture. Keep bulk pigment fixed if sealed. |
| r_runtime | Check moving highlights, compression, contact normals and grip detail at each tier. |
| r_encounter | Test the grip in the intended player action. Verify intact contact and coherent interaction cues. |

### Compacted gravel and soil

Run `python dot.py soil --inspect soil.r_ids` for a read-only view.

| Stage | Family instruction |
|---|---|
| r_capture | Collect a cross-section of fines, aggregate, compressed tracks, shoulder and drainage path with matched dry and damp controls. |
| r_ids | Distinguish loose grains, fixed rocks, exposed fines and any standing water. Separate the gameplay substrate from scattered detail. |
| r_pigment | Use distinct stone and matrix populations. Track compression separately from wet darkening. |
| r_optics | Model ordinary earth and stone as insulating. Give a supported pool a separate reflecting interface. |
| r_relief | Keep large ruts in the terrain. Spend geometry on projecting stones and transfer remaining grains to filtered detail. |
| r_lobe | Compare compacted soil to loose dry fines under low light. Check isolated pebble glints independently. |
| r_edge | Embed aggregate at a shoulder. Transition onto a hard surface with the correct overlap and no hovering film. |
| r_coating | Use a crust or displaced fine layer only where supported. Break it to expose underlying material. |
| r_event | Bind compaction to wheel paths and drainage to terrain. Move a rock without rerolling the entire route. |
| r_dust | Displace loose powder from tracks to edges. Trace runoff-borne sediment to a real sink. |
| r_water | Use elevation and drainage for pooling. Test absorbed saturation outside the free water footprint and a dry uphill check. |
| r_runtime | Check slope blending, contact shadows, repeated rocks, sparkle, streamed tiles and transition seams. |
| r_encounter | Cross onto the apron. Check footstep and impact type, traversal and player contrast through weather changes. |

