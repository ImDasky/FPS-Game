# D-ROAD_CURVE-001 / Palmer service avenue (R2, detached candidate)

This is **one** original 4m-grid road-turn component, not five separate catalog entries. The single packed scene includes the curved 8m road, both swept 0.2m curb strips and both 1.8m sidewalk adapters. Dropping an unchanged straight sidewalk beside this curved road would leave a measurable gap. The two markers explicitly define the current street cross-section at each end.

**Use.** Godot 4.8 native scene paths and the project’s six existing material resources are authoritative. Entry marker is (4, 0, 0) in Godot metres; exit (4.5, 0, -4) with -14.250033° local yaw. Advance is 4m; true centerline arc length is slightly longer. Snap the next straight receiver's center and forward basis to the exit marker; do not lay pieces by translating 4m alone. The supplied native fixture includes two of the actual historic straight bays. A second native fixture uses this same curve three times (42.750099°) with both original straight mates.

**Physical bytes.** The two actual production GLBs and actual editable, self-contained Blender scene are listed individually in `evidence/required-lfs.json`; all three are governed by Git LFS. A manifest/checksum or ordinary-source push is not an LFS upload. The packed source reopens with ten editable role/LOD meshes, both UV channels and twelve byte-verified original PNGs; no linked .blend, studio filesystem path or procedural stand-in for the artist's actual mesh is required. Subsequent saves may have different Blender file bytes even for identical geometry. Source geometry exports deterministically from the exact identified original street GLBs.

**Reproduce geometry from the real donor.** Requires Python + NumPy; Blender 4.3.2 for optional editable source/optical replay and Godot 4.8 for the native test. Run from the asset's root:
```
python3 source/build_curve.py --foundation ORIGINAL_FOUNDATION --out production
python3 source/make_prefabs.py --out production
python3 source/make_three_turn_assembly.py --out production
python3 tests/audit_source_topology.py --foundation ORIGINAL_FOUNDATION --production production --out evidence/independent-glb.json
python3 tests/cold_native.py --foundation ORIGINAL_FOUNDATION --out NEW_ISOLATED_HOST
blender -b -P source/make_editable_blend.py -- --foundation ORIGINAL_FOUNDATION --production production --out source/D-ROAD_CURVE-001-Palmer-Editable.blend
blender -b -P tests/render_palmer.py -- --foundation ORIGINAL_FOUNDATION --production production --out PREVIEWS
```
Use the complete, genuine historic D-ROAD-001 R4 / D-CURB-001 R2 / D-SIDEWALK-001 R4 street host, not a JPEG, Git LFS text pointer or bare asset register. The exact inputs and licensed sources are pinned in the evidence folder. Shared source textures and runtime material files are not duplicated in ordinary Git.

**Verified limits.** 57/57 checks in the actual Godot 4.8 headless receiver: every native shipping triangle, all assigned material slots and light-map triangles, 480 cross-section grades, 48 adjoining-straight grades, 48 curve-to-curve grades, 64 geometric edge misses and 26 falsifying previous-straight positions. All six route combinations stayed grounded for 1,212/1,212 physics ticks, with no wall contact. Both terminal headings and markers match. All ten mesh nodes explicitly retain the original street’s STATIC GI mode with unchanged light-map UVs and triangle counts. The disabled-mode negative was reproduced and rejected; presence of this mode is not a photon/lightmap bake or GPU proof. Curb pieces and mortar beds remain independent, closed solids; their original eight physically touching seam edges are preserved, not mistaken for a new welded-monolithic nonmanifold. The asphalt top is intentionally open only around its perimeter. Collider top is the original level walking datum: shader normals are not walked on. One body / five shaped collision meshes. Two actual rendering tiers, 38,736 / 9,608 triangles, with 6 canonical material resources.

These are isolated game assets, not real-world road designs. No live match, native GPU pixels, hardware frame time, network claim, overall 90 or human approval. Preliminary independent review accepted smooth modular continuity only; do not call the bare studio receiver AAA. No new content has been placed on main.

A second clean exporter reproduced both production GLBs and all six remaining geometry/prefab records byte-for-byte. Measured conservative two-way vertex-to-surface distances over 47,942 Near and 12,474 Far positions, bounded by 0.069 mm near and 0.392 mm far. All preliminary estimates >0.45 mm were refined by testing every counterpart triangle. The fully packed editable source and both production GLBs were also privately backed up and recovered: 9-member CRC-clean archive, 56,573,523 bytes. That private source custody is not Git LFS distribution.
