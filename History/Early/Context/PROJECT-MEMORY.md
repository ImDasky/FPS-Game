# Project memory • Through 03.2

## What the user is building

An original first-person multiplayer shooter for **at most 20 players**. Battlefield 6 and Call of Duty set the user's visual and responsiveness aspirations. The project is building its own assets, tools and game. The immediate deliverable is a **master dependency hierarchy** that DOT can use to coordinate as many as six specialist workers. The precise model label the user supplied was “6.3 astra max”. Neither availability nor integration has been verified. The final orchestration prompt belongs after the process is understood and tested.

The user wants the “assets for the assets first.” When a worker needs a worn wall, ask what lets someone else make a convincing chip, which slice of a reference constrains that chip, where it can be placed, how it affects the visible stock and what happens after transfer. A long list of artistic adjectives cannot answer those questions. Give each worker one operation with an input, a file to return, a falsifiable check and a consumer. Expand where evidence or reuse changes. Keep trivial edits within one operation.

**Working assumptions from the pilot design.** PC, UE5 C++, dedicated authoritative server, up to ten per side, respawns, one infantry objective and one rifle. Start with one full graybox and two dressed encounters. No vehicles or systemic destruction in this pilot. These choices are adjustable pending F01. The user's hard lobby ceiling remains 20. A credible first proof involves sprinting, spotting, firing through a depot entrance, a reload interruption, cover, re-engagement and an objective contest. Verify both player perspectives and the server record. A second encounter tests whether the tooling transfers.

## What has been produced

| Step | Durable result | Where to look |
|---|---|---|
| Research and pilot | Production rationale, original 82-task plan, one test firefight and a plan to reuse the kit | History/Originals/FPS-Production-Research.md, FPS-Pilot.json and Project/pilot.json |
| Source workshop | Deconstruct the brick doorway down to reference crops, gauges, stamps, attachment rules and protected gameplay edges | History/Originals/FPS-Source-Asset-Workshop.md |
| 01 · Reference acquisition and classification | 83 reusable checks. Identify the question, author, permission, scale, observation, uncertainty and transfer scope. Keep gaps explicit. | Project/ref01/, reference/catalog.json and documentation/FPS-Reference-01.md |
| 02 · Primitive asset manufacturing | 343 checks and a numerical bench. Manufacture fields, boundaries, sections and fixtures, including controls and downstream tests. | Project/primitives/, primitives/bench/Field-study.png and documentation/FPS-Primitives-02.md |
| 03 · Procedural tools | 117 checks. Compose controlled parts, stable identities, editable overrides and a depot study. The initial wall exposed a quality failure. | Project/tools/, documentation/FPS-Procedural-Tools-03.md and the saved FPS-Depot-03.png |
| 03.1 · Brick revision | A revised physical master, ten comparison renders, a transfer mesh and diagnostics. The user said the brick update “looks so much better.” | Viewers/Brick-Comparison.html, Project/examples/, History/Originals/DOT-Brick-Workflow-031.md |
| 03.1 · System-wide change, v2 | 13 physical stages per family, eight actual form studies, procedures for twelve families, recurring failure tests and one rejection case for each pilot task | Project/Physical-Surfaces-031.md, studies/, Regressions.md and Viewers/DOT-Surface-Review.html |
| 03.2 · Response and composition, v3 | 18 further stages per family, 120 common operations and 13 specific instructions per family, two synthetic stocks, four service states and two key-light directions | Project/Material-Response-032.md, response/LAB.md, response/lab/plates/Response-Lab.blend and Viewers/Response-Lab-032.html |

Keep historical documents for rationale. Live definitions and their current instructions take precedence over earlier task counts, example paths and suggested approvals. The public studio sources are linked inside the research and technical chapters. They document specific practices. They do not disclose the full pipelines of the benchmark games. This ZIP includes the project research and links. It does not mirror external sites or grant rights to source imagery.

## What the brick failure taught us

The original depot demonstration looked like flat blocks. Stable positions, plausible texture and damage masks had passed checks while the actual faces were mostly flat. A uniform bevel and backing 18 mm behind the face left too little local shadow variation. The user wanted subtle, spatially varied depth and shadows even when a common stock is reused.

The corrective standard is now project-wide. Isolate the physical cause, present a deliberately wrong control and confirm the result in the next representation. Keep neutral material views, a reversed key, grazing views, sections, protected quiet areas and repeated placement. Check the silhouette, the interiors after removing tilt and the actual contact. Use geometry for a profile that affects shape or casts a visible shadow. Use appropriately filtered smaller signals for detail below that scale. Neither high-frequency noise nor a stronger normal map can prove a missing silhouette. A smooth engineered panel should remain smooth where its stock calls for it. Never apply the clay amplitude to everything.

The improved 1.2 m × 0.9 m patch has 58 hosts, 12 recorded events and one pinned edit. Keep r015c004 stable. The median interior span after removing tilt was 2.3865 mm. The reduced front surface has 28,508 triangles. Decoding the saved GLB at 1,082,101 sample locations yielded 0.951 mm P95 error and a 2.596 mm peak at local X 3 mm, Z 429 mm. The bake clamped 4,498 texels near the normal hemisphere boundary. Inspect those areas and the perimeter. The master is a front surface. A full corner return, collision and engine validation are still outstanding. A separate small-chip coverage experiment improved signed integrated depth error at 320 px/m from −22.606% to −0.0042%. These values diagnose the particular specimens. They are unsuitable as universal thresholds.

The eight physical studies cover fired clay, concrete, plaster, asphalt, timber, coated steel, stone and polymer. Glass, fabric, rubber and soil have procedures. The twelve families have different physical requirements. The pilot selects brick, metal, polymer and fabric. Stable ownership, grounded causes, purposeful variation and receiver checks apply beyond materials to weapon presentation, sound, visibility, gameplay and network events.

## What 03.2 settled and left open

- Lock form and camera before changing response. Separate captured evidence from synthetic probes, pigment from illumination, and material ownership from overlying media. Model deposits, breached coatings, absorption and surface liquid independently. Preserve the dry stock.
- The rendered studies use the same geometry through stock, service, damp and film states. Inspect the mortar and the paint near the steel fastener. Reverse the key. The strip light stays fixed. Absorption and a liquid interface have distinct visible effects.
- A rendering failure allowed apparent changes in file metadata without corresponding changes in decoded pixels. The repaired study has 16 distinct RGB frames. Keep the metadata-only failure test and a deliberately unchanged control. Pixel differences establish activity. A reviewer must judge location, direction, magnitude and plausibility.
- A synthetic reflection fit held out three angles. A wrong parameter pair matched the frontal peak yet missed by about 406% at worst on those angles. The fitted pair missed by about 0.82%. Use multiple directions and absolute errors too. The probe does not measure the samples.
- The roughness correction helped in 17 of 18 tested brick cases and 10 of 18 steel cases. Keep the baseline and test per stock, phase and angle. Engine compression, temporal stability, streaming and gameplay readability need live evidence.
- The output is a planner and synthetic demonstration. No current-game fidelity equivalence, calibrated real capture, engine performance, target-platform cook or live 20-player session has been established. The user's positive visual feedback is specific to the revised brick. No formal release receipt has been issued.

## How DOT should work

DOT owns integration. The six proposed lanes cover A gameplay or placement, B networking or primitives, C world construction, D presentation and wear, E tooling and intake, F review and QA. Assignments follow the current graph. Reserve paths, a reviewer, dependencies and a cost/time limit. A free lane alone does not make an operation ready. Issue one checkpoint per available lane and replan after merges. Actual leases, worker access and authenticated review need an external coordinator.

The live graph is Project/dot.py with pilot.json, materials.json, reference/catalog.json and response/bridge.py. The default scope has 82 pilot tasks plus 4 × 31 material stages, giving 206 tasks. All twelve families give 454. The 663 reusable card definitions are applied 2,026 times in the pilot. These counts are different measures. Keep evidence specific to input revision, consumer, scale, build and platform. A reusable tool still needs a receiving test.

Use a new state per scope from state-example.json. The v3 starting queue has 36 reference gaps, 204 waiting tasks and two ready tasks, F01 for DOT to define the pilot and F02 for E to prove access. The full scope has 84 gaps. The fixtures remain unapproved. Do not carry an earlier receipt across changed inputs. In a real run, pin versions before approval. Preserve baseline, candidate, counterexample and receiving evidence where called for. Keep human judgment explicit and block work on genuine missing dependencies.

For the exact procedures read Project/README.md. Inspect the eleven recurring failure classes in Project/regressions.json. Edit source definitions before generated exports. For 03.2 the source includes response/steps.txt, response/stock.txt, response/handbook.md and response/bridge.py. In a copy, response/export.py refreshes the chapter and plans. Keep every older comparison and rerun tests when changing dependencies.
