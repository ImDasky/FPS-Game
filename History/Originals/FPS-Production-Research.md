# Building an original 20-player FPS with DOT

**Production research • 20 December 2026 • Pilot design 0.1**

The first production milestone is a firefight worth replaying. A player sprints toward a brick doorway, spots a moving opponent, aims, fires, ducks back, interrupts a reload and returns to contest an objective. Both players can explain what just happened. The server record supports them. The game stays responsive with 18 other players in the match.

That moment exercises the parts of a shooter that have to work together. Use it as the reference for the first room, weapon, animation set, sound mix, network trace and test suite. Then have a fresh worker build a second encounter using the same kit. A beautiful first corner proves craft. The second reveals how much of that craft the pipeline can reproduce.

**Scope.** This is a proposed experiment. No game, build, playtest or model availability has been verified. The companion `FPS-Pilot.json` describes 82 proposed tasks and their acceptance criteria. It is planning data, with no assumption that DOT can import it natively.

## 1. What the research changes

| Evidence from production or research | Decision for this project |
|---|---|
| [Riot's environment team](https://playvalorant.com/en-us/news/dev/the-art-of-valorant-map-environments/) describes playable grayboxes, art blockouts, repeated playtests, close alignment of meshes to level geometry, tiling textures and deliberate control of visual noise. | Keep the complete map cheap to edit. Test expensive art in a separate scene. Bring them together at one protected corner before extending art across the map. |
| [The Black Ops 6 team](https://www.callofduty.com/uk/en/blog/2024/09/call-of-duty-black-ops-6-mp-road-to-launch) used beta spawn data to tune its logic and continued to adjust camera movement. | Instrument each life in the graybox. Collect clips from the player who just spawned alongside aggregate data. Reassess after layout changes. |
| [Battlefield Labs](https://www.ea.com/games/battlefield/battlefield-6/news/battlefield-labs-destruction) tested whether players could tell what would break, how debris affected play and how new routes changed tactics. | Decide early whether destruction defines the game. If it does, include one replicated breach and its aftermath in the pilot. It changes collision, routes, readability and server work. |
| [Riot's hit-registration analysis](https://playvalorant.com/en-gb/news/dev/the-state-of-hit-registration/) describes correct results that looked wrong to players. [Its arsenal breakdown](https://playvalorant.com/en-us/news/dev/how-the-valorant-arsenal-was-built/) explains how sound, animation and effects express weapon identity. | Run one automated judgment on shot outcomes and a separate human judgment on what the audiovisual cues communicated. |
| [OpenAI's harness engineering report](https://openai.com/index/harness-engineering/) and [Anthropic's long-running agent experiments](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) emphasize inspectable environments, persisted progress and end-to-end checks. | Invest in a reproducible build, in-engine evidence and short handoffs before commissioning content at scale. These are software case studies. Their results do not establish game art quality. |
| [Google Research's agent study](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/) found that task structure changed the benefits of parallel agents. Its benchmarks were outside game production. [OpenAI's multi-agent guidance](https://developers.openai.com/api/docs/guides/responses-multi-agent) also cautions about shared state and serial tasks. | Use six as a ceiling. Compare workflow variants on this game and record how much time disappears into handoffs, builds and rework. |

## 2. Make the creative decisions that change the task graph

The right level of realism depends on what a player is meant to notice at full speed. Resolve the following in a one-page brief. The working choices below keep the first experiment small and reversible.

| Decision | Pilot assumption | Consequence if changed |
|---|---|---|
| What makes the match distinctive? | Fast infantry encounters around one contested objective, with readable routes and weighty audiovisual feedback | Squad revives, vehicles or terrain destruction require new state, map metrics and tests before the layout is approved. |
| Who plays? | At most 20, with a 10v10 full session, respawns and solo admission | Parties, persistent lobbies, private matches, backfill and team switching each need explicit policies. A server limit alone does not implement them. |
| What should a good fight feel like? | Brief exposure, legible recoil, immediate local cues and a chance to break contact | Set target movement, engagement distances and time to defeat together. Changing speed forces a route and spawn retest. |
| Where does it run? | PC first, one named target machine and one server configuration | Controller support, low-end GPUs and console targets change UI, input, performance and certification work. |
| What does the team make or source? | Original art direction, custom distinguishing pieces and cleared reusable inputs | Track source, rights, modifications, version and replacement cost. Compare time to adapt a licensed base against making one from scratch. |

**Art brief example.** A rain-cleared freight depot in cool daylight. A warm yellow loading canopy marks the objective. Worn brick and painted steel carry most of the scene. Keep hard contrast and text above head height near fighting lanes. Use wet patches only where drainage makes sense. Reject busy mortar that competes with a moving head or glossy vertical walls without a reason. This is an example direction, open to replacement.

**Early fork for destruction.** If breachable cover is a signature feature, insert tasks after the first shot works. Specify intact, damaged and open states. Implement one server-controlled transition. Replicate it to late joiners. Switch collision, sightlines, movement and sound together. Test both approaches, spawn choices and worst-case frame cost before signing off on the layout. This branch is outside the default task count.

## 3. Prove the production method before scaling

Use the same approved reference, test scene, source rights, worker model, tools and acceptance standard for each variant. Set the total budget in advance and include coordinator work, failed runs, rendering and review. Capture wall time separately from total effort.

| Trial | Organization | Question |
|---|---|---|
| A | One worker receives the whole brick corner and the end criteria. | What can one broad assignment do? |
| B | One worker follows the same staged breakdown and intermediate checks as trial C. | Does decomposition improve the outcome by itself? |
| C | DOT gives independent work to available workers with the same staged checks as B. | Does concurrency save time, improve quality or create integration work? |

Run a low-cost screening pass first. Repeat promising trials with fresh contexts and at least one different material or encounter before concluding the method transfers. Keep the best attempt and every failed attempt in the accounting. Rotate presentation order and hide the workflow label from reviewers. Include an unseen camera path or lighting condition to expose improvements that only work in the known screenshots.

**How to decide.** Reject results that fail a mandatory check. For remaining results, compare blind visual preference, target recognition errors, time to identify, performance delta, human correction minutes, elapsed time and total cost per accepted result. Count a trial that exhausts its budget without passing as a failure. A tiny sample guides the next test and cannot establish a general win rate. If B and C look equally good, use C only where its time savings justify coordination. Repeat the comparison on a reload interruption to test tightly coupled work.

## 4. Give DOT a production system

### Shared project memory

| Record | Minimum durable content | Who changes it |
|---|---|---|
| Game brief and decisions | Intended experience, exclusions, open choices, reasons and superseded versions | Creative lead with DOT |
| Gameplay and scale contracts | Units, capsule, camera, collisions, speeds, timing, event schema and authority | Appointed system owner |
| Reference collection | Approved and rejected stills, footage, audio, annotations, rights and provenance | Art or audio lead |
| Budget sheet | Hardware, settings, test route, target percentiles, memory, traffic, tolerances and headroom | Performance owner |
| Task graph | Dependencies, input versions, allowed edits, status, reviewer and evidence | DOT |
| Asset register | Source project, generator seed, export recipe, material and mesh versions, usage list | Author, verified on import |
| Build record | Revision, build recipe, workload, logs, traces, captures, verdict and rollback target | Automation and reviewer |

Keep large binary content under version control with exclusive ownership where merging is unsafe. Prefer editable sources, parameter presets and reproducible exports. Isolate worker checkouts, caches where required, temporary output, test ports and editor sessions. Give one integrator write access to the shared scene at a time. Two branches alone cannot resolve conflicting edits to the same binary package.

### What makes a task small enough?

A worker should be able to name one **observable decision**, its inputs, its owned output, and how to reproduce a failure. Split the job when any part can fail or be accepted independently. Keep changes together when they must be judged in the same playback or share one editable source. Several steps of a single material graph may stay with one artist over successive checkpoints. A checker or batch script can process hundreds of similar items without a new agent for each.

A task in the companion file is a planning unit. Before dispatch, DOT binds it to real files, revisions, tool capabilities, a test recipe, a budget and a reviewer. Broad integration tasks can expand into child tasks after an initial measurement. Preserve the parent acceptance test. A passed child cannot silently waive a failed parent.

**Worked example for B05, tangent normal**

| Field | Example assignment record |
|---|---|
| Pinned inputs | Accepted B04 height master, brick scale, source graph, seed, engine tangent convention and test fixture |
| Allowed change | Normal conversion and export preset in a separate work area. No edits to the height source, material lighting, camera or acceptance baseline. |
| Output | Conversion source, texture, import settings and a reproducible export record |
| Mandatory tests | Check orientation, seamless wrap and normal data import. Compare glancing-light render with a known raised control and an intentionally inverted control. |
| If it fails | If the height is already wrong, return the defect to B03 or B04. If the preview is correct and engine import fails, isolate the import preset. |
| Review | Another worker reruns the test from the pinned inputs. Final surface approval waits for B10 and B11. |

### Scheduling and handoffs

1. **Read the last accepted build.** Verify the baseline first. Keep unrelated pre-existing failures separate.
2. **Select ready tasks.** Require current, accepted inputs and available tools. Prioritize work that removes uncertainty or unblocks other work. Reserve write paths and scarce machines.
3. **Dispatch a bounded batch.** Send each worker its relevant references, contracts, test recipe and explicit exclusions. One worker may own successive tasks. DOT maintains the authoritative decision record.
4. **Collect evidence.** Require source changes, outputs, exact reproduction steps, build ID, captures, measured results, remaining defects and cost. A screenshot of an editor material ball cannot close a gameplay task.
5. **Review independently.** Reproduce failures on the candidate revision. Keep acceptance tests and approved references outside the author's write scope. Use human judgment for creative direction and play feel.
6. **Integrate and retest.** Merge into a staging build, run the affected parent checks and smoke tests, then approve or roll back. An accepted change to a shared input marks dependent evidence stale until its impact is checked.
7. **Recover from repeated failure.** After two unsuccessful attempts at the same defect, pause that branch. Classify it as an unclear reference, bad input, unavailable tool, implementation error or integration mismatch. Change the relevant condition before retrying. Keep unrelated work moving.

**Example six-worker batch.** Once the relevant inputs pass, one worker handles B03 relief, a second B06 base color, a third K02 straight wall, a fourth K03 corner, a fifth K04 doorway, and a sixth independently measures N06 network conditions. The shared mask is read-only and individual outputs stay separate. B05 waits for the final height. K05 waits for the kit pieces and material checks. Reassign workers to review other people's work afterward. A queue with only two ready tasks should run two.

**Capability check.** [OpenAI's subagent documentation](https://learn.chatgpt.com/docs/agent-configuration/subagents?site_locale=en&surface=app) describes model and effort options. The [Agents API](https://developers.openai.com/api/docs/guides/agents-api/multi-agent) documents a default limit of six workers in that API. DOT availability is account and environment dependent. [Community reports from December 17–18](https://community.openai.com/t/dots-shows-gpt-6-3-astra-as-the-default-but-new-subagents-are-rejected/1436900) describe some failed GPT-6.3 launches. For F02, run a trivial job, confirm the result and reported configuration if visible, then test concurrency. Record an unavailable or unverifiable configuration explicitly. Preserve the same dependencies if fewer slots work.

## 5. Build a material that survives gameplay

Treat the brick wall as a reusable family of surfaces. [Adobe's Brick Generator](https://experienceleague.adobe.com/en/docs/substance-3d-designer/using/substance-graphs/nodes-reference-for-substance-graphs/node-library/texture-generators/patterns/brick-generator) exposes repeat, offset, gap and bevel controls. [Epic's physically based material guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine) describes the distinct roles of base color, roughness and other surface inputs.

1. Establish the bond and real scale. For an illustrative 2 m square repeat with a 250 mm horizontal pitch and 80 mm course pitch, use eight units across and 25 courses high. A conventional half-offset bond alternates every two courses, so **25 courses would break the repeat**. Use 24 courses over 1.92 m or 26 over 2.08 m, then verify a tiled sheet. This is exactly the sort of simple check an automated validator should catch.
2. Generate stable per-brick IDs and mortar masks. Save the graph and seed. These are the shared inputs for color, height and roughness. A random stain should stay attached to the same brick across maps.
3. Separate mortar depth and uneven faces from fine chips and pores. Derive normals from the shared height data. Keep directional lighting out of base color. Review roughness under a moving light. Brick and mortar are nonmetallic.
4. Use surface shading for small relief. Where a broken edge changes the silhouette, make a mesh. Test expensive displacement separately. Preserve the approved collision and shot-blocking boundary or submit a gameplay change.
5. Import in engine and compare near, medium and far views under fixed neutral light and grazing light. Check scale, seams, color space, compression, mip transitions, repetition, memory and runtime cost.
6. Fit the texture to a straight wall, a corner and a doorway. Test a long run, then place the kit in a live fight. Use matched replays against the simpler version. If target recognition gets worse, isolate mortar contrast, detail frequency, exposure and effects one at a time.

**Reuse test.** An alternate brick color should be a parameter change. A new bond may require a new mask and regenerated outputs. A breach changes the physical environment and requires gameplay review. Those changes should trigger different amounts of work.

## 6. Build a shot that survives latency

Give every test shot an identity shared by input, the server result and both client captures. Log simulation tick, shooter, sequence, pose, weapon state, ammo change, collision result, damage, feedback and frame time. Align clocks explicitly and record uncertainty.

| Observation | Likely next check |
|---|---|
| Server records two hits for one accepted shot | Replay handling and duplicate event protection |
| Correct damage, but a player reports a miss | Marker timing, impact placement, muzzle flash, sound and the target's motion |
| Correct on the range, wrong at the doorway | Compare camera line, muzzle obstruction, rendered mesh, hit volume and server collision |
| Correct locally, inconsistent in a delayed match | Inspect timestamp conversion, history window, correction and event ordering |
| Correct one-on-one, poor with 20 players | Compare server tick overruns, bandwidth, client frame spikes and load-generator saturation |

For interruption testing, define the moment the ammo count commits. Cancel immediately before, exactly on and immediately after that point. Repeat while moving and with simulated network delay. Verify the server count, visible magazine, hand pose, sound, HUD and next legal shot. A finished reload animation with an impossible ammo state fails the encounter.

## 7. Minimum technical environment

UE5 and C++ are a proposed starting point. Compare a small custom project with a reference implementation before adopting a large template. [Epic's dedicated server walkthrough](https://dev.epicgames.com/documentation/unreal-engine/setting-up-dedicated-servers-in-unreal-engine?lang=en-US) uses Lyra and requires an engine source build for that workflow. Price the build machine, storage, licenses and iteration time early.

| Need | Candidate approach | Proof of access |
|---|---|---|
| Editable geometry and surfaces | Blender scripts, Substance Designer graphs if licensed, or another reproducible content tool | A fresh worker can regenerate and export the sample asset. |
| Import and inspection | [Unreal Editor Python](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python) for editor operations, C++ for game logic | A known bad sample fails an import check and the corrected sample passes. |
| Rendering and motion | GPU-capable build runner, fixed cameras, scripted first-person replays and [screenshot comparisons](https://dev.epicgames.com/documentation/unreal-engine/screenshot-comparison-tool-in-unreal-engine?lang=en-US) | A deliberate visual regression is detected. Independent reviewers can retrieve full-resolution clips with sound. |
| Multiplayer sessions | Packaged server and clients, [Gauntlet](https://dev.epicgames.com/documentation/unreal-engine/gauntlet-automation-framework-overview-in-unreal-engine?lang=en-US) or equivalent, custom game-specific assertions | Two clients see the same round and a known scoring error fails the test. Gauntlet requires prepared builds. |
| Adverse conditions | [Network emulation](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-network-emulation-in-unreal-engine) and traces | Observed round-trip delay and loss match the defined profiles. |
| Performance | [Frame-time profiling](https://dev.epicgames.com/documentation/unreal-engine/introduction-to-performance-profiling-and-configuration-in-unreal-engine) on named hardware | A repeatable path produces client CPU, GPU, memory and server measurements separately. |

If DOT cannot directly run the engine, a build runner can accept a revision and approved job name and return its logs, images, clips and traces. If no runner exists, flag engine-dependent work as unverified. Fast previews can guide iteration while the actual build remains the acceptance environment.

## 8. Define quality in advance

Use the following as candidate criteria. Set final limits in F04 with the intended hardware and gameplay. Retain the raw observations, sample count, build and settings. Do not average away a failed requirement.

| Dimension | Example pilot test | Acceptance rule |
|---|---|---|
| Runtime | On the target PC, repeat the same fight three times after a warm-up. Record p50, p95, p99 frame times and individual hitches. Test cold-start issues separately. | An illustrative 60 fps target gives 16.67 ms per frame. Choose the percentile and hitch limit before comparing art passes. |
| Server | Run 20 active client connections through combat, disconnect, replacement, round end and restart. Record actual tick intervals, processing time, CPU and traffic. | At a proposed 60 Hz, each tick has 16.67 ms total. A proposed 20% processing reserve gives about 13.33 ms. Select the percentile, reserve and allowed overruns separately from client targets. |
| Network correctness | Example measured round-trip profiles of 20, 80 and 150 ms, with additional loss trials at 1% and 3%. Include clean controls. | No duplicate damage, impossible ammo, incorrect winner, stale score or roster above 20 in the defined tests. Record disconnect and recovery behavior. |
| Visual quality | Matched camera, movement and lighting against the reference, with a hidden route. Review stills, clips and interaction. | No broken seams or obvious popping on the test path. Creative reviewer names remaining differences and explicitly accepts the result. |
| Readability | Randomize target-present and target-absent clips with matched poses, ranges and exposure. Rotate which version a player sees first. | Compare misses, false positives and identification times against limits agreed before testing. An inconclusive sample triggers more observation. |
| Pacing and fairness | Log first contact, engagement range, spawn sightlines, time to death after spawn, objective uptime and route use by side. | Review repeated outliers with footage. Swap teams and retest changes. Avoid inferring team balance from one match. |
| Reproducibility | A fresh worker builds the second corner from approved assets. | Source, rights, versions and build steps are complete. Record manual repair time and quality drift against the first corner. |

Bots and scripted clients are useful for repeatable load. Twenty bots running only on the server omit connection and client behavior. Twenty connected scripted clients still cannot answer whether twenty people found the match fair, exciting or clear.

## 9. What follows the pilot

Only expand when S06 has a recorded decision. The remaining production work is substantial.

- **Gameplay and content.** Finish the rest of the map zone by zone, then add contrasting weapon roles, locomotion transitions, character variations, effects, animation coverage, audio environments, game modes and map variants. Reuse the range, shot traces and kit tests.
- **Online service.** Extend session admission into parties, invites, discovery, regional server allocation, join and leave policy, reconnect, team balance, matchmaking, identity, moderation, fair-play controls and operational monitoring. Test partial lobbies as well as full ones.
- **Player experience.** Add onboarding, settings, remapping, controller feel where needed, accessible visual and audio cues, localization, menus, social controls and post-match flow.
- **Release engineering.** Define hardware coverage, performance tiers, soak and failure tests, crash reporting, patch and rollback rehearsal, asset clearance, distribution requirements and ongoing hosting cost. Recheck integration after each content batch.

**The next planning decision** is whether the signature moment is a fast exchange around dependable cover or a fight that changes because the wall can be breached. That choice determines whether to activate the destruction branch before producing the map. A later DOT prompt should point to approved decisions, the task graph, test recipes and the current build record.

## Appendix · Pilot dependency index

Read each row as a proposed outcome. The companion JSON holds the detailed test, suggested specialty and review type. The rows are grouped by subject. Follow the prerequisite IDs for execution order. F01 and F02 can start independently.

### Setup · Prove a worker can make and verify a change

| ID | Deliverable | Requires | Evidence |
|---|---|---|---|
| F01 | Define the pilot | Start | Signed brief |
| F02 | Verify execution access | Start | Runner inventory and probe logs |
| F03 | Pin the toolchain | F02 | Build log and manifest |
| F04 | Specify measurement conditions | F01, F02 | Versioned budget sheet |
| F05 | Set the shared scale | F01 | Dimensioned test drawing |
| F06 | Set the visual target | F01 | Reference board and provenance |
| F07 | Separate workspaces | F03 | Isolation test log |
| F08 | Build a fixed camera fixture | F03, F05 | Camera manifest and baseline images |
| F09 | Test the evidence pipeline | F07, F08 | Passing and failing CI runs |

### Network · Establish a real session and capacity boundary

| ID | Deliverable | Requires | Evidence |
|---|---|---|---|
| N01 | Start the server | F09 | Process log |
| N02 | Connect two clients | N01 | Three correlated logs |
| N03 | Cap admission at 20 | N02 | Join trace for 21 attempts |
| N04 | Release a seat | N03 | Roster timeline |
| N05 | Balance the teams | N03 | Roster fixtures |
| N06 | Calibrate network conditions | N02, F04 | Profile definitions and measured traces |
| N07 | Establish idle capacity | N03, N06 | Idle baseline with machine allocation |

### Movement · Turn dimensions into a playable test range

| ID | Deliverable | Requires | Evidence |
|---|---|---|---|
| P01 | Build a metric range | F05, F09 | Measured map and top view |
| P02 | Implement ground movement | P01, N02 | Position curves |
| P03 | Set camera and crouch | P02 | Pose captures and collision checks |
| P04 | Tune sprint transitions | P02 | Speed plots |
| P05 | Verify remote peeking | P03, P04, N06 | Paired clips with position traces |

### Combat · Make one shot correct and legible

| ID | Deliverable | Requires | Evidence |
|---|---|---|---|
| C01 | Specify one rifle | F01, F05 | State chart and test cases |
| C02 | Identify shot events | C01, N02 | Correlated event log |
| C03 | Enforce shot eligibility | C02 | Boundary and duplicate tests |
| C04 | Resolve a shot at cover | P03, C03 | Debug overlay and expected hit table |
| C05 | Test moving targets under delay | C04, N06 | Time-aligned hit traces |
| C06 | Apply damage once | C05 | Damage ledger |
| C07 | Implement reload and cancel | C03 | Inventory timeline |
| C08 | Tune aim and sprint exit | P04, C03 | Frame-stepped clip |
| C09 | Tune recoil and return | C08 | Aim curves and target images |
| C10 | Verify the duel | C06, C07, C09, P05 | Two-client replay pack |

### Presentation · Give the same shot a readable identity

| ID | Deliverable | Requires | Evidence |
|---|---|---|---|
| V01 | Block first-person shapes | C01, F06, F09 | First-person contact sheet |
| V02 | Align rig and sights | V01, C08 | Socket overlay |
| V03 | Animate fire and recovery | V02, C09 | Side-by-side recoil captures |
| V04 | Animate reload interruption | V02, C07 | Slow-motion sequence |
| V05 | Build the remote combat pose | P03, V01 | Observer clip with hit-volume overlay |
| V06 | Sync the owner shot | C02, F09 | Waveform against shot IDs |
| V07 | Shape the remote report | V06, P01 | Listener test and loudness capture |
| V08 | Set muzzle and impact effects | V02, C04 | Burst clip on light and dark surfaces |
| V09 | Show confirmed hit feedback | C06 | HUD capture and event diff |
| V11 | Finish the rifle surfaces | V02, F06 | Lit close-ups and editable mesh |
| V12 | Finish hands and gloves | V02, V04 | Contact sheet and rig source |
| V13 | Finish one remote character | V05, F06 | Turntable and distance clips |
| V10 | Judge the complete shot | V11, V12, V13, C10, V03, V04, V05, V07, V08, V09 | Decision and timecoded notes |

### Match · Test a full layout in simple geometry

| ID | Deliverable | Requires | Evidence |
|---|---|---|---|
| M01 | Sketch two route options | P01, F01 | Annotated overheads |
| M02 | Build the cheaper layout hypothesis | M01, P04 | Playable graybox and route IDs |
| M03 | Audit sightlines and travel | M02, P03 | Route table and ray overlay |
| M04 | Score one objective | N05, M02 | Objective timeline |
| M05 | Choose a respawn | C06, M03, N05 | Candidate scores and fallback replay |
| M06 | Complete two rounds | M04, M05 | Round-transition log |
| M07 | Instrument match events | M06 | Event schema and reconstructed life |
| M08 | Exercise a full match under load | M07, N07, C10, N04, M12 | Active-load report and traces |
| M09 | Observe a small human session | M07, C10, V05, M12 | Annotated 2v2 or 4v4 footage |
| M10 | Run a 10v10 graybox session | M09, M08 | Match notes, heatmaps and issue list |
| M11 | Retest the disputed route | M10 | Before and after evidence with approval |
| M12 | Present the match loop | M06, V09, N03 | HUD states and join flow |

### Brick · Build an editable surface with a shared pattern

| ID | Deliverable | Requires | Evidence |
|---|---|---|---|
| B01 | Choose a brick reference | F05, F06, F02 | Annotated sample |
| B02 | Make a repeating bond | B01 | Graph, seed and tile sheet |
| B03 | Sculpt the large height changes | B02 | Height master and profile |
| B04 | Add small-scale relief | B03, F09 | Detail layer and motion comparison |
| B05 | Derive the tangent normal | B04 | Normal output and lit turntable |
| B06 | Build clean base color | B02 | Flat color sheet |
| B07 | Build roughness variation | B03, F09 | Roughness sheet and lit strip |
| B08 | Package the material | B05, B06, B07 | Editable source and output manifest |
| B09 | Import into the reference level | B08, F09 | Import report |
| B10 | Check the long wall | B09, F04 | Contact sheet, flyby and cost delta |
| B11 | Judge player visibility | B10, V13 | Blind results with accept or rework decision |

### Kit · Protect game geometry as the scene gains detail

| ID | Deliverable | Requires | Evidence |
|---|---|---|---|
| K01 | Define modular interfaces | P01, F06 | Kit drawing |
| K02 | Build a straight segment | K01 | Mesh source and snap test |
| K03 | Build a corner return | K01 | Corner test |
| K04 | Build a doorway | K01 | Traversal and trace report |
| K05 | Fit surfaces across seams | K02, K03, K04, B10 | Assembled kit under rotating light |
| K06 | Dress one contested corner | K05, M11, B11 | Geometry diff and comparison clip |
| K07 | Light the encounter | K06 | Paired route captures |
| K08 | Add a single landmark | K07 | Callout test and wide angles |
| K09 | Mix movement and impacts | K06, V07 | Multiplayer listener recordings |

### Slice · Check the complete encounter and repeat it

| ID | Deliverable | Requires | Evidence |
|---|---|---|---|
| S01 | Compare art and graybox | K08, K09, V10, M12 | Aligned A/B evidence |
| S02 | Repeat full-load tests | S01, M08 | Trace bundle and change from baseline |
| S03 | Review the playable slice | S02 | Signed scorecard with failures and sample size |
| S04 | Reproduce on a clean machine | S03 | Build manifest and replay comparison |
| S05 | Build a second encounter from the kit | S04 | Reuse report and second playable area |
| S06 | Decide whether to expand | S05 | Decision record and ranked next experiments |
