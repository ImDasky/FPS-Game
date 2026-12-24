# A-DOOR_FRAME-002 — two-sided powder-coated interior door frame
Original, game-only, three-member pressed/folded decorative metal frame, with a shallow stepped double face and three graphite buffer buttons. **No door leaf, actions, hinges, access control, destruction behavior, or edits to live gameplay.** Distinct from held A-DOOR_FRAME-001. Not a manufacturing detail or building-code statement.

## Use
Copy the contents of **native/** together and instance **PF_URB_Interior_Powder_Frame_002.tscn**. Godot 4.8, metres, +Y up. Godot @tool PrimitiveMeshes are editable source and actual engine render meshes, not an encoded binary. No external material files required. Its other scene **PF_URB_Frame_150mm_Receiver_Test_002.tscn** is a detached 4m×3m neutral three-sided partition proving installation, not new art to put on top of existing walls.

Root at the rear, finished-floor, lower-left corner of a **1.248 × 2.224 m rough opening in a 0.150 m wall**. Rear face z=0, front z=+0.150. The 1.2 × 2.2 m clear nominal design is not the rough opening size. Do not use arbitrary Y scaling, add a sill or place these colliders over a solid uncut wall. Envelope including applied casings: x−0.0497…1.2977, y0…2.2737, z−0.0071…0.1607 m.

Three physically folded lengths make a continuous assembly; tiny edge breaks mark 45° connections at near LOD. Actual 1.4mm sheet. Front mold projects up to 10.7mm past the wall; rear casing is distinct and narrower. The inner stop is 16.6mm deeper per side than the adjacent reveal. Three independently closed, seated pads on the right stop. No coincident/joint caps between members or floor sill. Two active material surfaces. Near: 2,652 frame + 600 buffer triangles; far: 828 + 144. Switch 9m; static clearance unaffected. Sampled worst near↔far geometric separation 1.40mm frame / .476mm pads; projections at 1920px-wide/90° central FOV and 9m, 0.149px / 0.051px. Not measured frame time or a global continuous error bound.

## Physical and native checks
* Actual mesh: both returned lips seat on the two partition planes 150mm apart; near 36,545 / 30,408 mm² of front/back coplanar seat. A 5mm translation rejects the respective known seat. The 45° miters meet at 166 native positions per joint near; deliberately moving the head 12mm rejects every position. Complete welded frame closed without nonpaired/nonmanifold edges, backwards or degenerate triangles or collapsed UV faces. The independently closed rubber buttons overlap the stop sheet by approximately .050mm.
* Six static boxes (left/right/head liner and stop) stay outside the finished aperture. The receiving partition is separate. A native Godot CharacterBody3D, .30m radius/1.70m height, move_and_collide sweep corroborates 47-step static overlap checks: near-edge and middle x=.330/.624/.918 travel the full .920m, while x=.315/.933 hit the frame after .381m, not a bare wall. Center ray clear 2mm below the head, blocked 2mm above. Deliberate solid obstruction blocks the previously clear center, then removing it restores the pass.
* Editable profile frame_mesh.gd, individual lengths show_piece=0,1,2. Fold UV follows physical developed length. Independent manufactured pieces may have different paint phase across true miter boundaries. Mesh UV aspect p95≈1.0001; a few small edge-break/cap faces have higher shear.
* Actual imported native tangent+hand signs were independently reconstructed from the UVs 12,672 face corners (7,956+2,484 frame, 1,800+432 buffers). All signs match and minimum tangent directional dot ≥.9999997.
* Native source placed untouched in two fresh project roots, with distinct asset mount paths: all four mesh/UV/normal arrays, native material/texture/mip data, tangents and six-box collision/five sweeps identical. Only test harness entry references are adapted to the receiving path.

## Original support coating (not another master material completion)
This asset-local finish is not K-PAINTED_SURFACE-003's field-rolled enamel, zinc, plastic, imported photo or claimed scanner sample. Matte green-grey bonded pigment. A modeled range of finite fused surface domains creates a restrained grain at three physical scales. A 64mm tile has 2.48µm RMS height. It changes roughness/reflection, not high-contrast speckles in colour. Original 512² base, roughness, GL normal and reproducible author code included. Normal encoding amplifies slopes ×8 then de-amplifies at .125 material strength, allowing 8-bit precision; actual imported 95th-percentile normal tilt .624°. Source roughness p1/p99 .421/.471, metallic=0 on this intact opaque coat. This is a clean manufactured architectural finish, not corroded bare metal. The original PNGs regenerate exactly; no network/donor needed. Nine mip levels beyond the base confirmed on all three maps. Imported images incl. chain: 1,048,575 + 349,525 + 1,048,575 bytes for base / rough / normal, not measured GPU use.

Optional CPU photographic receiver: already registered K-PLASTER-001 (Amal Kumar, Poly Haven Painted Plaster Wall, CC0) and K-CONCRETE-001 (ambientCG Concrete040, CC0). The verified original archives and image files are pinned in optional-receiving-lock.json. They are not dependencies of the frame itself; no donor bytes are duplicated.

## Reproduce
From the candidate directory, use a new receiving folder:
    python source/stage.py cold
    mkdir -p receipt/R2 preview
    godot --headless --editor --import --path cold
    FRAME_OUT="$PWD/receipt/R2" godot --headless --path cold --quit-after 240 -s res://qa.gd
    FRAME_OUT="$PWD/receipt/R2" godot --headless --path cold --quit-after 120 -s res://qa_channels.gd
    FRAME_OUT="$PWD/receipt/R2" godot --headless --path cold --quit-after 120 -s res://qa_tangents.gd
    python source/independent_gate.py receipt/R2
    blender -b --python source/lod_probe.py -- receipt/R2
    python source/stage_companion_scans.py companion-donors /authorized/existing/material/archives
    for mode in install control section reject reject_float scale coat inside; do blender -b --python source/render.py -- "$PWD" "$mode"; done
    FRAME_SPP=176 blender -b --python source/render.py -- "$PWD" hero

Native receiver doesn't need Blender, NumPy, photographic scans or any external plug-in. Optional authoring/evidence requires SciPy/NumPy/Pillow/Blender as appropriate. stage.py accepts a second argument for a different nested asset path. Included .png.import files are the asset's import settings, not cached exports.

## Evidence limits
Actual Godot mesh readback is rendered by Blender 4.3 Cycles CPU; no native GPU framebuffer claim. The photographic receiver is a known-dimension detached test, not a new map. Views include full installed opening, folded miter, rear stop/buffer, same-camera clay vs flat-only negative, actual folded floor edge/topology, seating vs shifted controls, capsule scale, and the bounded coated-vs-flat shoulder study. Native target-GPU rendering, final-map lighting, navigation/multiplayer, frame performance, destruction support, baked UV2 and Ben’s approval remain unverified. No inferred AAA parity, global ≥90 score or integration on these results alone.
