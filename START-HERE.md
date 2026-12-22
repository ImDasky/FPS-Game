# DOT · FPS Game

> **Review branch continuation:** Ben selected Godot 4, replacing the historical Unreal proposal below. Use [Dot's active queue](work/dot/relay-entrance-035/GODOT-QUEUE.md) and [Godot v7 profile](work/godot/planner/GODOT-PLAN.md). The original 03.5 art HOLD and approval requirements remain. Keep main unchanged until Ben personally verifies and approves the exact revision.

**Resume at 03.5 on HOLD. Begin with [Relay 05 at first-person distance](Range/Review.html), [the fitted piece](Range/contact/Relay.blend) and [the production record](Range/README.md).** Ben flagged that the ten-site inventory still falls short of the brick. Keep the original modern infantry FPS brief, the 20-player maximum and the BF6/COD quality references attached to each task. Prioritise physical detail and legibility in play. The [150 draft collections](Range/Range-Library.zip) and [ten setting studies](Range/Environments.blend) are exploratory. They have no approval standing.

**Prior 03.5 checkpoint, Freight A, Forge revision.** Open the [Forge review](Workshop/Review.html), [depot](Workshop/Freight-A-Forge.blend), [60-asset library](Workshop/Industrial-Library.zip) and [ten industrial assembly studies](Workshop/Assembly-Studies.blend). See the [build and review notes](Workshop/README.md). The [Mill parent](Refinement/Review.html) and [earlier forecourt trial](Forecourt/Review.html) are preserved.

## What Ben wants

Build an original, high-fidelity first-person shooter for **no more than 20 players**. First build a repeatable production system that DOT can orchestrate across six specialist roles. Start with the assets needed to manufacture other assets. Work in small, testable operations with an input, a physical constraint, a deliverable, a failure case and a downstream use. Build demonstrations and compare them visually. The eventual orchestration prompt comes after the production method is proven.

The PC, Unreal Engine 5 C++, dedicated server, 10-per-side infantry objective and one-rifle pilot are working assumptions. The offline studies do not demonstrate a playable match. The hard player limit is 20. Keep player dimensions, target hardware, budget and approval decisions open until confirmed.

## How we reached this review

The [production branch](Continuity/Production-branch.md) includes the original request and the 18 turns through v7. The [parent chat](Continuity/Production-parent.md) overlaps through 03.2 and includes the early backup discussion. Treat old sandbox links and citation markers as historical references. Use the [54-file local index](Continuity/Files.md) to open the actual artifacts. The [earlier project memory](History/Early/Context/PROJECT-MEMORY.md) explains design choices through 03.2. Its counts and proposed next chapter are historical.

1. **01–03** covered reference acquisition, primitive manufacture and procedural tools. Keep provenance, scale, repeatability and evidence with each part.
2. **03.1–03.4** covered physical form, materials, environmental history and assembly. The brick improved when depth, chip profiles, occlusion and placement varied physically. Use clay, grazing angles and matched lighting to distinguish geometry from shading. Preserve causal wear and damage across adjoining pieces.
3. **03.5** introduced the modular depot and [two layouts](History/Layouts). Ben flagged the gap between the brick and everything else. The [detail workshop](History/Depot-Detail-Workshop/Depot-Detail-Lab.html) improved selected assemblies, but left four frame pieces untouched. The [window rebuild](History/DOT-Window-Workshop/Depot-Part-Review.html) led to named part accounting. Every family needs its own review. Explain retained parts and account for replacements and removals.
4. **v7** integrated 20 family checks into the [planner](DOT-FPS-Production-v7/README.md). The saved review covers 7,529 objects and 16 comparisons. The measured straight strips are 1,083.5 mm in freight and 722.5 mm in service. A centered path can still hit cargo. These are conservative Blender bounds, not approved player clearance.
5. **This session** restored the distributions and created a separate water-contact trial. No original scene, approval record or planner graph was changed. The isolated [ground study](Forecourt/Freight-A-Forecourt.blend) uses a surrogate reflection stage. Use the full depot for visual decisions.

## Where to continue

- Start with one named receiving surface, failure case and player view. Use the [original DOT policy](DOT-FPS-Production-v7/pilot.json) and live graph before dispatch. Preserve source provenance, permissions, scale, dimensions, held-out reference and an independently reviewed counterexample. The six specialist lanes take small, versioned operations. Preserve the review and rollback records. Avoid scaling a weak prototype into a library.
- Repeat reference → physical primitive → tool → neutral form under reversed and grazing light → material response → environmental history → mating edges and fasteners → placement with real sightlines → cooked receiver → playtest. Keep the same geometry, camera and light for each controlled comparison except for the variable under test. Human judgement remains required. The [Relay notes](Range/README.md) list the evidence retained per step. Real material references, independent review, player shape and performance are open.
- Relay is a separate installation with three measured relief patches, a new screen and a planted verge. [Reopened placement checks](Range/contact/proof.json) include the known failed central position. The next weak parts at this location are the plain wall beside the control box, window return, rear counter and shrubs. Validate a single junction against the control before revising the matching family. Preserve the original 05 setting as the baseline. Do not mistake mirroring the screen for a second map.

- Ben wants a reusable resource base for at least ten distinct AAA maps. Forge exercises 60 collection assets across ten industrial settings. Use [the manifest](Workshop/Modules.csv) and [Forge ledger](Workshop/Ledger.csv). Review close-range materials and joins against the reference brick, then validate playable layout diversity and runtime costs. The studies are environment tests only. The 20-player cap remains in force.
- Review the 25 matched views and four camera or lighting checks in [Mill](Refinement/Review.html). The [ledger](Refinement/Parts.csv) covers the parent and candidate across all 20 families. Layout A now has a transfer yard, rebuilt cases and service details, deeper upper glazing, roof equipment and selected additional ground detail. The brick control remains intact.
- Keep the [original v7 procedure](DOT-FPS-Production-v7/remediation/README.md) attached to its own scene. The [new measurements](Refinement/records/audit.txt) check the Mill revision against the forecourt parent. Review the remaining visual limits and runtime cost in [the notes](Refinement/README.md). Verify layout B separately.
- **03.6** is the proposed geometry, detail preservation and runtime optimization chapter. Ben prioritized finishing the remaining visible flaws first. No automatic approval follows a passing suite.

## Production state and verification

The [live planner](DOT-FPS-Production-v7/dot.py) is authoritative. The pilot has 385 jobs, 1,179 reusable cards, 78 reference gaps and zero accepted jobs. The full graph has 540 jobs. F01 and F02 are ready. The six-worker workflow is designed, with external execution, Unreal integration, multiplayer testing and performance checks still open.

The original v7 ZIP and the early continuation ZIP matched their recorded SHA-256 values. The [catalog](Continuity/catalog.json) gives the local paths and SHA-256 values for all 54 items. The [restore log](Continuity/restore.log) covers the 26 original early files. The [test log](Continuity/tests-v7.log) records 162 passing tests. Blender 4.2 reported different material signatures. Use the project copy of **4.3.2**. Its [v7 measurement log](Continuity/scene-v7.log) and [window baseline log](Continuity/scene-window.log) match the original records. The trial is on HOLD.

Run from the FPS Game folder. The local environment uses Python 3.12 and the v7 requirements. Node is only needed for viewer logic. The local Blender executable is under .tools and leaves the system installation alone.

```sh
.venv/bin/python -B Continuity/audit.py
.venv/bin/python -B DOT-FPS-Production-v7/verify.py
node DOT-FPS-Production-v7/remediation/check.cjs
.venv/bin/python -B DOT-FPS-Production-v7/remediation/verify_scene.py Freight-Repaired-A.blend --blender .tools/Blender.app/Contents/MacOS/Blender
.venv/bin/python -B Forecourt/check_installed.py
```

The transcript preserves accessible messages and artifact references. It cannot restore a cloud process, hidden chat state, or every intermediate scratch file. Keep original archives for recovery. New work belongs in separate revision folders.
