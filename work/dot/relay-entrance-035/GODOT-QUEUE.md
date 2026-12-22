# Godot pilot queue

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
