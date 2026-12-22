> **Earlier edition, retained for research.** Paths, command examples and review rules refer to the original distribution. Use the root README and Physical-Surfaces-031.md for v2. All releases require the integrated planner.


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
