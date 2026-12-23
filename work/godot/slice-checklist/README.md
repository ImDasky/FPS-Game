# G47 — one Relay vertical-slice checklist, not a release receipt

This validator covers exactly one G44 Godot **source** candidate from private review
revision `d5328dd44891cd542bb5f4b8fc8dabb9635ff074`, using G45's separately reviewed
take on base `f26b6b9681a9996dcc53e6bdb320de08df7e03d5`. It reads eight byte-locked
inputs from that receiver. It makes **zero** approvals or planner writes.

```sh
python3 -B validate_slice.py --receiver /path/to/work/godot/relay-receiver
python3 -B validate_slice.py --receiver /path/to/work/godot/relay-receiver --self-test
python3 -B validate_slice.py --receiver /path/to/work/godot/relay-receiver --check-report checklist.json
```

The optional `--bundle-stdin` accepts a JSON object keyed by the same relative paths
with the eight original UTF-8 file texts as values. The same pins are required. This
was used to run the checker directly from verified GitHub blobs; all blob bytes
matched Git object IDs before hashing. Unknown, missing, changed or duplicated keys
fail. A future candidate must be separately reviewed and explicitly repinned. Do
not edit the lock to turn a missing or failed check into a pass.

| Native evidence | v7 milestones it informs, not accepts |
|---|---|
| Exact default receiver, one map resource, host running | F02 execution access; N01 server; M02 graybox. |
| Two connected client IDs; both genuine Ready orderings corroborated original admitted team → authored side → HUD | N02 two clients, N05 team assignment, M12 loop presentation. No full-lobby or actual pixels. |
| Two actual rounds, T2/T1 captures and two matching score/reset receipts each; old instructions/results discarded | M04 single objective, M06 round transitions, M07 event reconstruction and M12. Not a complete match rule, death/respawn, human result or release. |
| Same-candidate planted obstruction yields no score or reset; ordinary intermission departure preserved the result and stopped round two | M03 route checks, M04/M06 control, N04 departure. Not all-route fairness/replacement. |

Unverified gates remain explicit in the JSON: human route/play, graphical player-eye
review, shipping match-win/timer/tie rules, 20-player Relay performance/capacity,
combat/safe respawn, and exact candidate packaging **within these receipts**.
Earlier packages and the detached 20-seat lobby do not count as G44 gameplay. A
separate exact-pin package receipt can later be reviewed without relabeling G44/G45.

The empty-state Godot profile was also replayed in memory: 385 planned, zero
accepted, F01 and F02 ready. All referenced v7 task IDs resolve. The released
`checklist.json` is a source-slice readback, not a v7 receipt and never a claim of
a complete game or full vertical slice. `self-test.json` records 14 rejected
negative cases, including optimistic human, render, capacity, combat and formal
approval claims, flipped Ready mapping, a missing score-reset receipt and a
wrong blocked-route outcome. Save results on the review branch only when the
integrator accepts the exact revision; never write to main or planner state.
