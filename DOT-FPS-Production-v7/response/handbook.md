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
