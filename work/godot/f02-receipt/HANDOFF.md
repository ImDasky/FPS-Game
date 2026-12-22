# F02-R • Godot execution evidence, ready for independent review

**Not a receipt, state update or acceptance.** Owner: godot_import (Tools); independent reviewer: godot_qa; only Dot may submit or change the live planner state. No writes to main or any remote ref. Reservation: `work/godot/f02-receipt/`. No environment, installer, credentials, user files or official state belong in this packet.

**Pinned review input:** `ImDasky/FPS-Game` at `820e9890dd2606af7da98e21634ce109edbd417d` on `work/relay-entrance-035`. Main remained `be942a2dde57232413cd92770fc3d3f1032d11c0`. The [provenance manifest](evidence/provenance.json) pins the controlling instructions and profile, v7's 41 Git-blob-verified planner inputs, committed G02/G11 reports, G03 source scene and the original Relay Git LFS pointer. The [actual planner replay](evidence/planner-readonly.json) showed 385 jobs, zero accepted, 78 reference gaps and only F01/F02 ready. F02's challenge is a purported editor capability when no editor/import/readback really ran. No hidden parent receipt or old Unreal evidence is used. The recorded empty-state pin is **unversioned**, not a pin Dot can submit; recompute from the actual versioned state if making a decision.

| Live slot | Draft evidence | Direct observation |
| --- | --- | --- |
| `baseline` | [Intact v7 control](evidence/baseline.json), [runner](evidence/runner.json) | The original author-controlled synthetic OBJ was pinned, translated from mm/Z-up to metres/Y-up, actually imported by Godot and retrieved as an instantiated PackedScene. 120 × 40 × 60 mm in Godot X/Y/Z, 59,760 triangles. |
| `candidate` | [Chipped original and builds](evidence/candidate.json) | 4.0 mm front chip, same exterior bounds/count, measured volume difference 530.3002 mm³. Original G02, independent G06 and a fresh F02-R replay have *identical report bytes*. Independent QA source-column volumes agree within 0.00034 mm³. These are calibrated query-space measurements, not the game mesh. |
| `counterexample` | [Failed alternatives](evidence/counterexample.json) | 10× import detected; geometry with the chip backwards rejected despite matching bounds/volume. A zero-exit stand-in for the editor produced no readback; the harness failed and wrote no result. Native export-debug and export-release both identify absent templates and produce no file. |
| `receiving_test` | [Fresh reopen and optional Relay overlay](evidence/receiving_test.json) | G02 receiver readback matched in two clean processes. G14 measured the engine's uncompressed indexed arrays: 52 stock façade/shell meshes, all 39,172 triangles, 0 mm reported corresponding vertex error at its 0.01 mm check, 180° negative rejected across all 52. The existing G03 proxy signature and 36 shape casts + 6 ground rays per arm match before/after the optional art layer. G17 is the independent query-space guard and reports no art collision. |

### Do not cross these evidence boundaries

- **Renderer**: G14 reads indexed Godot surface data, not a rendered first-person frame. G17 used `Mesh.get_faces()`; the [pinned Godot implementation](https://github.com/godotengine/godot/blob/6b1d9928daae3867beddb1110a99468b4b09cf34/scene/resources/mesh.cpp#L479) routes through `TriangleMesh`, which [snaps vertex positions at 0.0001 m](https://github.com/godotengine/godot/blob/6b1d9928daae3867beddb1110a99468b4b09cf34/core/math/triangle_mesh.cpp#L127). Keep the default import failure and passing compression-disabled guard; they are not contradictory to G14's surface-array result. G14 is one rebuilt stock visual workpiece, not the missing archived .blend, material parity, or a gameplay collider.
- **Toolchain and hardware**: Godot 4.8 editor, headless import/reopen and source run are demonstrated. Matching Linux release and debug templates are absent. Native standalone launch/cook, Godot screenshot, target GPU, target timings, physical input and a complete normal-client session are unverified. Prior CPU Blender renders do not fill any of those gaps. A graphical display-socket attempt did not produce a native Godot frame in this runner evidence.
- **Capability**: six team lanes and Dot were observed running concurrently with the requested Astra 6.2 Max setup, not six simultaneous GPU/editor processes and no independent backend-model attestation. Private GitHub connector source reads are verified; full shell clone, full LFS hydration, game asset release rights, and direct worker writes are not implied. The stock art source is a source-regenerated baseline, not the missing exact archived binary.
- **Milestones**: G22's actual receiving session, F01's human decision, F03's clean exported client/headless-server, hardware budgets and performance are separate. A pass in this evidence class does not satisfy or bypass any of them. G14–G17 include optional art, not a replacement for the source pilot. Composer/integrator pins the reviewed receiving revision and decides what is included. This packet proposes no project edits.

### Review / reproduce from the review checkout root

```sh
python3 -B work/godot/planner/godot_pilot.py --repo . --inspect F02
python3 -B work/godot/planner/godot_pilot.py --repo . --next
python3 -B work/godot/f02-receipt/verify_packet.py
python3 -B work/godot/asset-import/replay.py DOT-FPS-Production-v7/primitives/bench /tmp/f02-fresh-native.json
python3 -B work/godot/export-probe/probe.py /tmp/f02-fresh-export.json --require-standalone
```

Use the branch's G02 README for pinned bench regeneration if the OBJ paths contain LFS pointers. Last export command returned **2**: preflight and expected negatives ran, standalone remains blocked. Only matching trusted Linux Godot templates on an authorized runner make the positive F03 export test possible; nothing was downloaded. G14/G17 input/results are hash-bound from their owning lanes; compare with the specific drops rather than accepting a replacement art scene or screenshot. The checksum verifier tests package integrity and consistency, not whether external assertions are true. Independent G06 native/solid assay records remain separate; this handoff does not sign them on the reviewer's behalf.

**Next:** independent QA repeats G02 source import/negative and checks the runner gaps and G14/G17 boundaries. Dot binds the exact candidate revision, obtains an independent review decision, then uses the live Godot profile and state rules if accepting F02. Park F03 native export until matching templates are available. Retain the original G03 proxy and held stock art; rollback for this packet is simply leaving it out.
