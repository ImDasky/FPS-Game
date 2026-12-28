# Larkspur–Burnet modular street receiver (not a baseline asset)
This editable 12m native Godot test segment combines the actual D-SIDEWALK-006 R2 Larkspur inspection slab and D-CURB-006 R4 Burnet repair for the first time. The edited center bay, the opposite edge and both 4m terminal neighbors all use the genuine D-ROAD-001 R4, D-CURB-001 R2 and D-SIDEWALK-001 R4 street foundation, with the real finite-sample stone, zinc and concrete materials. No sources are replaced.

Build a fresh Godot fixture:
`python3 cold_block.py --foundation ORIGINAL_STREET_HOST --zinc K_METAL_001_R2 --r1 BURNET_R1 --r3 BURNET_R3 --r4 BURNET_R4 --larkspur LARKSPUR_R2 --out NEW_HOST`.
The generator never writes to its input paths. A full original foundation host is required, not a Git LFS pointer or a receipt. An offline deterministic foundation restorer is available in the historical recovery handoff. Only the canonical pre-existing materials and source deltas are referenced; this small fixture does not duplicate them.

Fresh Godot 4.8.0 headless retained all 18 checks. All six physical capsule paths, including two transverse curb/walk passes, stayed grounded for all 1,020/1,020 ticks without wall contacts. Two terminal joints: 44 paired samples. Original asphalt: 20 tests. Actual curb/walk join: 96 samples within 6e-9m of specified grade, and all 24 separated-by-20mm negative controls missed. This does not test real player feel, nav, device frame time, shipped-map placement or network behavior. No new baseline deliverable and neither constituent promoted by this test.

The three compact previews are genuine Blender 4.3 Cycles CPU source renders of this same assembly, with the real meshes/maps. The first is seen from 1.62m; the last is a low close inspection. The square cover remains conspicuous in the eye-level view and the small recesses are much clearer in the close asset studies. Combined native physics and source-camera pixels are distinct; these are not native Godot screenshots. Regenerate with Blender:
`blender -b -P render_mixed_source.py -- --street ORIGINAL_STREET_HOST --zinc K_METAL_001_R2 --r1 BURNET_R1 --r3 BURNET_R3 --r4 BURNET_R4 --larkspur LARKSPUR_R2 --output PREVIEWS`.

Working destination: `work/map001/production/validation/receivers/larkspur-burnet/`. No main branch change or full art/GPU signoff.
