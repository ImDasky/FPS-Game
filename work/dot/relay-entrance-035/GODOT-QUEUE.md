# Godot pilot queue

**Current allocation: four art specialists, two game specialists.** See [current per-family map asset coverage](ASSET-COVERAGE.md) for jobs and ownership and [brick workflow](ART-PASS.md) for quality gates. Earlier six-lane job tables below are historical snapshots, not active assignments.

Godot 4 is the engine for private ImDasky/FPS-Game. The source of truth is this repository and its v7 plan; this is an execution overlay, not acceptance of any upstream gate. 4.8.stable.official.6b1d9928d is verified available in the current runner; exports and target hardware are unverified. Unreal artifacts are retained as historical evidence only.

Only root integrates, exclusively on `work/relay-entrance-035`. Main is read-only until Ben personally verifies the exact revision and explicitly approves it. Six distinct lanes use isolated files/worktrees and send root a completion or blocker message immediately. Include ID, revision/files, commands and verified results, control failures, limitations, and proposed next task. Root checks evidence, updates this queue, and dispatches the next eligible task without waiting for user reporting. Do not duplicate a live claim. The silent 20-minute coordinator is a backstop, not the only dispatch mechanism. User-facing updates are only the separate 45-minute status slot.

| Task | Owner | State | Output toward pilot |
|---|---|---|---|
| G01 | godot_plan | delivered; G12 assigned | Map v7 dependencies to Godot with evidence and acceptance intact. |
| G02 | godot_import | independently replayed; G11 assigned | Real Godot mesh import/reopen, dimensions and orientation; fail an intentional wrong scale. |
| G03 | godot_scene | graybox loads; final scene QA ongoing | Relay-derived graybox, approach and explicit collision, preserving the stock art and marking fixture limits. |
| G04 | godot_player | 15 checks passed; G13 assigned | Minimal Godot first-person controller; define capsule/eye and prove collision using the chosen fixture. |
| G05 | godot_boot | two loopback clients passed; G08 prep assigned | Loopback-only Godot headless authority and two real clients in a detached smoke. |
| G06 | godot_qa | route/import replay delivered; additional QA ongoing | Independent replay of engine evidence, compare controls and reject overclaims. |

## Next eligible work

- G11: verify matching Godot export templates and reopen native export if installed; preflight explicit blocker otherwise.
- G12: detached objective readiness/entry scene fixture tied to Relay markers; no claim of human F01 approval.
- G13: validate reset and per-player isolation; distinguish synthetic input from display/device testing.
- G08 prep: independent authority lifecycle seam while scene integration finishes; no claim of actual multiplayer mapping.

- G07 after G02+G03+G04: assemble and walk the Relay slice in Godot, using sightline/clearance results only as hypotheses. Verify both approaches, blocked control, spawn/reset and a readable objective; capture real player-height views. Distinguish fixture limits from player-scale or human approval.
- G08 after G05+G07: attach authority to the playable slice, verify two separate local clients, replicated presence and match start/end. Detached prereq work does not count as acceptance of locked v7 nodes.
- G09 after G08 and applicable v7 contracts: test admission up to 20 with an intentional 21st rejection; separately measure hardware, performance and reconnect when contracts are set. Admission alone is not a stable 20-player match.
- G10: obtain actual human route/readability and complete-match evidence, set target budgets, and make a reviewable pilot. Do not expand visual scope before the first playable slice; preserve the held Relay seam until concrete review evidence justifies revision.

The v7 dependency graph and human checks remain authoritative. When a lane is genuinely blocked, record the dependency and assign only work that advances a ready milestone. A compile, detached test or render is not a playable build or sign-off.

## Checkpoint: executable Relay source pilot

- G06/G15 independently replayed offline native walking and controls in the assembled entry scene. W/S tests use synthetic events, not a person or hardware; stock right side shows a real proxy collision and sideways deflection.
- G08-prep reproduced one authority and two passive local clients. Bodies spawned on authored markers, stayed grounded, and cleared in terminal state. No client steering or rendered clients yet; G16 is assigned for minimal server-owned movement with each client controlling only its body.
- G12 captures a provisional objective in two distinct local rounds in 237 ticks. A physical route blocker prevents access and fails the intended gates. Does not ship teams, a live multiplayer mode or human acceptance; G18 independent check assigned.
- G11 found no matching Linux debug/release export templates. Source execution passed; no exported executable. Do not claim F03 complete.
- G14/17 are preparing and independently checking a visual-only Relay facade transfer without changing graybox collision. G13 resets remain in work. No native Godot screenshot validated: display creation was blocked.

## Dot-owned dispatch · Dec 22 — one playable Relay round is the critical path

Dot selects, assigns, and closes every queue item. Agent suggestions are inputs, not authorization. Follow [AGENTS](../../../AGENTS.md), [parallel reservations](../../../docs/parallel.md), and the [Godot profile](../../godot/planner/GODOT-PLAN.md). Read-only review checkout and benchmark remain pinned. Formal planner replay: only F01 and F02 are ready, zero accepted. Prototype work below is bounded evidence toward those gates and future v7 jobs, not grounds to skip prerequisites.

| Priority / job | Owner → independent reviewer | Exclusive workspace and pinned inputs | Condition to stop or advance |
|---|---|---|---|
| 1 · G21 playable client presentation | godot_boot → godot_qa | `godot-boot/interactive`; prior G07/G08/G16 sources | Two real normal local clients, correct own eye/camera, visible other player, native input reaches only own body. Preserve actual capture or document display blocker. |
| 1 · G23 score in the same session | godot_plan → godot_qa | `godot-plan/g23`; G08 roster, G16 authority motion, reviewed G19 scorer | One host-owned score receipt agreed by both clients. Plant a corpus-preserving blocker/no-input control. Export one API consumed by G21; no second main. |
| 1 · G24 restart in the same session | godot_player → godot_qa | `godot-player-round`; G13 reset, G16 intent, prior G20 negative, G21/G23 boundary | Reset only the affected body; restart leaves no stale commands or score. Use actual receiving harness once APIs stable; if waiting, no standalone expansion. |
| 1 · G22 independent receiving proof | godot_qa → Dot | `godot-qa/g22`; authored Relay camera and pinned G21/G23/G24 drops | Default-launch source project: host, other client joins, both see and steer the correct avatar, legitimate objective end, both agree on result and reset. Separately identify physical-input, export and human limitations. |
| 2 · G14/G17 one art receiver | godot_scene + godot_import (different exporter/checker write roots) → Dot | `godot-scene-stock`, `godot-import/work/godot/visual-regression`; stock G03 collision and rebuilt Blender parent | Visual-only optional transfer, anchor/orientation and collision guard; native matched scene capture if possible. Hold if visual evidence absent, do not restart or clone maps. |
| 2 · F02 execution receipt | godot_import after G17 → godot_qa; Dot validates | Next reservation `godot-import/work/godot/f02-receipt`; G02/G11/G17 and exact Godot 4.8 environment | Assemble baseline/candidate/negative/receiving evidence and runner manifest, preserve missing Linux templates/GPU checks as explicit unknowns. Only submit or accept through the live planner contract. |
| 2 · F01 human route review | Dot → Ben | Actual receiving views and control after G21/G23 | Present one reviewable pilot brief and actual good/bad route; hold for human review. No simulated human signatures. |
| Later · F03/N01–N03/M06/M10/S06 | Dot assigns when prerequisites are satisfied | Same review branch; one receiving build before any extra maps | Matching export templates and clean client/headless-server launch → actual 20-client cap, separately performance and disconnect → human match → original repeatable production method. |

Rollback for new proposals: `740091b079202bd8ffc29f4eaf32ff37fbbe50f5`; do not discard the original playable source graybox or visual HOLD. Current evidence: G16 three native processes show distinct authority-owned movement and exact idle-peer separation; G19 frozen objective and G20 local reset independently pass with planted controls. These do **not** compose into a complete interactive match until G22 runs the actual receiving project. Dot alone writes the shared assembly and the official state. No allowed changes to main.

## Verified source receiver checkpoint

[Open the single Relay Godot receiver](../../godot/relay-receiver/README.md). Dot and G22 reran the same default project from two clean stages. Two independent clients used native scripted controls, separate camera/peer-model assignments, host-owned motion and a real 60-tick capture; both clients got the exact result, then reset poses, then an empty roster. A stale ordinary input from before reset was discarded. No next round starts. This is credible one-round source-engine execution, not graph acceptance or a packaged/human/20-player result. Both G23 and the exact composed receiver now have independent no-score controls. On the composed path the planted slab stopped the player at z=+1.700118 m; both clients observed neutral/0–0 and no reset. A normal departure cleared the roster without hanging. Dot separately replayed the same control.

Visual transfer: optional stock shell has indexed array bridge and an independent 52-mesh numerical import record; keep collision unchanged. No rendered pixel review from this runner. F02 packet submitted to Dot's inbox for independent review (no planner state altered). Remaining clean export blocked by missing matching templates.

G29 rematch source experiment is next in isolation, G30 owns epoch review and G22 independent receiver replay. F01 review packet is prepared but not signed; a human coupled visual control in the exact receiver is still needed. G26 added a held Blender comparison of one stock material transfer, not a Godot display or approved art. Work branch only.

## Verified two-round receiver

Daily critical path now uses the same default game with two consecutive local rounds. Dot and G22 verified opposite winners through native scripted movement, both exact score/reset receipts twice, fresh per-round body/scorer and discarded prior-round intent and result. Keep source-only/local/headless limitations and the original G25 one-round/blocked replay at the pinned baseline revision. G34 independently checks ordinary departure during intermission; not yet observed. G32 minimal matching-template export probe and G33 gameplay package are separate; no formal F02 acceptance state was assigned. G31 review switch is staged against the earlier 15-file G25 visual-review source; no real human verdict or rendered Godot proof. No new art rollout and no main changes.

## Intermission fix and first packaged execution proof

G34 found an ordinary intermission departure rightly canceled round 2 but misled the surviving client via stale HUD. G35 changes only the receiver's authoritative generation-scoped notice and its manifest. Independent native replay proves correct cancellation, valid score retained, no respawn, and unchanged normal two-round behavior. This source fix supersedes the G29 build pin. G32 verified the exact official Linux x86_64 template pair and real exported debug/release probes. G33's **previous G29 pin** verified normal release bootstrap with one authority/two clients and no diagnostic driver, while a separate diagnostic release export completed two rounds. Binaries/templates are not in Git. Current G35 exact-pin packaging passed the normal Linux boot and a separate two-round scripted release test. Graphical/human/20-player tests remain unverified. No official v7 approvals minted.

G37 exercised G35 ordinary peer departure inside the same approved Linux diagnostic package with no added driver or re-export. Compiled HUD transition agreed with the independent source-level Label readback; score preserved, no round 2, clean exit. This is not a graphical capture. G38 is assigned to godot_boot as bounded localhost-only **development support** for future N03/N05; no Relay build change, formal gate or performance claim. Independent reviewer will be assigned on receipt. Exact current source/export stays unchanged. Graphical first-person and actual human route approval remain blocked on a suitable display and reviewer, not on engine selection.

## Current six-lane handoff · Dec 22, 3:45 p.m. Pacific

This is a snapshot, not a promise that all six have work at once. Dot updates the queue, gives each specialist a non-overlapping task, and integrates only after independent evidence. The separate 45-minute report shows current work, verified results, and blockers for **all six**.

| Lane | Latest verified work / current scope | What it enables |
|---|---|---|
| Server / package · godot_boot | Exact Linux package departure passed (G37); completed G38; working on small G40 replacement-seat proof. | Lobby admission, team roster, and release-of-seat prerequisites for the 20-player target (N03–N05), not a match claim. |
| Independent QA · godot_qa | G39 passed using 22 native Godot processes, including both final contenders and lobby authority; waits for G40 before reviewing no-ghost replacement. | Independent positive and wrong-cap control; no overlap with producer's load. |
| Import / build · godot_import | G32 official templates and exported debug/release probe done; waiting for any package/import issue or suitable graphics runner. | F02/F03 evidence; not formal approval. |
| Objective / planning · godot_plan | G31 guided vs concealed same-objective control verified mechanically. Waiting for a rendered/human receiving session. | Human readability gate F01, no fake acceptance. |
| Player / round lifecycle · godot_player | G35 verified cancellation correction and unchanged normal rematch. Waiting for a reviewed seat-to-player handoff before expanding roster. | Exact current two-player release and future participant lifecycle. |
| Environment art · godot_scene | G26 one-panel transfer on hold, matched Blender evidence saved. Waiting for native graphical inspection before spreading it. | Relay close-range fidelity and F08 visual controls. |

Ordered next work: (1) native G40 released-seat and replacement proof → independent review, (2) design the accepted-seat-to-actor boundary before attaching larger lobbies to Relay, (3) actual graphical/human Relay review using the same receiver and the repo's failure controls, alongside formal F01/F02 evidence handling. Keep the current relay release at two players; a separate 20-seat lobby fixture is not a 20-player game. No new maps or experiments just to fill a lane.

### 3:51 p.m. Pacific · next integration pin

G40/G42 independently exercised ordinary live release and a new accepted peer in the vacated side; no timeout or same-account rejoin claim. G41/G43 independently replayed the detached spawn handoff (33 checks, two planted detector controls). Sorted numeric peer slots cannot be used as team: seat Team 1 gets the existing right marker, Team 2 gets the existing left marker. G44 is assigned to the Player lane: wire the same ledger and seat mapping through actual loopback readiness, authoritative actors, score and both HUDs in the existing two-player Relay receiver. Hold current default/package until native regressions and independent review are ready. No handoff replaces the later requirement for approved spawn options above two. At each 45-minute update show exactly what all six are currently doing, why a waiting lane is blocked, and the ordered next GitHub milestone.

G44/G45 now verified on the same live two-client default Godot receiver. Both normal Ready arrival orders produced the correct accepted team, authored spawn, presentation and score on both clients; independent departure and blocked-route controls passed. Root reproduced the clean 18-file pin. Shared source is promoted; exact Linux G46 packaging/replay is pending. Prior bytes remain recoverable at f26b6b9; no compatibility claim between different pins or formal gates. QA completed G45; Player completed G44; Server/Build are packaging current source; environment and hands-on route review remain held.

## Independent six-lane development pass

Dot assigned all six agents disjoint work from pinned inputs already available. Each can complete and test without waiting for another's current output; integration, formal evidence acceptance, rendered hands-on review and scaling are separate. These are current jobs, not six claims of production readiness.

| Lane / job | Exact work and expected result | Pinned basis / exclusive write scope |
|---|---|---|
| Server · G46 | Export and boot the exact current Linux receiver; run both native ordinary Ready orders in a separate scripted build. | G44/G45 manifest 4901f8f5…, verified G32 templates; isolated export folder, no production driver. |
| Plan · G47 | Executable checklist for the actual two-round vertical slice; reject a fake completion from stale or missing evidence. | Committed source/control receipts at d5328dd; `godot-plan/g47`. |
| Import · G48 | Native stock asset budget and planted transfer guard; isolate one measurable optimization without modifying any asset. | Stock G14/G17 overlay, checked Godot 4.8; `godot-import/g48`. |
| Art · G49 | 1K vs 2K matched bake/render budget for one exact panel, with native import and collision unchanged. | G26 chosen stock sample and same camera/lighting; `godot-scene-budget`. |
| Player · G50 | Detached native in-round respawn lifecycle using an abstract test-only unavailable event; retain team and all other player state. | Existing G44/G24 players, exactly two authored markers; `godot-player/g50`. |
| QA · G51 | Repeatability and logical physics-tick timing on at most two sequential real source test arms; independent planted receipt control. | Current d5328dd source; `godot-qa/g51`; not a hardware/network performance claim. |

Dot reviews one coherent branch; never substitute unrelated busywork. One lane can finish its task even if another finds a defect. No push or merge to main without Ben verifying and approving the revision.

G46 verified the exact G44 Linux export. Normal release started the default map with one local authority and two correctly assigned client cameras, no test driver. A separate scripted release completed both normal Ready-order arms through two rounds (correct accepted-team mapping even when sorted numeric slots flip), paired score/checkpoint receipts, and no terminal lobby. No Godot gameplay pixels or human results. G47's root-replayed `slice-checklist` tells tested two-player scope from untested game and rejects 14 false passes. Server has independent G53 headless readiness from known G44 package; Plan has independent G52 provisional match-result policy from the recorded stable round events. The other four G48/49/50/51 jobs run from their already available scoped inputs. Official gates are unchanged.

## Live dispatch · 2026-12-23 01:22 UTC

| Lane | Current independent work | Evidence carried forward and next gate |
|---|---|---|
| Windows/doors | **G114**, a distinct existing service-portal side-frame member; retain the upper head, window, aperture and stock collision. | G100 folded steel head passed matched standing-height Blender and 332-triangle Godot headless import. Standalone only. G114 first proves stock visibility and bearing or selects another existing opening member; Dot reviews. |
| Ground | **G107**, one existing transverse drain-step joint, with unchanged tread and through-gap. | V1 held: opposite clay key showed 12.92% against the 15% preset check. One geometry-only revision, same views and protected controls. G102 terminal return passed the standalone fit and native import; not installed. |
| Interior industrial props | **G109**, existing waveform monitor enclosure, preserving its screen, trace and desk. | Matched Blender eye-height and side-clay views show real folded edges and six open slots against flush control. Remaining visual controls and portable Godot check underway. G97 downfeed remains a separate portable assembly. |
| Exterior architecture | **G113**, independent rear/flank wall-joint scout away from the roof host. | G103 cast concrete corner cleared matched Blender and portable Godot tests. G79 and G103 stock demos both replace the same roof host; do not stack those full replacements. |
| Server/receiving | **G111**, native receiving-map readback for original cabinet and eave anchors, no installation. | G106/G108 found the original ground detail buried by the playable graybox surface. Keep these assets source-only until a reviewed receiver exists. G104 is a separate opt-in headless window review, not a graphical pass. |
| Player systems | **G112**, owner HUD label bounds, focus and camera at three viewport sizes; normal vs long status. | G110 proved owner-only health/status, adversarial controls for old state, and reset across two local headless rounds. Both candidates are detached and default-off; no rendered HUD or gameplay release. |

Work is isolated on pinned stock or source, with Dot as integrator/reviewer. No binary files, player routes, default game scenes, planner acceptance records, or main changes in this dispatch record. Next shared gate stays a graphical Godot review of one opt-in playable Relay slice with original route and collision preserved; settle receiver gaps before claiming any art is installed.

## Live dispatch · 2026-12-23 01:42 UTC

| Lane | Latest scoped assignment | Verified progress or hold |
|---|---|---|
| Windows/doors | **G122**, left exterior upper zinc window flashing, `05 / Tie-hole concrete.006` / `Facade_009`. | Through-depth occupancy preflight clear. **G114 held**: the inset exposes a hidden underside of the adjacent stock cast panel only 11 mm behind. Restore stock, keep G100 standalone. |
| Ground | **G120**, scout a genuinely different original stone/soil ground transition beyond the Drain Steps footprints. | **G115** reusable three-stone course and fitted bed passed standing eye, clay, grazing and native import with unchanged tread. Broad shoulder failed stock exposure; **G107** reverse contrast held at 13.95% vs 15%, no release. |
| Interior props | **G121**, bearing bonnet for the original east Signal Room utility handwheel; retain wheel, riser, controls and route. | **G109** standalone monitor shroud passed eye and reverse clay plus six native vent checks and four exact feet. Original waveform and workstation unchanged, finish baked. |
| Exterior architecture | **G125**, separate existing west cast foundation plinth, original rear plate and all roof parts excluded. | **G113** West Rear Wall Lap standalone (1,124 visual tris, zero physics/nav), actual seated rails cleared paired clay/finish and wrong-fit check. Source-only until reviewed. |
| Server | **G123**, compare real fresh local peer before initial Ready vs after a scored owner departs on G68 and diagnostic sibling. | **G116** current package enforces 2, detached four clients on the real Relay map proved ownership, movement and fresh rejoin only. **G118** starts held: all 48 initial opposed sight rays open; both approaches still share one portal. Don't promote a 2v2 mode or offsets. |
| Player systems | **G124**, probe focus/input recovery in existing G63, only fix proved stale-motion issue. | **G117/G119** detached action prompts and width-only wrapping passed two actual local rounds at three native logical viewports, including genuine stale result and camera/focus guard. Baseline has no separate timer or health widget; none added. |

Next shared gate stays a graphical Godot review of the existing opt-in slice, with shared collision/route invariants and unchanged default. G111: source cabinet has no receiving bay in the current map; rear eave stock visual host exists as a continuous, uncut mesh that cannot take the kit as an overlay. No art installation, 2v2 release, formal v7 approvals, or main changes.

## Live dispatch · 2026-12-23 02:22 UTC

| Lane | Scope and next check | Completed or held |
|---|---|---|
| Windows/doors | **G142**: check separability of the left window hood, from exact G122 and stock G14, no swap. | G136 proved an exact reversible opt-in swap of the **different** steel portal head, preserving 51 siblings and native cast results. G130 no side door, so stop inventing door variants. |
| Ground | **G139**: prove whether stock Fell/Drain Steps support exists in the playable receiver for G115, no force-fit. | The G120 slate socket and G129 packed terminus passed single-host editable and native tests. Initial G139 check places the recorded west fit beyond the graybox floor. |
| Interior props | **G133**: existing analog panel meter and seated rim/flange, original scale/needle retained; matched finish and clean import pending. | The G121 bearing bonnet proved real depth in clay but remains held under dark stock lighting. Its corrected source archive opens natively without importing its editable master accidentally. |
| Exterior architecture | **G137**: exact reversible G113 west wall face transfer prep, original backing kept, not combined with other stock replacements. | G125 west concrete plinth standalone passed after removing the striping caught by raked clay; 1,910 visual tris, zero physics/navigation. |
| Server | **G141**: reproduce explicit local opt-in launch for a later graphical review, no graphics claim. | G135 headless stock and single-window opt-in on exact G126 both completed two rounds, identical collision/markers and scores; separate canceled round produced correct closed-match notice. The older G104 gate still refuses this newer source. |
| Player | **G140**: short F01 human observation delta, checked against exact standalone G134. | G134/G138 passed native two-round prompts and closure plus 1280×720 and 1920×1080 live-resize checks; Dot replayed the 960×540 and terminal sections. [Review patch](../../godot/relay-gameplay-review/README.md) has source plus manifest, available off the default. |

Next: confirm actual visual receiver gaps, review one opt-in Godot slice on a suitable desktop, and record F01 human observation separately. No default art adoption, release change, main write, or planner approval.

## Live dispatch · 2026-12-23 02:42 UTC

| Lane | Work state | Next qualified gate |
|---|---|---|
| Windows/doors | **Complete, waiting on graphical review.** G149 confirms G84 jamb and G136 steel head are separate exact slots; guard rays never cross. | Two dedicated standings views. One shared view is not sharp enough for both, and each existing fitter assumes untouched stock, so no combined install. |
| Ground | **Held.** G139 original bearing course begins 3.058 m beyond the playable floor. G143's local proof has unsupported cheek beyond its cut terrain; G147 bake passes color/roughness but misses the normal gate. G154 ruled out ordinary tangent-axis mistakes. | Do not repeat bakes or force a fit. Need a supported original ground receiver and a faithful finish. |
| Interior props | **G148 active**, existing east workbench rail with four measured post mounts. | G133 panel meter passes source and standalone Godot. G148 has matched standing-light form and real 11.26 mm recess; fresh transfer and a visible wrong-fit control pending. |
| Exterior architecture | **G155 active**, joint exact-split study on one stock roof, no new styling. | G137 one-face wall fit reversible. G125 plinth blocked by concealed protected upright; separate G151 roof footprints are 2.23 m apart but share seven source triangle indices, so no stacking whole-host kits or independent masks. |
| Server | **Complete, waiting on graphical review.** G152 verified documented source-only local launch and exact stages. | Use a permitted graphics-capable desktop. Existing helper is Linux x86-64, not a Windows validation. G146 startup receipts and ~1.54 MB added staged footprint are headless sampling, not performance/GPU proof. |
| Player | **G156 active**, bounded ordinary simultaneous-quit replay on exact base and narrow G153 candidate. | G150 optional window on G134 passed ordered local round; stock G134 without art reproduced the closing-channel warning. G153 keeps true survivor/terminal behavior but ordinary retries did not hit the exact original timing. G144 matched guided/concealed F01 fixture staged; human field stays blank. |

The actual graphical and human gate is not satisfied by a native headless test. Both seats remain local, and neither this evidence nor the previous four-client diagnostic authorizes expanded capacity. Default source, release, and main stay unchanged.

## Live dispatch · 2026-12-23 03:02 UTC

All six independent lanes are parked at measured gates; do not wake back up just to make another pass on the same known blocker.

- **Windows/doors:** G149 ready for two separate matched graphite jamb and steel head views in graphical Godot; no common close view and no combined fitter accepted.
- **Ground:** G139/G143/G154 held. Original support begins beyond the playable floor, the extracted excerpt leaves unsupported ground, and the baked source bump remains outside tolerance. Preserve exact source.
- **Interior props:** G148 workbench rail closes as standalone (matched standing finish and physical contact, native PBR no collision). G157 found no real panel/post hosts inside either playable receiver. A05 could seat on a second original stock cabinet, but direct overlay would duplicate 17 existing pieces. No fake mount.
- **Exterior architecture:** G155 holds the combined roof stage. Though shape/area fit at both cutouts, native packed normals shifted remote stock bevels by 0.54° and 0.27° on separate cold checks. Preserve the original finish and two individual kits. G137 west-wall fit remains a separate detached proof.
- **Server:** G152 launch notes ready. Actual match still two local clients; graphics requires an authorized suitable desktop. F01 and rendered quality remain unverified.
- **Player:** G156 verified the exact same-frame close failure in the old source and its absence under the candidate guard. G158 separately verified one scored opt-in window round and the ordinary live survivor/newcomer sequence. [Unapplied review patches](../../godot/relay-gameplay-review/README.md) pin the candidate/source. No release and no default changes.

A separate source-only desktop handoff has exact verified stock (19 files) and optional window (28 files), checksum `2c87c010131eda151ef415ba351fb953b7f279e8374d8909cf83dee3c433b90d`. This branch stores evidence and unapplied patches, not binaries/assets from that private package. The 20-minute worker dispatch check pauses on these real blockers; separate status cadence remains. Next work is matched player-eye Godot captures on a graphics-capable desktop, then a real blinded F01 review before any adoption or expansion. Main remains closed to writes.

## Live dispatch · 2026-12-23 03:29 UTC · Ben resumed all six

The desktop and formal human review are gated, not the entire project. Keep handing off independent ready work as it finishes. Keep the quiet coordinator separate from user status; do not stop it for an individual temporary block.

| Lane | New independent scope (no shared write or runtime install) | Pass/hold decision |
|---|---|---|
| Windows/doors | G159, clean high-sample matched Blender evidence for the service portal head. | Pinned same first-person camera, geometry, lighting, material; compare stock/formed without treating denoise as detail or the result as Godot. |
| Ground | G160, separate original reusable precast trench grate with visible ribs and true bearing/voids. | Referenced metric footprint and named standalone demonstration host; seated/wrong, matched clay/graze/finish and clean native import. Not a workaround to install held Fell geometry. |
| Interior props | G161, original industrial task light with physical diffuser/housing and fitted mount. | Standing-room visibility, measured/authored scale and honest source, stock/fitted/wrong and true depth. Readable finish in Blender and clean standalone Godot import. |
| Exterior architecture | G162, original exterior corner expansion-joint assembly on its own pinned demonstration host. | Actual supported depth, distinct macro from eye height, preserved material intent and credible mounting; no roof or plinth workaround. |
| Server/delivery | G163, platform-neutral source-stage validation and plan helper for exact published review stages. | Safe argv/local loopback, exact source/editor checks, known Linux output, precise Windows limit. No launch, release, network exposure, binary or installer. |
| Player systems | G164, optional local look sensitivity on pinned controller. | Verify neutral default, bounded values/fallback and independent native view/input; no network, controls default or rules edits. |

These are six distinct tasks. Dot reassigns upon completion; waits at actual blockers only. Previously held receivers and the desktop visual/human gate are unchanged. Review branch and isolated scratch only; no main or default promotion.

## Live dispatch · 2026-12-23 03:42 UTC

| Lane | Current independent task | Last verified result |
|---|---|---|
| Windows/doors | G159, full matched high-sample G100 comparison. | Exact 14-sample baseline reproduced pixel-for-pixel, 96-sample matched pair pending. No relight or in-game claim. |
| Ground | G167, separate reference-scaled inspection cover and bearing ring, no in-map placement. | G160 original 38-slot trench grate standalone passed 190 native openings, 52 cover-seat and 20 ring-seat checks. Editable support, no collision/navigation, authentic matched Blender aperture/physical depth. |
| Interior props | G161, industrial task-light mount, enclosure and guard on independent construction bay. | Pinned original front-east fixture and 1.314 m hanger spacing. Existing Relay room render was too dark to grade mount, so use explicitly detached identical lighting for true/wrong members. |
| Exterior architecture | G162, original precast outside corner expansion joint, portable tangent-exact derivative. | Native matched 900×620 Blender renders show formed cast shoulders and recessed seal at standing height; initial too-uniform version and tangent-warning GLB retained as rejected controls. No live mount. |
| Server/delivery | G168, distinct existing screened four-spawn regions beyond failed near-start trial, source-only review without raising cap or modifying routes. | G163 exact plan-only stock/window verification now models Windows official binary identity (runtime not tested). G165 reader proves same logged eye/seat in past runs; actual screenshot moment and viewport still require manual matching. |
| Player | G169, compose finished detached G164/G166 on exact G153 if no conflicts. | G164 per-client optional sensitivity and G166 physical arrow equivalence independently verified on local native clients; neither is released. Defaults/rules unchanged. |

Six roles active, no shared writes or default art/code promotion. Graphical and human review stays a separate held gate, not a reason to pause the team.

## Live dispatch · 2026-12-23 04:02 UTC

| Lane | Current independent work | Last proved, not a release |
|---|---|---|
| Windows/doors | **G170:** front-left fixed pane `Facade_012` original versus portability controls. | G159 matched same 1.55 m/34 mm lighting, geometry and camera at 96 raw vs prior 14 samples. Visible grain reduces without denoising. Native headless confirms unchanged glass aperture; G170 material take remains held while testing opposite finish controls. |
| Ground | **G178:** original precast tactile inset in an authored independent support. | G167 round cap has 30 real lugs and two 17.4 mm blind pockets, 192 native taper/144 collar contacts, wrong lift rejected. G160 38-slot grate standalone also verified. No existing map or compliance claim. |
| Interior industrial props | **G175:** original industrial maintenance trolley with real fork/wheel contacts, independent floor demo. | G161 task pendant kit: 55 part editable source, mounted clips/thick opal, 24 mm false separation, and fresh Godot PBR/emission preview. No Relay light/install. |
| Exterior architecture | **G172:** exterior boxed service louver, matched void and false-rear-plate visual gate underway. | G162 six-part concrete corner and recessed seal passed player-height/clay, genuine seats/raw Godot geometry and separated wrong mount. Standalone. |
| Server / multiplayer | **G180:** try an ordinary walked contest and award on the exact detached dual-entry test cell. | G168 true Relay has two screened strips but only one throat; do not increase cap. G171 synthetic dual-entry fixes that layout condition, G174 gets four independent native local owners, G177 issues one identical award to all four after authority-only placed occupancy plus idle/contested controls. No walked four-player round or real-map support yet. |
| Player systems | **G179:** bounded optional standard gamepad path on exact stock, no device claim. | G169 arrow/WASD and local sensitivity work together; G173 optional Esc-release inline adjustment passes native focus, and G176 explicit isolated test profile restores a setting after restart without peer preference writes. No default/package promotion. |

Next: finish standalone asset receipts and the walked synthetic objective; preserve 2-seat default, desktop/human graphics gate, and exact unapproved planner branch. Do not claim local prototype 2v2 is the shipped map or a four-human match.

## Live dispatch · 2026-12-23 04:22 UTC

- **Windows/doors G184:** original industrial personnel door on an authored frame bay. 45 mm true rim, 23 mm recess and clear rough-opening datum. First 72-sample standing view exists; opposed clay and cold native transfer pending. G170 exact existing glass holds; changing roughness alone could not reproduce original tinted-through response.
- **Ground G187:** original clipped herringbone repair module on isolated bedding, after verified G178 tactile inset. First grazing views show real joints; three full prototypes shared across ten units, cold Godot counts pending. Source-only, no existing route or accessibility certification.
- **Interior props G186:** separate 8 m trolley LOD; native Blender exported-mesh pair first comparison shows 99.72% silhouette agreement and 20,656→9,752 triangles. Close wrong-LOD and actual cold import still required, no runtime toggling.
- **Exterior architecture G190:** measured exact east armored-wing .005/.006 native seats with original stock actually visible at 1.55 m. Building one folded shoe; separate from the held stock vent retrofit and roof. G172 verified as standalone; G182 found none of the existing candidate openings can seat it.
- **Server G193:** detached actual Relay collider A-only experiment for two separately screened paired approaches, no official scene or cap change. G180 proved ordinary movement, 2+2 contest, exit and one award to four local clients in the **separate synthetic cell**. G188 proves four original targets, fresh epoch, stale input rejection and terminal receipts only in that synthetic test. G191 documents production two-seat assumptions and required layout approval; current Relay stays two seats.
- **Player G192:** detached stock controller slope and landing check. G189 confirmed tested 60 mm square rise and same-height 1:4 ramp pass with unchanged walking ticks; tested 120/300 mm faces blocked. G185 optional local pad-only adjustment verified on synthetic events, not device or release. No controller/default caps changed.

Next: finish six live independent tasks, verify same-stock visual evidence, and test real-layout fairness only in a detached fork. Formal approval, graphical quality, and person-run gameplay remain open.

## Live dispatch · 2026-12-23 04:42 UTC

- **Windows/doors G195:** original metric double-pane observation window, 5/14/5 mm physical assembly, captive perimeter guides and functioning visual weep apertures. Actual clean standing Blender frame exists; opposed proof and opaque transfer pending. G184 steel personnel door is independently reusable and cold-imported; detached authored bay only.
- **Ground G196:** original flush layered asphalt repair. Kept rejected wide-angle visibility. Closer opposite physical views pending, no changes to light/grade. Native targeted grit proof resolved and actual shared lossless normal reduces duplicate texture resources. G187 completed independently: actual clipped herringbone and native joint seating.
- **Interior props G194:** original mounted washdown reel, formed holder and verified wound/slack hose geometry. Actual stand/reverse finish still pending. G186 accepts separate 8 m cart candidate with 52.79% fewer triangles at that tested view; close wrong-substitute visibly facets the rim, so preserve near G175 master.
- **Exterior architecture G190:** exact Relay armored-wing folded structural shoe, measured two original seat planes and wrong +6 mm float. Native data portable; replacement standing view and final visual gate in flight because original frame was foliage-heavy. Stock scene and foliage retained.
- **Server G205:** prepare detached review patch/manifest and ordinary no-disconnect regression for completed G203. G201 reproduced a misleading fresh-client HUD after an owner left with 24/60 unscored hold ticks. G203 fixed that using the existing match-ended notice while preserving survivor 0:0, no score/reset/restart, mismatch rejection and normal waiting. Different G200 route experiment passed fixed mirrored/late conditions while deliberately disallowing hurried teammate lane crossover; not a design decision, no art or production merge.
- **Player G204:** opt-in assigned pad disconnect and honest keyboard fallback while preserving local focus and peer. G199 completed one ordinary local round driven solely by synthetic pad events on one owner, exact 60 grounded ticks and two score/checkpoint receipts; G202 fixes only applicable onboarding copy. No hardware or rendered usability claim.

Current work all detached; next check release candidate comparison, physical art/readiness, and real Godot graphical review separately. Subject to approved stock route and default two-client limits. Main unchanged.

## Live dispatch · 2026-12-23 05:02 UTC

- **Windows/doors G220:** separate original upper entrance transom with dimensional lintel/frame; no claim of glass parity. G209 closed sectional bay verified in a detached authored 3.440×3.180 m host (six physically formed sections, native PBR exact). G195 observation-window kit retains the original 28-part editable master but permits only opaque frame export; full glass diagnostic failed material parity.
- **Ground G207:** weathered boardwalk measured 72+54 supports and a gradual authored earth transition, native repeat resources passed. Reverse clay 5.69% then 7.96% remains below preregistered 10%; keep HOLD and do not release a ready kit. Next independent ground task after source/evidence receipt.
- **Interior props G218:** separate original empty storage rack with formed upright, physically seated shelf and mounting evidence. G194 washdown reel kit cold-imported, exact wall seats and distinct wound radii; prior hose crossing/UV errors corrected and preserved as rejects. No live Relay claim.
- **Exterior architecture G213:** original brick-to-cast-stone return in an authored bay. Exact source survey showed exposed stock clues are the protected metal portal, not a separate masonry host. G190 portable 542-triangle folded rail shoe passed its original stock pose and float/seat checks separately; not installed.
- **Server G221:** plan-only current 23/32-file stock/opt-in review launch and exact guard. G206 added truthful late visitor match-ended message after both completed scores; G210 normal authority quit needs no change. G212 before-both-receipts race remained unachieved, held. G216 mechanically merges G206/G211 and passed default-muted real local round. G219 new exact optional window stage kept 23 shapes/six markers, 18 route probes, same scores and ownership, and only nine extra files. No new default or release.
- **Player G217:** actual stock diagonal/release/turn doorway constraint; no speculative controller features. G215 opt-in contested explanation passed live two-client native paused/resumed hold; G214 no live numeric progress because threshold/tick updates not transmitted. G211 optional input and local cue composition passed one real local round separately from G216.

Next: close native asset and source readiness, keep desktop visual/human gate explicit and independent. No approved four-player game, renderer parity, capacity change, or main merge.

## Live dispatch · 2026-12-23 05:22 UTC

- **Windows/doors G230:** physically open architectural privacy-screen lattice, all 247 cells native preflight open, same flat painted control rejects; distance/phase/readback pending. G220 upper transom frame verified, optical pane importer held.
- **Ground G233:** one bounded rock-fracture/arris correction to G222 held mineral-strip prototype. Native density/seat gates passed but repeated tapered crowns and planar fan caps looked artificial. Pinned original, no new density/light/material or terrain. 
- **Interior props G229:** original inert industrial safety-equipment visual and bracket, detached. G218 storage rack, 9,600 native triangles with 72 openings and seated supports, cold import passed.
- **Exterior G236:** exact detached western A2 aperture readiness, only if original host and protected neighboring geometry can be isolated. G226 separate segmental brick arch verified, real radial bricks, mortar and deep jamb, no live map change. Do not touch eastern aperture or original protected stock.
- **Server G235:** native fail-closed A2 visual-layout gate from pinned G200/G228. G224 synthetic six-owner (3+3) bounded admission passed, no actual match, no explicit seventh-owner full message. G228 measured original west/east cut regions contain 1,585/1,652 stock render triangles and old StartCenter lies inside proposed median. No live approval or capacity raise.
- **Player G234:** host-only grounded presentation-state proof; G232 held feet-only animation inference (checkpoint moved a remote body 12.52 m without walking). G225 local FOV and G231 static team-band legend remain detached, actual readability/human graphics open.

New coherent source-only stock 23/optional 32 pair checksum `08df2702e8fb68dbc10b20a8fc7c58a925f04c2f053a9ae8e1be71d947307f2b`: freshly extracted exact sources and both launch plans independently verified. See [unapplied review patch](../../godot/relay-gameplay-review/README.md). Neither this nor any asset kit is a release. Main is unchanged.

## Live dispatch · 2026-12-23 14:45 UTC · preview limit recovery

All six interrupted shortly after the prior status due to a platform preview limit; no overnight work or status deliveries were verified. Limit reset and six saved tasks resumed using the normal environment workflow. Scope differs per worker: read-only ones must not write or circumvent it.

- Windows G230: 14 existing corrected Blender frames/hash verified, seven matched comparisons and static far phase test pass. Native import/ZIP remain pending on writable scope. Read-only acceptance check G247.
- Ground G238: existing 13 views and cold native geometry/PBR pass; forward depth 115/170 failed fixed gate, explicit HOLD, no package. Read-only next-family reference G246.
- Interior G242 overhead duct and architecture G241 divider: verify existing preserved source/checks before any missing work. G241 resumed on its explicitly scoped normal permissions.
- Server G243: existing two source drafts inspected read-only; missing four-seat real score receipts remain an explicit hold, not fabricated. G245 reviews exact future dependency as read-only while native execution is gated.
- Player G244: current camera-clearance native evidence not yet saved; resume only missing work on explicit allowed permissions.

The restart status was delivered once; no old screenshots or new overnight claim. Keep two-seat default and exact main unchanged.

## Live dispatch · 2026-12-23 15:02 UTC

- **Windows:** G230 Blender phase/physical review complete (14 frozen views), G247 import checklist prepared; native export/ZIP blocked in worker read-only scope.
- **Ground:** G238 depth visibility HOLD (115/170); G246 selected an original clinker outcrop with larger authored silhouette for the next writable task. No new build.
- **Interior:** G242 existing duct geometry and six renders recovered, metallic gate 28 vs >32; G248 matched source palette and atlas exactly, one proposed authored material correction staged in prose only. Read-only.
- **Exterior:** G241 detached screen completed with exact cold import after fixing false-hole overlapping faces. G250 distinct median end active in its normal explicitly approved isolated scope. No live A2 placement.
- **Server:** G243 drafts only (no native replay, current read-only scope); G245 names real frozen-owner score ACK requirement. No four-seat game promotion.
- **Player:** G244 and G249 native camera scope complete; G251 provisional collider path knee clearance passed at measured eyes. G252 disposable versioned presentation-state fixture active, no production wire.

Current effective scopes: exterior/player active native work; four lanes prepared read-only and held until normal workspace permission allows writes. No duplicate runs or alternate paths. Quiet work check stays enabled under Ben's instruction. See [current reusable-asset catalog](REUSABLE-ASSET-CATALOG.md). Main remains unchanged.

## PAUSED · 2026-12-23 15:21 UTC

Ben explicitly asked to **save everything and pause for now**. Stop the work coordinator and 45-minute reports; no new tasks, tests, renders, installs, capacity changes, or main writes until Ben explicitly resumes.

- Windows G230: all 14 corrected native Blender frames/gates verified (G247 checklist), Godot import and ZIP incomplete; worker write scope held.
- Ground G238: effective forward depth 115/170 held. Preserve exact source and 13 native frames; G246 later independent original outcrop design ready but unbuilt.
- Interior G242: editable duct + six verified frames + 5,424-triangle GLB saved; authored metallic gate failed 28 vs >32. G248 read-only diagnosis, one scoped material change proposed, not implemented.
- Architecture G241/G250/G253: exact completed standalone kits and matched previews privately retained. G257 unfinished authored guardrail script + map textures only; no Blender scene, GLB, render or native test. Pause before any further fabrication.
- Server G243 draft/receipt migration held; G245 explains exact frozen-owner acknowledgement dependency. No extra owner or map capacity changes.
- Player G255 exact 23/32-file detached stock/window stage and one ordinary scored round; G256 source-only plan-only launch matrix verified; G258 pose stream interpolation HOLD (missing authoritative time/epoch/reset on accepted feed). Preserve all test-only presentation prototypes separately, never merge production automatically.

Current official Relay default remains two local clients, no AAA or graphics/human signoff, and A2 layout/real visual receiving changes not approved. Main pinned `be942a2dde57232413cd92770fc3d3f1032d11c0`; review branch only. See [resume checkpoint](PAUSED-CHECKPOINT.md) and [asset catalog](REUSABLE-ASSET-CATALOG.md).
