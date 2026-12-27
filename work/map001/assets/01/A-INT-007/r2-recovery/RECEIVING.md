# A-INT-007 Alderwick | original recovery revision R2

A **newly authored**, 2m-wide × 3m-high public-interior wainscot bay for Map001. The lost earlier Alderwick proposal is not being represented as byte-restored. Do not count this as a second ID. Origin is the lower-left mating corner on the back face; units are metres; +Y is up, +Z faces the room. Tile and cap projections are *in addition* to the 134mm backing wall. Game source is the existing Godot 4.8 Map001 receiver, not a separate game.

## Use and authorship

Instance `PF_URB_AlderwickTileInspectionWall_007.tscn` from **res://assets/map001/architecture/A-INT-007/** in a receiving project containing the referenced materials. Two copies can butt at x=0 and 2 for a continuous 4m wall. No building corner/jamb, interactive mechanic, flowing pipe, operable public equipment, network integration, or gameplay placement is implied. The three genuine optical members and contact body in `Panel` can be moved **together** for a detached inspection pose; the production prefab supplies its closed pose only. The native QA opens the existing panel in-fixture and checks that the resulting pocket and relocated body are real, not a swapped texture.

* The original 30 editable metre-native OBJ files are also the Godot mesh source, deliberately preserving actual vertices, surface UVs and normals. On import their 30 sidecars request tangents and secondary UVs and keep authored Near/Far sets. This is an editable procedural/native source, not a claim that a lost Blender binary survived.
* The wall, blind recess, folded sheet carrier, returned tray lip and four bearing pads are authored in `source/author_service_partition.py`; all are authentic positive-volume geometry. In the corrected frame 49 backing sites per LOD match the wall, and 60 bearing stations per interface and LOD seat. The first failed 3mm floating construction remains recorded as a negative control.
* `source/author_glazed_units.py` samples the exact original K-CERAMIC_TILE-001 2048² photographic height master (SHA-256 `a5e49db415d0f9b7ef048e8fed14bf922dc23e8f6054b0f4267ae36d4e2e03c8`). 51 fixed and nine separate removable glazed bodies sample 60 unique sub-crops of 25 photographed donor tiles. Scan artist: Dimitrios Savva; processing: Rob Tuytel, [Poly Haven Tiled Floor 001](https://polyhaven.com/a/tiled_floor_001), CC0. The source is real 1.5m tiled-floor photography reused at physical scale on an original wall; it is not a photograph of this wall. `../../A-INT-006/r1/source/source-file-recovery.json` holds all 5 exact authoritative sizes/SHA-256s. Use the existing K-PLASTER-001 and A-DOOR_FRAME-002 powder/buffer native materials at their unaltered source paths; do not replace with lookalikes or duplicate large donors into this folder.
* `source/continuous_bed.py` uses GEOS3.11+ constrained triangulation to create **two separate continuous physical beds**, fixed and removable. 3.07–3.61mm recess measured at actual tile-to-grout rays in the two LODs. Signed 2K data contributes a measured ~0.61mm P1–P99 front-face variation, in addition to ~14.4–15.0mm total firing depth and shaped edges. No claim of 2mm per-pixel tessellation or real-world design certification.
* `source/author_return_cap.py`: 8 original swept bullnoses turn into plaster; 10 true coved floor shoes bear on floor. `checks/real-tile-fit.json` documents 180 points on true fixed/panel backing per tier, 32+40 actual cap/foot wall contacts and 40 true floor contacts per tier. Nine component-pair groups have zero intersecting triangles. An intentional 18mm lateral shift produces 429 Near/123 Far intersections. Objective 3-D coverage should not be confused with perfect art approval.
* Godot headless imported 48,172 Near and 9,924 Far visual triangles across 15 components per tier, 79.4% fewer beyond 9m. Source time/triangles are not a claim of target GPU frame time or multiplayer/network validation. Bounded 612-triangle fixed proxy and 242-triangle moving proxy maintain cavity and contact; ignore submillimetre grout in player collision. Structural, collision, optical metric proofs and negative controls are separate.

## Reproduce without overwriting the live project

Let `S` be the pinned existing A-INT-006 R1/source directory and `R` this R2-recovery directory. Python 3, numpy, Pillow and GEOS3.11+ (system C library) are used for source. `$HEIGHT` is the original K-CERAMIC_TILE-001 16-bit PNG identified in the two receipts. Use a new directory `$B` and new host `$H`.

    python $R/source/author_service_partition.py "$S" "$B"
    python $R/source/author_glazed_units.py "$S" "$B" "$HEIGHT" "$B/glazed.json"
    python $R/source/author_return_cap.py "$S" "$B" "$B/returns.json"
    python $R/source/build_runtime.py "$B"
    python "$S/mesh_gate.py" "$B" "$B/topology.json"
    blender -b -noaudio --python-exit-code 2 --python "$R/source/check_tiles_assembly.py" -- "$B" "$B/fit.json"
    python "$R/source/stage.py" "$S/.." "$R" "$PLASTER_AND_DOOR_HOST" "$CERAMIC_HOST" "$H"
    godot --headless --path "$H" -e --import
    ALDER_QA="$PWD/actual-native-fresh.json" godot --headless --path "$H" -s res://qa.gd

Fresh independent regeneration reproduced all **63/63** production mesh, import, collision and scene files byte-for-byte. Fresh Godot 4.8.0 Compatibility headless passed **149/149** checks, including both layouts, all visual resource channels and the wrong-filled-opening rejection. Blender CPU previews use actual vertex geometry and licensed scan inputs; they are not Godot-rendered pixels and do not certify native lighting, frame time, live map placement, or multiplayer interaction. Coating scalar treatment is approximate in these first CPU preview frames; later comparison receipts identify any native-aligned scalar correction. The pinned native material itself is unchanged.

## Review boundary

The independent reader could follow the grout through the panel and identify the genuine blind receiver when the cover moved, but found the dark top/left gap more conspicuous than the bottom. The unchanged R2 is therefore a held visual candidate, not a full-asset score or final AAA judgment. Test a separate lining revision without changing the existing proof or asserting approved map integration. Storage of this ordinary source is **not** evidence that all large binary project archives have been uploaded.
