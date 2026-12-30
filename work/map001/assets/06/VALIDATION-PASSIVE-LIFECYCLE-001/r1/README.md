# Detached passive lifecycle & native CPU method witness
 
**REVIEW_PENDING non-baseline source-only QA.** No new art, game map, GPU image, or production system edits. Uses exact Quaymere M-FLOATING_DUST-005 R1, Marshbank M-HAZE-002 R2 and Bellmarsh M-WINDBLOWN_LITTER-003 R1 already proved in the original renderer resource witness. All three remain art-held.
 
## Distinct measured question
The previous detached QA loaded two copies independently, checked original resource bindings and native node controls. This new diagnostic asks whether larger independently active cohorts share original resources, expire or stop exactly when authored, leave no still-running fixture nodes after release, and what a controlled **native headless CPU call** to the original cloth pose update costs. It is not a benchmark of the game's rendering or a proposed asset-count budget.
 
Restore the pinned original ordinary-Git exact source bodies and pilot config using the earlier witness "work/map001/assets/06/VALIDATION-RENDERER-PASSIVE-001/r1/source/original-project-and-fx-source-pins.json"; parent pins and SHA retained here. Exact 20 stock bodies were rechecked against original SHA in both clean hosts **after** tests; the true project config is unchanged. Run the standard headless editor import explicitly at the original Bellmarsh source scene (do not load live pilot main), then copy the new diagnostic script into the host and execute "godot --headless --path HOST --script res://verify_passive_lifecycle.gd -- ABSOLUTE_REPORT_PATH". No renderer overrides, graphics bypass, or source asset changes.
 
## Actual native lifecycle and resource evidence
Final probe: **310/310 x2** independent hosts, exact structural results. Both explicit source imports and actual headless runs had zero error lines. Two eight-triplet cohorts per native run (24 original effect instances per cohort) each had:
- One shared native mesh and shader per family, eight distinct per-instance actual ShaderMaterial overrides. Both original cloth texture resources shared between all copies.
- Actual eight Quaymere and eight Marshbank authored positive timers running; all 16 native one-shots expired. Four dynamic Bellmarsh copies processed and expired; two fixed-review copies remained visible with no processing, two reduced-motion copies remained hidden with no processing. The fixed/reduced states obey their existing authored non-timed modes; explicit stop and deferred release observed for every copy.
- Actual native global node counter 2→66→2 and orphan count 0 throughout sampled states on both cycles, both hosts. Actual object monitor 1552→1638→1552 each cohort, sampled resource monitor 21 before/active/after; direct native per-instance identity evidence establishes actual shared/distinct resources. This is a bounded observation, not an unbounded leak or final engine memory guarantee.
- Entire native process static memory active minus release about 200,300–200,336 bytes in these samples. Final warmed process value rose 17,708 bytes (including diagnostic record allocations/cache). This is whole-headless-process monitor data, not GPU texture/mesh memory or proof of no leak over a full game.
 
## Actual controlled positive-opacity CPU microbenchmark
The original 297/297 x2 near-start probes are retained; that pose used zero-alpha onset. The final diagnostic alone advances each original cloth copy untimed to its actual positive-opacity fade-range pose, then invokes the original _process method and checks both actual native blend weights against authored expected values and original shader opacity against nonzero expected value. Automatic callbacks are disabled **only in the detached timing setup** to avoid double stepping. Nine independent repeated batches at each cohort size, 300 method calls per copy:
 
| Copies | Actual calls per batch | Primary median μs/batch | Relocated median μs/batch | Median μs/call |
|---:|---:|---:|---:|---:|
| 1 | 300 | 301 | 267 | 1.003 / .890 |
| 4 | 1,200 | 1,138 | 1,061 | .948 / .884 |
| 8 | 2,400 | 2,301 | 2,101 | .959 / .875 |
 
These are monotonic actual CPU wall-time measurements for direct GDScript method dispatch, authored pose math and native dummy resource setters in this busy environment. Neither a GPU operation, native shader pass, actual scene frame time, target hardware score, nor a recommended 20-player budget. Timing variation and all samples retained separately; only structural evidence is identical, not timing. No test pretends to measure hardware frame rates: the native headless draw-call monitor returning zero is a limitation, not optimized rendering.
 
Continue only when real additional evidence is possible: supported native graphical renderer, actual pixel/depth/alpha/shadow behavior, representative real-map overlap and measured target-hardware cost; user target hardware and frame budgets still unconfirmed. No fabricated optical preview or speculative source optimization.
