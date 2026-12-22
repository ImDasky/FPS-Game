# Pilot challenge register

Each row is a required trial. The observation and receiving test are still open. A defect in a shared cause belongs in regressions.json as well as the task that exposed it.

## Setup

Prove a worker can make and verify a change.

| Task | Challenge | Original evidence |
|---|---|---|
| F01 · Define the pilot | A beautiful map with no readable route to the objective. | Signed brief |
| F02 · Verify execution access | A worker claims an editor it cannot open. Run one real import and retrieve its output. | Runner inventory and probe logs |
| F03 · Pin the toolchain | Clean build without the creator's plugin cache. | Build log and manifest |
| F04 · Specify measurement conditions | Report percentiles on a saturated encounter, including a slow client. Reject an average-only verdict. | Versioned budget sheet |
| F05 · Set the shared scale | Overlay the same ruler in model, import, collision and first-person view. | Dimensioned test drawing |
| F06 · Set the visual target | A close-up that looks convincing only in one light. Add the same scene in neutral and opposing light. | Reference board and provenance |
| F07 · Separate workspaces | Two writers claim a binary path. Verify that the second reservation fails. | Isolation test log |
| F08 · Build a fixed camera fixture | Alter exposure on one image. The comparison must be rejected before judging surfaces. | Camera manifest and baseline images |
| F09 · Test the evidence pipeline | A missing texture, wrong unit scale and flipped height ramp must each fail independently. | Passing and failing CI runs |

## Network

Establish a real session and capacity boundary.

| Task | Challenge | Original evidence |
|---|---|---|
| N01 · Start the server | A server starts but registers the wrong map or build. | Process log |
| N02 · Connect two clients | Replay a connection with inconsistent participant identity. Verify both clients agree on the roster. | Three correlated logs |
| N03 · Cap admission at 20 | Race two join requests for slot 20. Rejected requests cannot leave ghost players. | Join trace for 21 attempts |
| N04 · Release a seat | Disconnect mid-respawn and try rejoining around timeout. | Roster timeline |
| N05 · Balance the teams | Join with an odd roster and leave the larger side during a round. | Roster fixtures |
| N06 · Calibrate network conditions | Simulated delay differs from measured round trip. Reject the mislabeled profile. | Profile definitions and measured traces |
| N07 · Establish idle capacity | An overloaded test host reports apparent server lag. Isolate driver and server traces. | Idle baseline with machine allocation |

## Movement

Turn dimensions into a playable test range.

| Task | Challenge | Original evidence |
|---|---|---|
| P01 · Build a metric range | A thin trim projects through a clean cover proxy. Overlay the actual imported geometry. | Measured map and top view |
| P02 · Implement ground movement | Reverse input at a step with delay. Compare owning client, observer and server. | Position curves |
| P03 · Set camera and crouch | A crouch transition intersects ceiling trim or sees over cover before the camera clears it. | Pose captures and collision checks |
| P04 · Tune sprint transitions | Sprint, stop and resume at low and high frame rates. Compare distances. | Speed plots |
| P05 · Verify remote peeking | Compare both sides of a corner peek on the same clock. Reject owner-only clips. | Paired clips with position traces |

## Combat

Make one shot correct and legible.

| Task | Challenge | Original evidence |
|---|---|---|
| C01 · Specify one rifle | A proposed timing target has no defined measurement origin. | State chart and test cases |
| C02 · Identify shot events | Replay an event ID twice. Confirm one authoritative outcome. | Correlated event log |
| C03 · Enforce shot eligibility | Start a reload on the last round and request a conflicting shot. Compare client and server state. | Boundary and duplicate tests |
| C04 · Resolve a shot at cover | Compare authoritative hit traces against visible corners at two graphics tiers. | Debug overlay and expected hit table |
| C05 · Test moving targets under delay | Repeat a crossing target with controlled delay and loss. Require synchronized input and outcome. | Time-aligned hit traces |
| C06 · Apply damage once | Duplicate damage notification must not score twice. | Damage ledger |
| C07 · Implement reload and cancel | Cancel on each side of the ammo transfer frame. Check one consistent inventory. | Inventory timeline |
| C08 · Tune aim and sprint exit | Transition to aiming while sprinting. Compare sight alignment and valid input on the same frame. | Frame-stepped clip |
| C09 · Tune recoil and return | A different frame rate changes recovery duration. Compare time curves. | Aim curves and target images |
| C10 · Verify the duel | Record a disputed shot from both ends and explain the exact outcome without presentation effects. | Two-client replay pack |

## Presentation

Give the same shot a readable identity.

| Task | Challenge | Original evidence |
|---|---|---|
| V01 · Block first-person shapes | Check the untextured silhouette at the widest and tightest camera settings. | First-person contact sheet |
| V02 · Align rig and sights | At pose extremes verify hand contact, sight line and sockets after changing scale. | Socket overlay |
| V03 · Animate fire and recovery | Strip particles and camera shake. Verify the recoil pose and return timing on their own. | Side-by-side recoil captures |
| V04 · Animate reload interruption | Step across every interrupt window. Check hand, prop and inventory alignment before and after. | Slow-motion sequence |
| V05 · Build the remote combat pose | Check crouch silhouette and pose phase against the authoritative capsule in motion. | Observer clip with hit-volume overlay |
| V06 · Sync the owner shot | Mute all but the local event. Reconcile input, playback and server confirmation. No duplicate report. | Waveform against shot IDs |
| V07 · Shape the remote report | Blind front/back and range tests with ambience on and off. Check mono compatibility. | Listener test and loudness capture |
| V08 · Set muzzle and impact effects | Disable bloom and motion blur. Compare event location, occlusion and target contrast in daylight and darkness. | Burst clip on light and dark surfaces |
| V09 · Show confirmed hit feedback | Inject a denied event. Verify that predicted feedback cannot impersonate confirmation. | HUD capture and event diff |
| V11 · Finish the rifle surfaces | Use neutral turntable, reflected line and grazing close-up at reload. Reject detail that is painted into a silhouette. | Lit close-ups and editable mesh |
| V12 · Finish hands and gloves | Untextured glove contact sheet at finger extremes. Reject seam sliding, clipping and unchanging folds. | Contact sheet and rig source |
| V13 · Finish one remote character | Compare distant moving silhouettes on two backgrounds across LOD changes and team swaps. | Turntable and distance clips |
| V10 · Judge the complete shot | Replay the same event with sound muted, effects disabled and then all layers enabled. | Decision and timecoded notes |

## Match

Test a full layout in simple geometry.

| Task | Challenge | Original evidence |
|---|---|---|
| M01 · Sketch two route options | Swap sides and identify the first plausible contact on both routes. | Annotated overheads |
| M02 · Build the cheaper layout hypothesis | Run the graybox with production movement values. Reject routes supported only by editor flight. | Playable graybox and route IDs |
| M03 · Audit sightlines and travel | Check the longest and shortest sightlines while crouching and moving. | Route table and ray overlay |
| M04 · Score one objective | Split opposing entrants across the objective boundary on the same tick. | Objective timeline |
| M05 · Choose a respawn | Replay a spawn with one unsafe candidate and one obstructed escape. | Candidate scores and fallback replay |
| M06 · Complete two rounds | Compare late join, respawn and scoreboard after a round transition. | Round-transition log |
| M07 · Instrument match events | Reconstruct one disputed life from logs. Reject an unexplained missing event. | Event schema and reconstructed life |
| M08 · Exercise a full match under load | Run 20 active connections. Compare both overloaded and quiet locations using actual budgets. | Active-load report and traces |
| M09 · Observe a small human session | Hide the map author's route labels. Record mistaken turns and confused callouts. | Annotated 2v2 or 4v4 footage |
| M10 · Run a 10v10 graybox session | Swap teams in a human 10v10 test. Record the difference between side and skill effects. | Match notes, heatmaps and issue list |
| M11 · Retest the disputed route | Change one route variable. Repeat the disputed approach before accepting a repair. | Before and after evidence with approval |
| M12 · Present the match loop | Disable color cues, test small and large displays, and trigger a full lobby in long localized strings. | HUD states and join flow |

## Brick

Build an editable surface with a shared pattern.

| Task | Challenge | Original evidence |
|---|---|---|
| B01 · Choose a brick reference | A single frontal photo cannot establish relief. Require scale, profile and a second location. | Annotated sample |
| B02 · Make a repeating bond | A half brick changes width. Keep unrelated host records and verify end conditions. | Graph, seed and tile sheet |
| B03 · Sculpt the large height changes | Subtract a best-fit plane. Reject tilted flat faces and uniform deep mortar channels for the selected worn stock. | Height master and profile |
| B04 · Add small-scale relief | Hide base color, reverse key light and test sample phase. Reject fine noise masking flat form. | Detail layer and motion comparison |
| B05 · Derive the tangent normal | Use an asymmetric step and a known normal direction. Catch an inverted channel after import. | Normal output and lit turntable |
| B06 · Build clean base color | Rotate the light. Reject a directional shadow embedded in the pigment. | Flat color sheet |
| B07 · Build roughness variation | Move a reflected strip across a repaired area. Reject one gloss level or a copied grayscale albedo. | Roughness sheet and lit strip |
| B08 · Package the material | Omit one dependency. Confirm rebuild stops. Compare remeshed peaks and maximum error. | Editable source and output manifest |
| B09 · Import into the reference level | Compare the cooked asset with the master. Detect a dropped normal, wrong sampler or changed unit. | Import report |
| B10 · Check the long wall | Insert an identical repeated patch at the same bond phase. Find it under two lights and during a sprint. | Contact sheet, flyby and cost delta |
| B11 · Judge player visibility | Show and hide targets at three ranges. Reject a one-sided loss of contrast caused by the new detail. | Blind results with accept or rework decision |

## Kit

Protect game geometry as the scene gains detail.

| Task | Challenge | Original evidence |
|---|---|---|
| K01 · Define modular interfaces | Join the same socket to a straight unit, return and end. Reject a mirrored pivot error. | Kit drawing |
| K02 · Build a straight segment | Compare an extended run. Reject moving wear on unrelated surviving parts. | Mesh source and snap test |
| K03 · Build a corner return | Inspect both silhouettes and UV direction across a return in glancing light. | Corner test |
| K04 · Build a doorway | Check jamb and lintel from both directions. Compare capsule, camera, trim and shot tests. | Traversal and trace report |
| K05 · Fit surfaces across seams | A reflected stripe or joint continues across an incompatible corner. Measure contact and phase. | Assembled kit under rotating light |
| K06 · Dress one contested corner | Disable dressing and compare the contestable opening, collision and cue visibility. | Geometry diff and comparison clip |
| K07 · Light the encounter | Swap baked and dynamic light states. Test the darkest route and exposure transitions. | Paired route captures |
| K08 · Add a single landmark | Remove the landmark. Verify a callout improvement without changing available cover. | Callout test and wide angles |
| K09 · Mix movement and impacts | Cross material boundaries at speed. Confirm surface, step sound and impact stay synchronized. | Multiplayer listener recordings |

## Slice

Check the complete encounter and repeat it.

| Task | Challenge | Original evidence |
|---|---|---|
| S01 · Compare art and graybox | Compare the same player route before and after dressing. Review both directions and graphics tiers. | Aligned A/B evidence |
| S02 · Repeat full-load tests | Compare loaded server and rendered client timings independently. Reject a claim based on idle performance. | Trace bundle and change from baseline |
| S03 · Review the playable slice | Include a side swap, unfamiliar players and a deliberately disputed sightline. | Signed scorecard with failures and sample size |
| S04 · Reproduce on a clean machine | On a fresh checkout remove cached dependencies. Reproduce the same asset and event outcome. | Build manifest and replay comparison |
| S05 · Build a second encounter from the kit | A second author must adapt the kit without repainting or editing the core generator. | Reuse report and second playable area |
| S06 · Decide whether to expand | Reapply the rejection suite to the second encounter. Retain the last approved revision when reuse fails. | Decision record and ranked next experiments |

