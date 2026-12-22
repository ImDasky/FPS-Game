> **Earlier edition, retained for research.** Paths, command examples and review rules refer to the original distribution. Use the root README and Physical-Surfaces-031.md for v2. All releases require the integrated planner.

# 01  /  Reference acquisition and classification

**Master dependency hierarchy for an original 20-player FPS**  
Research and operating design · Revision 1.0 · 20 December 2026

**First deliverable for DOT** — A reference pack that lets an artist decide how to build a single shipping entrance. It must show the assembly in context, isolate its parts, explain how they relate, identify the evidence for each dimension, and make unresolved questions easy to find. An artist joining tomorrow should be able to continue without reconstructing today's conversation.

The worked case is a fictional freight depot. It is a test of the method. Its geography, period and construction choices are provisional. The same process can handle a glove, an animation contact, a footstep or a light transition. The 83 checkpoints in this branch describe the full menu of work. A desk study uses 59. Several checks usually happen in one work session.

**Reading order** — Start with sections 1–3 for the method, go to sections 4–6 to collect and classify evidence, and use sections 7–9 to operate the team. Section 10 contains the worked case. The appendix is the dependency graph in readable form. The companion kit contains the same graph as structured data and an offline checker.

## 1. What actual teams documented

These are specific public accounts. They describe different games, tools and stages. The workflow, codes, thresholds, staffing and sign-offs below are a proposed adaptation for DOT. They do not claim to reproduce a studio’s private operating manual.

| Evidence | What it changes in this workflow |
|---|---|
| [DICE, Photogrammetry and Star Wars Battlefront, GDC 2016](https://media.gdcvault.com/gdc2016/Presentations/Brown_Kenneth_Hamilton_Andrew_PhotogrammetryStarWars.pdf), especially “Location capture goals”, “Capturing on location”, “Managing the data” and “Best practices – Terrain” | The team identified reusable subjects, separated sizes and sought useful variation. It later had over 100,000 photos to sort and over 2,000 assets to review. Create IDs and coverage targets before collection. Keep a scan series grouped. |
| [Massive, choosing Washington for The Division 2](https://news.ubisoft.com/en-us/article/2V0Yy0NmJsEnp36V4RiVmd/the-division-2-why-massive-chose-washington-dc) | Research trips informed understanding of the city. GIS and LiDAR supplied spatial information. Route questions about lived context and geometry to different evidence. |
| [The Division 2 material team, Adobe interview](https://magazine.substance3d.com/the-division-2-how-to-leverage-the-entire-substance-toolset-for-aaa-game-production/) | The condition of the fictional world guided the amount of wear. One artist used real renovation photos and PureRef to investigate exposed floor mortar. Agree on maintenance and history before picking dramatic damage. |
| [Sucker Punch, crafting Tsushima](https://blog.playstation.com/?p=333111) | The team used paintings and travel imagery as inspiration, and captured actual leaves and sounds. Track artistic influence separately from material that may enter an asset. |
| [Infinity Ward and Activision Shanghai, Dark Water](https://www.callofduty.com/blog/2022/08/call-of-duty-modern-warfare-II-dark-water-deep-dive.html) | Artists combined scan sources when an exact base was missing. Preserve the lineage of every contribution to a composite. |
| [Massive audio director Simon Koudriavtsev on The Division 2](https://www.massive.se/blog/games-technology/the-division-2/the-unique-sound-of-the-division-2-audio-director-simons-story/) | The team recorded in Washington mostly at night to reduce contemporary crowd and traffic noise. Define unwanted content in the recording brief. |
| [Santa Monica Studio, God of War boat animation](https://blog.playstation.com/archive/2018/08/23/how-god-of-wars-seamless-boat-travel-sequences-were-created) | Research into the relevant body mechanics preceded a full-size mockup on a capture stage. Pick references for the action and contacts, then reproduce the constraints at scale. |
| [Blizzard, Managing Source Content for Overwatch 2, GDC 2023](https://media.gdcvault.com/gdc2023/Slides/Managing%2BSource%2BContent_Hamilton_Rowan.pdf), opening requirements | Stable asset identifiers, content fingerprints, links, types and tags supported tools and asset browsing. Use those ideas for a smaller reference register. |

### Technical sources for the proposed controls

- [Epic’s RealityScan camera guidance](https://dev.epicgames.com/documentation/en-us/realityscan-mobile/Photogrammetry-Camera-Movement) explains camera translation, overlap and visibility. Its approximate 70% overlap is a starting point for that workflow. Verify coverage on the subject.
- [Poly Haven’s scanning process](https://blog.polyhaven.com/photoscanned-texture-creation-process/) discusses two-axis scale references, a chart on the surface plane, reflection control, extra context frames and consistent raw development. It is a capture practitioner’s guide.
- [IPTC Photo Metadata](https://iptc.org/std/photometadata/specification/IPTC-PhotoMetadata-2025.1.html) provides established fields for origin, description, identifiers, creator, credit and rights. Keep project decisions in linked records.
- [Universal Category System](https://universalcategorysystem.com/) provides a vocabulary for sound effects. Pin the chosen release when using its category IDs. Preserve extra fields such as footwear and listener perspective.

## 2. Start with a decision and trace it backward

**Example view.** The player turns into a loading bay. A chipped brick passes close to the left of the camera. A second player moves through the darker doorway. The game needs a convincing near edge and a readable opening. The close-up and distant requirements can conflict.

1. **Consumer.** Identify the next owner and deliverable, for example the person making the chip depth stamp D2. Give a revision and an acceptance test.
2. **Uncertainty.** What would change their work? Here it is the missing volume at an actual break and whether the break alters the silhouette.
3. **Observable.** Distinguish outline, depth profile, interior color, frequency of damage and position relative to contact. Each requires a separate observation.
4. **Minimum evidence.** A face-on view can establish the outline. A matched oblique reveals an edge return. A checked profile can support depth. A wider control establishes whether the defect is typical.
5. **Acquisition.** Search the existing library. If sufficient, reference the accepted revision. Otherwise find a credible source, plan a field capture or mark a design assumption for review.
6. **Stop.** Once the decision is supported, a second reader can recover the source and the action is permitted, stop collecting for that question. If the budget runs out, issue a precise gap.

### Decide what deserves expensive capture

Use a fixed project camera before commissioning a macro library. For a small front-facing feature near frame center, projected width in pixels is approximately

`feature width × horizontal pixel count ÷ (2 × distance × tan(horizontal FOV / 2))`

Use consistent length units. For an illustrative 1,920-pixel image and 90° horizontal field of view, the following spans are approximate.

| Feature | 0.5 m | 3 m | 15 m | Acquisition priority |
|---|---:|---:|---:|---|
| 0.25 mm pore | 0.48 px | 0.08 px | 0.016 px | Study aggregate response first |
| 8 mm chip | 15.36 px | 2.56 px | 0.512 px | Capture a profile on the near jamb |
| 100 mm patch | 192 px | 32 px | 6.4 px | Check placement, repetition and contrast |
| 1 m landmark | 1,920 px | 320 px | 64 px | Acquire approach views and both directions |

These are screening estimates. Texture sampling, perspective, alternate sights, dynamic resolution, the actual viewmodel camera and motion can change the result. Use a second constraint for the source texture. At 2,048 pixels over 2 m, that 8 mm chip spans about 8.2 texels. It can fill 15 screen pixels while its base map holds only eight samples across it.

### First commission to enter in the register

| Field | Proposed entry for DEPOT-01 |
|---|---|
| Decision | Choose an entrance construction family, the amount of local wear and which details need measured evidence. |
| Known constraints | Original design. Keep the approved shooting edge and traversal opening. Treat the nominal game layout as provisional until measured in the prototype. |
| World hypothesis | An operating freight building in a temperate climate. Maintenance continues, with concentrated wear near frequent contact. |
| Reference ladder | Approach from both directions, whole bay, jamb, single unit, fracture, clean surface. Each scale must have a visible link to its parent. |
| Counterexamples | Pristine showroom wall, uniformly distressed ruin, darkened game screenshot, glossy wet brick offered as dry clay. Record why each fails. |
| First budget | Two search rounds per question, then a gap report. This is a proposed process limit, adjustable by the producer. |
| End condition | Each critical question has enough qualifying evidence for a named use or a visible hold. A screenshot cannot silently become a material input. |

## 3. Define the library before collecting

Keep the original, its interpretation and the production decision in different records. A single frame may be useful for a door hinge, a brick bond and a rain path with different confidence for each.

| Record | Required information | Relation |
|---|---|---|
| Brief | ID, revision, responsible lead, consumer, condition, exclusions, priority, camera and expiry trigger | One brief has many questions |
| Question | One decision, required evidence types, independent origins, permitted action, blocking status, stop rule, next missing evidence | Connects research to a downstream product |
| Session | Operator, method, site or catalog, time, subject, permission scope, equipment, conditions, calibration and private log pointer | Groups frames, takes and notes |
| Source | Stable ID, revision, title, credit, origin, locator, access and capture dates separately, medium, original group, parent revisions, use limits | One intellectual or physical origin may yield many files |
| File | Original filename and stable ID, version, digest, dimensions or duration, channel layout, profile, orientation and protected storage location | Optional for link-only studies. Required for direct file use |
| Observation | Source ID at revision, exact region, statement, evidence class, question, units, precision, limitation, reviewer | Smallest reusable unit of evidence |
| Interpretation | Observation IDs, hypothesis, competing explanation, discriminating check | Keeps plausible causes open |
| Decision | Approved use, approver, basis, assumptions, rejected alternatives, consumers, invalidation trigger | Can change without altering a source |
| Release | Manifest, pinned sources and decisions, usage boundaries, exceptions, review date and recipients | Supports rollback and impact analysis |

**ID example.** DEPOT-01 is the brief. A field session might be SES-014. The original file recorded as SRC-014-037 can support observations OBS-041 and OBS-042. One may support profile shape and the other may be held for missing scale. The short S01, Q01 and E01 codes in the sample register are local to DEPOT-01. When linking branches prefix each task with its graph, for example REF01/F01 for field scouting and PILOT/F01 for the game brief. QA01 is a workflow checkpoint, while Q01 is a research question.

### Classification facets

Tag independent properties separately. A folder named “old red wall” cannot answer a request for a dry, intact, measured clay face on an exterior jamb.

| Facet | Example values and distinctions |
|---|---|
| Domain | Site, built environment, hard surface, character, apparel, motion, audio, lighting, atmosphere, interaction, interface |
| Hierarchy | Depot → loading bay → opening → jamb → clay unit → edge loss. Retain a separate building ID. |
| Function | Support, enclosure, drainage, protection, control, navigation, decoration. One part can have several. |
| Material and finish | Fired clay, mortar, steel, paint, timber. Store substrate, coating and deposit separately. |
| Physical state | Intact, worn, chipped, repaired, stained, damp, wet, indeterminate. Include severity and the evidence for it. |
| Context | Region, era, current use, maintenance, season, owner-supplied chronology, condition at capture |
| Framing | Establishing, assembly, component, surface, macro. Also record front, oblique, return, back, section or in-motion. |
| Signal | Silhouette, assembly, scale, relief, color, specular response, placement, event timing, sound, visibility |
| Evidence medium | Survey text, technical sheet, observed photo, scan set, render, concept, gameplay capture, generated study, recorded take |
| Basis | Measured, calibrated, reported, specified, observed, inferred, computed, chosen or unknown |
| Independence | Original work, specimen, capture session, derivative family and duplicate group. Vary the level required by the claim. |
| Action | Link or cite, retain, crop for internal use, process in a named tool, derive, distribute, ship. Record separate decisions. |
| Disposition | Candidate, held, rejected for this use, review required, supported, superseded or withdrawn |

**Normalization rules.** Use a preferred term plus raw text. “Jamb” can refer to a frame member or the side of a masonry opening. Keep those as distinct IDs. “Spall” implies material loss. An uncertain light patch stays “pale patch” until enough evidence is present. “Unknown” means the value is missing. “Not applicable” requires a reason. A blank must never turn into zero or a default measurement.

## 4. Acquisition routes

### Existing inventory and desk research

1. Ask the consuming artist for the narrowest unresolved question. Search the project register by subject, view and required signal. Filter again by status and requested use.
2. Search aliases separately. Inspect previous rejects. A tonal reference rejected for physical measurement may still be valid for composition.
3. Choose source classes deliberately. Start with a survey or dimensioned document for an assembly, primary capture for a surface, continuous footage for timing and project footage for in-game readability.
4. Search for both the expected answer and one alternative. For a lintel, compare “loading bay soldier course timber doors”, “industrial opening steel lintel”, and a specific building survey. For a red patch, also search repair, exposed clay and surface deposits.
5. Open the original record. Read the figure label, elevation, product variant and surrounding text. Distinguish issued drawing, proposed revision, built state and later alteration. Record the exact page, section, image region or time range.
6. Trace the earliest reliable origin. Group copies, reposts, alternate encodings and derivatives. Multiple frames improve coverage of one specimen. They do not show how common it is.
7. Log the query, filters, candidate IDs, rejection reason and unanswered part. Stop when another query would simply return the same evidence family.
8. Review permitted handling for each item. A discoverable web page, rendered preview and downloadable material can have different conditions. Use approved access methods. Preserve a link and original notes when copying is unwarranted. Do not send media to outside services by default.

**When to change routes.** An image search returning attractive walls without scale has answered a question about appearance. Switch to a dimensional source or a capture request before seeking more pictures for depth. If the game only needs a plausible impression, the art lead can choose a bounded interpretation. The evidence classification stays unchanged.

### Field photography and measurements

Create a location brief with access owner, site and person restrictions, condition to seek, alternate subject, time window, equipment limits, operator and recovery copy plan. Put the most expensive-to-repeat evidence first. Rehearse one whole capture and ingest cycle before a trip.

| Shot | Framing or operation | Evidence to retain | Repeat or downgrade if |
|---|---|---|---|
| 00 | Session slate and neutral control | ID, operator, date, clock offset, device, lens, units and illumination ID | Files cannot be tied to the session |
| 01 | Approach along intended player route | Landmark, opening, ground, neighboring bay and overall use | No transition to the next scale |
| 02 | Reverse approach and interior looking out | Structural return, lighting contrast and interior depth | Exterior-only view hides the return |
| 03 | Whole bay as straight as practical | Ground, canopy, gutter, frame and fixed orientation | Critical interface is cut off |
| 04 | Left and right obliques | Wall depth, offsets, recesses and overlapping layers | A flat graphic and true recess still look equally plausible |
| 05 | Opening with endpoints marked | Door leaf, frame, clear path and threshold measured separately | A nominal size is the only number |
| 06 | Continuous wall run | Several units and courses, horizontal and vertical spans | Joint allowance cannot be separated from face size |
| 07 | One marked unit and its neighbors | Face, neighboring joints and identification landmark | Cannot match it back to 06 |
| 08 | Intact control under comparable light | Clean material region beside damage | Different finish or saturation confounds comparison |
| 09 | Defect frontal view, local scale and clean duplicate | Outline, endpoint labels and scale in the same plane | Scale is in front of the surface |
| 10 | Same defect from each side | Lip, interior, undercut and return | Key part hidden or different specimen |
| 11 | Opposing side light where permitted | Shadow change against fixed pigment | Camera moved without registration |
| 12 | Color chart and clean face under matched light | Target, exposure, profile, unmodified original and light ID | Clipping, glare or mixed illuminants prevent comparison |
| 13 | Reflection comparison | View and light direction, surface state and controlled pair where available | Surface dried or became wet between passes |
| 14 | Comparable second bay and extreme example | Context for distribution and frequency | Same specimen is mistaken for an independent example |
| 15 | Walk-through with known time base | Perceptual change and scale transition | Any speed change or edit is unmarked |
| 16 | On-site review and reshoots | Indexed contacts, rejected takes, missing views, verified copies | A missing shot can still be collected locally |

The shot list is conditional. A silhouette decision may use 01–05. A surface response study needs 07–13 and a capture method adequate for the requested precision. A discreet context photo need not carry a calibration chart. Preserve a visible mapping between the object with scale and its clean companion.

### Survey and material capture

- **Measurement.** Define the two endpoints, plane and unit. Measure a run of pitches between equivalent points, count intervals, divide, and compare a second span. Separate a door leaf from its opening. Store instrument, resolution, repeated readings, uncertainty and independent check. Keep original units alongside conversions.
- **Flat surface.** Mark stable boundaries and known distances along two directions. Plan a coverage grid with a margin for cropping. Keep a control span out of the solution. Record where it lies.
- **Relief and returns.** Use translated positions at several angles and heights. Capture what both sides of a break look like. More frames from the same position cannot restore occluded surfaces. Watch repeated masonry that can produce false matches.
- **Light and color.** Record fixed settings where feasible and repeat controls when conditions change. Preserve the original data and processing profile. Cross-polarized captures can suppress glare. Keep a separate response view. A chart does not prove physical reflectance or turn one photograph into a roughness measurement.
- **Review before teardown.** Inspect raw full-resolution samples, exposure, sharpness, frame index and changed conditions. For a survey, run provisional alignment, look for doubled edges or holes and compare the held-out span. A plausible model with no check remains unverified for metric work.
- **Acceptance example.** For an illustrative 8 mm chip, a hypothetical ±0.5 mm uncertainty may be tolerable for one stamp and unacceptable for another. State the intended tolerance before capture and quantify how it was determined. If the method cannot resolve depth, retain silhouette evidence and mark depth as estimated.

## 5. Adapt the request to the discipline

Each row can become its own branch using the same IDs, source limits and review logic. Here, “control” means a comparison that separates two possible explanations.

| Consumer | Acquire first | Record separately | Control or rejection test |
|---|---|---|---|
| Modular architecture | Route, bay elevation, section, inside return, construction sequence | Structural opening, frame, leaf, usable clearance, repeated bay spacing | Compare an unused opening and an altered one. Reject proportional guesses as metric proof. |
| Hard-surface prop | Overall silhouette, orthogonal views, part boundary, fastener family, finish and contact detail | Manufactured detail versus wear, part scale and location, material regions | Inspect opposite side. Avoid inventing hidden shapes as documented facts. |
| Weapon presentation | Original prop proportions, hand relationships, sight framing, visibility while moving, worn touch points | Camera FOV versus physical proportions, presentation choices versus dimensions | Fit the original prop to project hands and camera. Never infer hidden geometry from a distorted viewmodel. |
| Character and apparel | Authorized front, side and back views, fit at rest, bend and grip, seam cross-section and fabric weave | Body landmarks, layers, cloth behavior, equipment contacts, retouching and permitted likeness use | Compare unloaded and flexed poses. Preserve independent approval for likeness or performance use. |
| Animation | Uncut full action, close contact angle, grip onset, transfer, release, recovery and interruptions | Source frame rate, timestamps, speed changes, contact events, camera offsets and prop constraints | Scrub both directions. A cut hiding contact invalidates the timing claim. |
| Audio | Isolated action, layers, neutral baseline, room tone, same source at multiple distances and environments | Sound source, action, material, intensity, microphone placement, listener, gain, channel order, sample rate and processing | Check clipping, background contamination, synchronization, repeat variation and position. A mixed trailer cannot supply an isolated sample. |
| Lighting | Same path toward and away from the opening, bright and shaded controls, time and weather | Exposure, white balance, source direction, adaptation and postprocessing | Separate auto-exposure changes from changes in actual lighting. |
| VFX | Continuous footage with scale and time references, onset, peak, drift, settling, clean background | Emitter point, environment, flow direction, event duration and exposure | A slowed clip supports shape. It supports real timing only after verifying playback rate. |
| Foliage and terrain | Site distribution, cluster, specimen, leaf faces, soil transition, motion | Species or unresolved family, season, size class, orientation and growing conditions | Include sheltered and exposed controls. A specimen close-up cannot establish placement density. |
| UI and accessibility | Project capture, smallest target display, high and low contrast scenes, timed action | UI scale, viewing conditions, user goal, focus order, action count and feedback delay | Verify with users and the active build. A reference screen only informs a hypothesis. |
| Competitive play | Recorded approach, cover transition, target exposure and observer view with build telemetry | Map revision, input, timestamps, camera, network and load conditions | Use matched runs, a target-absent control and different players. Reference footage alone cannot establish match fairness. |

**Time media procedure.** Slate source and take, capture a synchronization event, preserve original time base and playback rate, log deliberate changes, then mark intervals in the original master. Use seconds and sample indices for audio. Where video has a variable frame rate use presentation timestamps. An unedited interval with a common sync event can support temporal analysis across cameras. Two unrelated takes permit a qualitative comparison.

## 6. Ingest, annotate and protect evidence

### What the operator does on return

1. Match the shot list to actual files and identify gaps before renaming anything. Preserve original filenames and capture metadata. Account for paired files, multi-channel sound, sidecars and multipart sequences.
2. Verify allowed copies, inventory counts and file readability. Compare content digests on authorized files. Store the original unchanged and test that a second trusted copy can be opened before clearing acquisition media.
3. Separate access-restricted originals, permission documents and sensitive coordinates from working previews. Permit only required views. Avoid including precise personal data or location in general worker packets.
4. Create approved proxies as separate files. Log parent revision, orientation, crop, resize, tone mapping, denoise, frame selections or resampling. A JPEG proxy is adequate for rough sorting only when the decision survives its processing.
5. Deduplicate byte-identical files. Flag near matches for review, retaining distinct frames needed for reconstruction, comparison or sync. Count separate websites hosting the same photograph as one origin.
6. Assign each observation a stable locator. Use normalized left, top, width and height relative to the orientation-corrected uncropped image. For example, [0.25, 0.40, 0.20, 0.10] selects a 20% by 10% region. Add the master ID. A crop used elsewhere inherits that pointer.
7. Route each proposed claim to a reviewer who can access its source. A rejected color claim does not invalidate an otherwise usable silhouette.

### Four distinct statements about one detail

| Type | Example | Downstream use |
|---|---|---|
| Observation | A survey locates a gutter against the wall below a canopy. | Place a plausible gutter in a concept. |
| Inference | A failed joint could concentrate runoff there. | Search for a comparable failure and a dry control. |
| Artistic decision | Add a restrained streak at one drain for the fictional depot. | Allowed after creative review as invented local detail. |
| Unsupported measurement | Assume the streak spans exactly 180 mm because the dark patch appears wide in a rendering. | Reject as a measurement. A chosen width belongs in design parameters. |

**Generated reference.** A synthetic image may communicate a proposed palette or compare two silhouettes when permitted. Mark it as generated, link its inputs where applicable and keep it out of factual measurement, physical frequency and documentary evidence. A second AI description of the same image is another interpretation of the same source.

### The smallest useful reference board

Use a board as a view of the register. Do not make a collage the only surviving record.

| Board position | What the reader should learn |
|---|---|
| Top left, encounter | Where the player is, what moves, which direction is up and what needs to remain readable |
| Top right, assembly | Which components meet, where the edges return and which opening is for people or freight |
| Center, comparison | Same feature in an intact state, intended state and excessive state |
| Bottom left, profile | Relevant dimension, endpoints, units, precision, source locator and unresolved variables |
| Bottom right, decision | Preserve, simplify, avoid, unknown, permissible action, owner and next test |

Every item has an ID, a one-sentence observation, its useful role and a limit. Use link-only cards where an embedded copy is outside the permitted scope. Give a fresh worker a locator but hide the first interpretation during independent review. Reserve one unseen comparison or gameplay path for the final check.

## 7. DOT’s six-worker operating procedure

DOT owns the request queue, dependency versions, decisions and publication. Each worker owns a separate output. A human operator performs physical acquisition when required. A creative lead decides high-impact artistic choices. A designated reviewer must resolve real permissions when documentation is insufficient. None of those limits prevents unrelated desk research.

| Worker | First responsibility | Exclusive output | May not decide alone |
|---|---|---|---|
| 1 · Context | Check building function, region, era, assembly and competing examples | Context notes and candidates | Whether a plausible history is documented |
| 2 · Materials | Separate clean surface, variation, response, defect and contamination | Surface observations and capture plan | Physical values from a render |
| 3 · Measurements | Check spatial and time scale, perspective, tolerances, sync and methods | Measurements and flagged limitations | Authority to change gameplay dimensions |
| 4 · Provenance | Trace source history, derivatives and handling restrictions | Use matrix and unresolved questions | Granting permission on behalf of a third party |
| 5 · Catalog | Preserve filenames, IDs, metadata, aliases, duplicate groups and versions | Register proposals and search index | Creative approval or substitution of source values |
| 6 · Verification | Independently reopen, reproduce, contradict and test retrieval | Review records and failed checks | Self-approval of any work they authored |

**Scheduling.** Start A01. As soon as the intended moment exists, A03 and A05 can proceed independently. After the internal inventory, assign distinct searches for W02, W03 and W04. If one person owns two eligible tasks, queue them or explicitly reassign an independent one. Reserve the reviewer for blind review where practical. Six workers are a ceiling. The full graph is a checklist of outputs that can be grouped in sensible sessions.

**A concrete packet for W02, revision 1**

| Field | Value |
|---|---|
| Consumer and question | K04 sliding-door alternative, Q03, one documented width |
| Inputs | DEPOT-01, shipping entrance, source criteria, alias list, accepted scope for link research |
| Search constraints | Prefer a building survey with an identified opening, orientation and dimensions. Separate pedestrian, office and freight openings. |
| Output boundary | Candidate record and proposed observation only. No changes to geometry, permissions or another worker’s source. |
| Evidence | Issuing body, record ID, direct URL, section, original unit, exact quantity meaning, unknowns, contrasting example |
| Failure test | Another person can recover the same door and explain whether this is leaf width, reported width or clear path. |
| Stop | Return a useful primary source or a gap and search history after two rounds. Do not invent tolerance. |
| Review | Worker 6 reads the passage independently. The level designer retains ownership of the actual traversable opening. |

**Retry the missing part.** If the channel is wrong, change the capture method. If the view is wrong, request a single missing angle. If the source is unclear, return to the issuing record. If evidence conflicts, compare region, time and design variant. If the requested proof is unavailable, narrow the claim with the lead or keep it open. Avoid repeating the whole assignment.

## 8. Review and release

For a question to be supported, it needs eligible evidence, a permissible use, adequate independent origins, current versions and independent review. A dispute holds that question. Even supported evidence still requires the release owner’s decision for production. Do not collapse these checks into an average quality score.

| State | DOT action |
|---|---|
| GAP | Ask for the particular missing observation, access record or experiment. Continue unaffected branches. |
| REVIEW | Route the eligible observations to a different reader. Do not label these approved. |
| CONFLICT | Preserve both readings and assign a specific disambiguation task. |
| SUPPORTED | Include this answer in a proposed release for its stated action only. |
| Released or held | Record this separately in the project’s authoritative change system. The included offline checker never publishes. |

**Independence depends on the question.** A named survey can document that one building had a given detail. Two images from one capture session can show the same edge from two angles. They cannot establish frequency across a city. The worked example requires two distinct asset origins for a comparison only. Sharing a creator may reduce diversity, and the example does not establish statistical independence.

**What to do when a source changes.** Hold the previous observation for new decisions, identify its derived files and consumers, reopen only affected claims, then decide whether to substitute, revise or remove. For an actual withdrawal, inventory previously released dependent assets as well. A version update does not authorize a silent replacement.

**Proposed acceptance drill** — Give a fresh worker three requests. Find the specific west loading door, locate a second surface comparison and identify whether a measured chip depth is available. A successful response returns S02, two appropriately limited preview records, and an explicit depth gap. Retry after withholding S02. The door evidence must become a gap without disrupting unrelated clay or measurement records.

## 9. Evaluating whether the process pays for itself

Use a second subject such as a brick step. Keep the total agent time and review budget fixed. Compare an unstructured image collection with the classified pack. Hide the method from reviewers.

- Measure time to recover the source of a dimension, number of unsupported claims, duplicated origins counted as independent, and how often a missing view forces a late reshoot.
- Measure how often two artists agree on which property a source supports and catch deliberately wrong evidence. Treat unknowns reported accurately as successful handling.
- Record how many approved sources transfer to the step without changes, which are wall-specific and how long the second artist spends repairing misunderstandings.
- Compare the resulting art under an unseen view. A faster reference search is valuable only if quality and traceability survive the handoff.

## 10. Worked case · DEPOT-01

**Scope of work performed.** I inspected four documentary sources, three online material preview renders and their listings, and a provider’s terms page. This is a link-and-observation study. The kit contains original annotations and pointers. It contains no third-party media, downloaded textures, field measurements or reviewer approvals.

| ID | Source | Evidence and boundary |
|---|---|---|
| S01 | [Bostwick-Braun Warehouse, Toledo](https://tile.loc.gov/storage-services/master/pnp/habshaer/oh/oh1700/oh1770/data/oh1770data.pdf), exterior sections 5 and 7 | The truck dock canopy drained toward a gutter at the building. A leak at a particular point remains speculative. |
| S02 | [Dobson Carpet Mill, Building 10](https://tile.loc.gov/storage-services/master/pnp/habshaer/pa/pa2800/pa2890/data/pa2890data.pdf), exterior openings | The west loading bay pairs timber bracing with a brick soldier-course lintel. The south garage uses a different lintel. |
| S03 | [Lynn Realty Building 8](https://tile.loc.gov/storage-services/master/pnp/habshaer/ma/ma0100/ma0152/data/ma0152data.pdf), exterior 5a | A six-foot sliding shipping door supplies a separate alternative. It says nothing about the clear path in our game or the dimensions of S02. |
| S04 | [Brick Industry Association, Technical Note 10](https://www.gobrick.com/media/file/10-dimensioning-and-estimating-brick-masonry.pdf), definitions and Table 1 | One US modular example has a specified length of about 194 mm and nominal length of about 203 mm. The first excludes the joint allowance. Neither is a measured unit at the depot. |
| S05 | [Brick Wall 001](https://polyhaven.com/a/brick_wall_001) | Useful broad tonal variation across multiple courses. The preview’s curvature affects the impression. |
| S06 | [Brick Wall 005](https://polyhaven.com/a/brick_wall_005) | Irregular pale regions and interrupted edges give a high-breakup comparison. Cause and depth remain unresolved. |
| S07 | [Red Brick](https://polyhaven.com/a/red_brick) | A lower-breakup comparator for several faces. Red appearance alone cannot establish calibrated color. |
| S08 | [Poly Haven terms](https://polyhaven.com/license), asset license and sections 3–5 | The provider distinguishes underlying CC0 assets from example renders and covers API access separately. Verify the specific object and route before material use. |

**Provisional design proposal.** Explore a braced loading entrance under a canopy using S01 for drainage organization and S02 for one door treatment. Keep S03 as a separate sliding option. Compare S05–S07 around the combat sightline. This is an original synthesis from different buildings. No individual record supports the combined design.

**Audit result.** Six questions have sufficient candidate evidence to warrant an independent reading. Five remain open. No research claim in the demonstration has formal approval.

| Question | Missing proof | Cheapest useful next step |
|---|---|---|
| Q06 · chip depth | Same-defect geometry at scale | Request one matched profile and check dimension, or label the stamp depth an artistic parameter. |
| Q07 · clean clay color | Controlled original sample | Acquire a clean region with a chart and capture history. Keep the preview for mood only. |
| Q08 · localized moisture | Matched context, detail and control | Find a comparable drainage condition or explicitly author the streak as fiction. |
| Q09 · material input | File-level provenance and inspection | Check a specific permitted source file and its channels. A preview has a different role. |
| Q10 · player readability | Project test | Use matched views at the near, approach and across-opening distances with and without a target. |

**Connection to the earlier workshop.** Feed R1 the project views, R2 the classified sources and R3 the approved comparison. L1 gets unit conventions plus a chosen construction preset. D1 may study shape alone. D2 waits for depth evidence if described as measured. S1 needs a verified surface input if described as calibrated. B11 remains an engine and playtest question. Do not block a concept study on missing scan data, and do not let a concept approval pass as a scan.

## Appendix · Checkpoint index

The role codes are D for DOT, C for context, M for materials, G for measurement and time media, P for provenance, L for library, V for verification and H for a human operator or lead. The full procedure and intended evidence for each ID are also in the companion JSON. Treat one row as a checkable output. Adjacent rows can share an owner and work session.

**Conditional joins.** Always include phases 01, 02 and 07–10. Desk research adds 03, field capture adds 04, a survey adds 04–05, and time media adds 06. Reuse adds no extra phase. Combine routes when appropriate. N01 waits for I08 and the end of every chosen route. For surveys F09 also waits for G07 so the operator can catch reconstruction gaps on site.

### 01 · Commission the reference

Which decision will this change?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| A01 · D | Start | **Name the consumer** — Identify one future work product, owner and revision. Split incompatible requests. | Consumer ID and pending decision |
| A02 · D | A01 | **Define the action** — Write the observable verb, contact point and crucial instant in the encounter. | One sentence with a camera and an action |
| A03 · G | A02 | **Fix the camera envelope** — Record eye height, near and far views, FOV axis, resolution, aspect ratio and motion. Label guesses. | View IDs with settings or explicit assumptions |
| A04 · G | A03 | **Estimate visibility** — Project the feature into pixels at each view. Flag grazing angles, zoom, temporal filtering and occlusion for an engine check. | Screen footprint and verification route |
| A05 · C | A02 | **Define the world** — Name function, construction family, place, era, climate, recent events and maintenance. Mark open choices. | World brief and exclusions |
| A06 · C | A05 | **Break down the scene** — Separate site, structure, assembly, component, material, feature and physical cause. Mark scene-specific versus reusable detail. | Subject tree with parent IDs |
| A07 · M | A06, A04 | **Separate physical signals** — Split silhouette, relief, color, reflection, fine grain and accumulated wear. Mark irrelevant channels with reasons. | Channel-to-question table |
| A08 · C | A06 | **Capture contrast cases** — Select intact, usual, unusual and misleading examples to seek. Describe why an extreme should be excluded. | Control and counterexample list |
| A09 · M | A07 | **Write unknowns** — Ask one answerable question per feature. Separate what exists, how large, what caused it and how to depict it. | Independent question IDs with units where applicable |
| A10 · D | A09, A08 | **Define acceptance** — For each question set eligible evidence, source independence, reviewer, threshold and actions permitted. Mark blocking versus exploratory. | Acceptance rows fixed before search |
| A11 · D | A10 | **Set a stopping rule** — Bound research rounds and time. State the next action for a missing measurement, rights issue, creative choice or contradiction. | Search budget and fallback owners |
| A12 · H | A11 | **Review the brief** — Approve the intended moment and the risk of approximation. Record unresolved choices. Branches with provisional assumptions stay exploratory. | Dated scope decision |

### 02 · Inventory and select a route

What do we already know?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| I01 · L | A10 | **Assign stable identifiers** — Reserve project, brief, question, session, source and observation IDs. Check uniqueness. | Registry revision |
| I02 · L | I01 | **Normalize vocabulary** — Map aliases to canonical concepts. Retain ambiguous raw labels and region-specific meanings. | Vocabulary revision and synonym tests |
| I03 · L | I02 | **Search accepted internal sources** — Query by feature, action, material, state and view. Verify status, parent versions and allowed use. | Shortlist plus search log |
| I04 · L | I03 | **Inspect prior rejects** — Distinguish expired terms, bad capture, duplicate, wrong subject and a prior use that differed from this one. | Rejection reasons retained |
| I05 · P | I03 | **Find similar originals** — Group repeated captures, croppings and mirrors by origin. Compare identifiers and content checks where available. | Provisional independent source groups |
| I06 · D | I04, I05, A11 | **Create a gap list** — For each question say what is missing and which downstream decision is blocked. Eliminate redundant acquisitions. | Ranked coverage gaps |
| I07 · D | I06 | **Select acquisition routes** — Choose internal reuse, publications, field capture, calibrated capture, time media or an explicit concept study. Select several if warranted. | One route set per request and an owner |
| I08 · P | I07 | **Check access boundaries** — Define allowed viewing, recording, retention, transformations, transfer, attribution and permitted project uses. Flag external or restricted work for the authorized owner. | Access record for each route |

### 03 · Search and verify sources

Who made this and what does it show?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| W01 · C | I08 | **Build query families** — Combine subject, synonym, building function, era, material, condition and view. Draft separate queries for contradictory evidence. | Queries mapped to questions |
| W02 · C | W01 | **Search technical sources** — Locate manufacturer data, drawings, surveys and specifications. Capture exact edition and size convention. | Document links with figure or section |
| W03 · M | W01 | **Search appearance sources** — Seek clear material studies with dimensions, reference lighting, comparable condition and context. Distinguish render from capture. | Candidate links with method and gaps |
| W04 · C | W01 | **Search context** — Find a wide view, adjacent assemblies, operational history and a plausible comparator. Preserve place-specific differences. | Context links and explanation |
| W05 · P | W02, W03, W04 | **Find originals** — Resolve reposts to creators or issuing institutions. Log title, locator, access date, attribution and versions. Record failed searches too. | Origin register or explicit unresolved flag |
| W06 · P | W05 | **Check terms per object** — Separate a product file, preview, enclosed third-party work, API and site copy. Record permitted actions and evidence for each. | Per-object use matrix |
| W07 · C | W06 | **Inspect the actual item** — Open the cited region or timestamp. Distinguish text about a file, a preview and the original bytes. Record unreadable items as gaps. | Inspection mode and precise pointer |
| W08 · L | W07 | **Retain minimum material** — Store approved bytes only when needed. Otherwise retain a locator and original observation with access status. Never promote a thumbnail to original. | Locator or authorized file plus provenance |

### 04 · Plan and conduct a field session

Could a missing view be captured before leaving?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| F01 · C | I08, A12 | **Scout a comparable site** — Select subject, access route, likely condition, timing and alternate location. Identify restrictions and access owner. | Site candidate and fallback |
| F02 · P | F01 | **Confirm scope of permissions** — Record site and participant approvals, allowed equipment, storage and release scope as applicable. Stop unauthorized capture. | Permission record tied to session |
| F03 · M | F02 | **Define shot IDs** — Link each requested take to one question, view, scale, state, operator and repeat trigger. | Prioritized shot list |
| F04 · L | F03 | **Prepare equipment and storage** — Check camera, lens, scale, chart, recorder, adequate media, time sync, labels and recovery copies. Reserve session ID. | Kit checklist and clock offset |
| F05 · H | F04 | **Make a trial pass** — Record slate and test sample. Check focus, clipping, orientation, noise, time base and storage on the real files. | Pass or repeat note |
| F06 · H | F05 | **Capture context** — Record approach, adjacent structures, orientation, conditions and operating context. Cross-reference the selected bay. | Overview and location sketch |
| F07 · H | F06 | **Bridge wide to close** — Photograph the bay, jamb and defect with a common landmark at every change in scale. Keep side and up direction. | Nested sequence with matching landmarks |
| F08 · H | F07 | **Capture controls** — Record intact and affected areas with consistent framing, lighting and condition. Include a normal example alongside exceptional damage. | Paired control IDs |
| F09 · H | F08 + G07 on survey | **Close the session** — Review backs, edges, missed viewpoints and corrupt files. Reshoot where possible. Log remaining gaps and verify copies before clearing media. For surveys, wait for the provisional reconstruction check where available before leaving. | Session log and recovery check |

### 05 · Acquire calibrated geometry and material evidence

Which values can be measured?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| G01 · M | F07 | **Select a stable patch** — Mark a planar area or rigid subject. Record movement, gloss, repeated texture and risks to reconstruction. | Patch ID with boundaries and limitations |
| G02 · H | G01 | **Set scale** — Place a known span in plane and a second independent check span when feasible. Measure multiple units and joints separately. | Endpoint IDs, units and uncertainty |
| G03 · H | G01 | **Record illumination** — Record a neutral target and color chart under matching light, exposure settings and capture profile. Repeat on light changes. | Chart image and lighting ID |
| G04 · H | G02, G03 | **Capture the face** — Shoot the least-oblique useful frame, plus clean and comparison views. Avoid clipped channels and directional contamination. | Original face and control frames |
| G05 · H | G04 | **Capture response** — Record opposite grazing directions or controlled separated reflection views. Label which pass isolates which information. | Paired observations, limits on inference |
| G06 · H | G04 | **Collect scan coverage** — Move the camera, keep overlap, cover both sides of returns and fill blind spots. Keep moving people out. Preserve intrinsics and order. | Sequence IDs and camera path |
| G07 · G | G06 | **Check reconstruction** — Inspect alignment, holes, duplicate features and a withheld known length. Reject a plausible fit with unexplained drift. | Alignment and independent length residual |
| G08 · M | G05, G07 | **Assess measurable outputs** — Assign separate verdicts for length, relief, color and response. Document any artist estimate. Return gaps to a new capture pass. A missing pass must be logged. A measured dimension alone does not require all imaging channels. | Channel-specific evidence report |

### 06 · Acquire time-dependent evidence

Can a second specialist reconstruct the event?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| T01 · G | I08, A12 | **Define the event** — Name initial state, contact, release, recovery and variations in speed, direction, weight or medium. | Event sheet with state boundaries |
| T02 · P | T01 | **Verify recording scope** — Confirm consent, permitted performance and sound uses, bystander treatment and retention. Exclude unresolved takes. | Session access decision |
| T03 · H | T02 | **Set up synchronization** — Record sync cue, true time base, distances, direction, sensor and microphone configuration, speed changes and clock drift. | Sync details and test clip |
| T04 · H | T03 | **Record the action** — Capture approach through recovery. Keep full motion readable and add detail coverage where the same event can be matched. | Uncut motion takes and coverage list |
| T05 · H | T03 | **Record isolated layers** — Record room tone, source action, variation and relevant perspectives. Label perspective, gain and processing. | Audio takes with take IDs |
| T06 · G | T04, T05 | **Annotate time** — Identify events in source time, sync matching angles and note uncertainty or speed ramps. Mark edited or mixed examples separately. | Timestamp or sample ranges |
| T07 · V | T06 | **Review playback** — Verify repeated contacts, transients, clipped events, drift and camera perspective. Describe the transfer limits to game timing. | Event comparison and gap list |

### 07 · Ingest and preserve lineage

Can the selected evidence be found again?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| N01 · L | I08 + chosen routes | **Register sources** — Collect the selected route outputs. Preserve the original title, creator, origin ID, capture versus access date and original technical metadata. | Source register, including missing fields |
| N02 · L | N01 | **Verify the originals** — Where files are permitted, verify decodability, dimensions, counts and a content digest. For link-only sources verify the locator and inspectable section. | Inventory and integrity status |
| N03 · P | N01 | **Check sensitive fields** — Identify faces, plates, location, personal data and contractual restrictions. Limit access and keep private data off public boards. | Retention and preview rules |
| N04 · L | N02, N03 | **Preserve versions** — Keep approved originals unchanged. For each derivative record parents, revisions, crop or timing, color processing, editor and tool. | Parent links and transformation record |
| N05 · L | N04 | **Detect duplicate families** — Use byte equality, shared issue IDs, common features, timing and manual comparison. Keep scan sequence frames together. Avoid false merging. | Canonical group IDs and related sources |
| N06 · G | N04 | **Inspect fidelity** — At intended use size check occlusion, compression, clipping, manipulation, focus and missing edges. For time media check sync and missing intervals. | Per-region defects and salvageable uses |
| N07 · P | N05, N06 | **Review inherited limits** — Review each contributing source and approval scope. Hold any unverified planned action. Restrict or replace the disputed component. | Action-by-action permissions and review date |

### 08 · Classify and annotate

What is observable and what is interpretation?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| C01 · L | N07 | **Classify medium** — Distinguish photo, render, drawing, text, sound, motion, scan and generated study. Assign acquisition method independently. | Medium and evidence type |
| C02 · C | C01 | **Locate the subject** — Tag site, assembly, component, material and feature at the smallest useful level. Keep object identity and context together. | Canonical subject path and raw name |
| C03 · M | C01 | **Classify the view** — Record angle, framing, scale confidence, lighting direction, conditions, time, camera or listener perspective. | View facets and explicit unknowns |
| C04 · M | C02, C03 | **Isolate a region** — Use page and section, normalized coordinates on an oriented image, clip timecode or scan selection. Link the wide parent view. | Reproducible observation locator |
| C05 · M | C04 | **Describe the observation** — Record one observable property, magnitude or relationship without attributing a cause. Distinguish source-reported quantities from personal measurements. | Atomic observation |
| C06 · G | C05 | **Validate each quantity** — Keep original units and definition. Record endpoints, transformations, tolerance, uncertainty and independent check if required. | Measurement note or a reason to withhold numbers |
| C07 · C | C05 | **Separate inference** — Describe plausible causes, at least one alternative where ambiguous and a discriminating follow-up observation. | Hypothesis and falsifier |
| C08 · G | C06, C07 | **Set scope of use** — Choose inspiration, context, shape, dimension, appearance, response, motion, sound or source data. Explicitly state unsupported claims. | Observation-to-question mapping |
| C09 · L | C08 | **Normalize without losing context** — Enforce valid vocabulary, resolve aliases, retain the creator term and split multi-subject records as needed. | Indexed annotations |

### 09 · Challenge the evidence

Would a second person reach the same conclusion?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| QA01 · V | C09 | **Reopen the evidence** — A different worker locates the exact region from the ID alone. Compare against the original, independent of the first caption. | Independent reading or failed lookup |
| QA02 · V | QA01 | **Challenge false precision** — Check unit definitions, projection, color management, timing, artifacts and unsupported causal claims. Recalculate a high-impact measurement. | Corrections and repeatability notes |
| QA03 · P | C09 | **Test independence** — Check parent captures, mirrors and derived maps. Separate source families from multiple observations of one specimen. | Counts by source group and specimen |
| QA04 · C | QA03, QA02 | **Resolve conflicts** — Compare region, era, product, capture method and state. Keep plausible alternatives separate. Escalate unresolved critical differences. | Contradiction register with owner |
| QA05 · V | QA04 | **Check representativeness** — Compare reference candidates to intact, typical and extreme cases. Reject mismatched viewpoints and unjustified extrapolation. | Preferred, limiting and excluded examples |
| QA06 · D | QA05 | **Compute coverage** — For each question count eligible independent groups, record missing channels, permitted actions and conflicts separately. | Pass, partial, blocked or excluded by question |
| QA07 · D | QA06 | **Route gaps** — Create a new scoped request for missing proof, or request a documented estimate or design decision. Release unaffected work independently. | Linked follow-up ID with specific acquisition target |

### 10 · Issue a versioned reference pack

What may the next person do?

| ID · role | Requires | Work and test | Evidence |
|---|---|---|---|
| P01 · L | QA07 | **Assemble the board** — Arrange original context, assembly, feature, intact control, adverse example and unresolved comparison. Use links where copies are not approved. | Board with stable IDs and captions |
| P02 · M | QA07 | **Build the technical sheet** — Preserve measured, reported, computed, assumed and unknown values separately. Include units, tolerances, session boundaries and exclusions. | Technical sheet with provenance |
| P03 · C | P01, P02 | **Translate evidence to choices** — Label artistic choices. Select what to preserve, simplify and avoid at each gameplay distance. Keep a blind test view separate. | Art-direction proposal |
| P04 · V | P03 | **Run a retrieval test** — Ask a fresh worker to find an approved item, reject a deceptive near match and explain the unresolved gap. Confirm no restricted material escapes. | Search results with expected inclusions and exclusions |
| P05 · H | P04, A12 | **Decide the art direction** — The lead records decisions by use. Record partial approval without silently upgrading missing observations or granting unrelated rights. | Decision, reviewer, revision and open exceptions |
| P06 · D | P05 | **Publish the permitted subset** — Pin manifest, observation and reviewer revisions. Dispatch only consumers with all blocking requirements accepted for the requested action. | Versioned release or a documented hold |
| P07 · L | P06 | **Record downstream dependencies** — Link each consumption to question, observation, source revision, permissions and specific downstream asset or study. | Reverse index for future changes |
| P08 · D | P07 | **Test invalidation** — Simulate a superseded source or withdrawal. Hold impacted decisions and rebuild their consumer list. Preserve unrelated decisions. | Change-impact report and next review event |
