# D-SIDEWALK-006 · Larkspur Court service-alley bay

**State:** technically verified in a detached native Godot 4.8 host; visual revision still open. Nothing here is a real utility design. The two lifting recesses and trim are scenery, not real-world functional fittings. This new work restarts the unfinished D-SIDEWALK-006 registry item, not a recovered former build, separate material ID, or promoted asset.

## What is actually installed

`production/D-SIDEWALK-006.tscn` defines one 4 m original R4 street replacement. Metres, +Y up, −Z along the street; origin and original half-joints do not change. Visible piece: x .2–2 m, z 0 to −4 m. Grade .100 m. The authentic first R4 panel and three bedding strips are retained; a repaired concrete panel at the far end receives a true stepped zinc rim and a separate exposed-aggregate lid with two physical blind lifting recesses. The lid owns both liners; hiding its mesh hides them too. To inspect the optional detached opening state, hide the two LOD lids and disable only `WalkingField/LidProxy`. The independent shallow game bed remains; it is **not** through access.

Each distance tier has six material-bearing parts: original field, seated joints, bonded repair, fixed rim, removable cover, and both inset sockets as a single moving-with-cover assembly. Near ends at 13 m; far ends at 85 m. Original authored OBJ interchange is provided for all twelve meshes. The eight field/repair/etc. runtime OBJs import directly. Only the four exceptionally small- or fine-detailed lid/liner resources use their additional **native Godot ArrayMesh .tres**; those are actual meshes with complete UV0, explicit separately packed UV2, tangents and original indices. They are not manifests or external payloads. The ordinary .png below are the actual PBR bytes, not pointers.

The lid's one finite, unrotated scan crop has 2,275.56 px/m. A bounded physical relief field from the true 16-bit provider source is band-limited per LOD. Deterministic source and exact files are listed under `evidence/`. No invented noise, repeated patches, artificially enlarged pebbles, or material replacement. Do not apply this material to the whole host road. Other shared dependencies remain under their original IDs.

## Rebuild outside the game, then instantiate in an existing project

Requires Godot 4.8, Python 3, NumPy/SciPy/Pillow; GDAL only if re-forming the supplied scan crop, Blender only for offline visual checks. Use an empty output path. This is not a separate game. The host checker copies only expected source assets into the isolated project. `evidence/donor-lock.json` identifies the exact sources; a regenerated .import receipt is not a substitute. The full ~129 MB set of unmodified public scan sources is identified by its provider URL, license, size, SHA256 and MD5, not claimed to be stored on Git.

```sh
# Only needed to re-extract the four included registered maps from their CC0 source.
python3 source/intake_aggregate.py --donors /path/to/raw-polyhaven-cache
python3 source/author_larkspur.py --street /path/to/recovered-original-R4-street
python3 source/write_native.py
python3 source/bake_native_secondary.py
python3 tests/build_native_host.py --street /path/to/recovered-original-R4-street \
  --zinc /path/to/recovered-K-METAL-001-r2 --out /tmp/larkspur-godot
godot --headless --path /tmp/larkspur-godot --editor --import
godot --headless --fixed-fps 60 --path /tmp/larkspur-godot --script res://verify_larkspur.gd -- /tmp/larkspur-native.json
blender -b --threads 4 --python-exit-code 2 --python tests/render_larkspur_source.py -- \
  --street /path/to/recovered-original-R4-street --zinc /path/to/recovered-K-METAL-001-r2
```

The canonical R4 source archive and concrete/limestone inputs are documented by `work/map001/production/recovery/tools/recover_street_foundation.py`; K-METAL-001 R2's zinc has its own pinned original material and recipe. Neither archive is included again. Entirely restore existing optics; do not approximate a lost material with a gray texture.

**Actual tests:** independently loaded native Godot 4.8, original 4m neighbors, both distance tiers, can reject a deliberate +4 mm float and a 20 mm module gap, four ordinary test-capsule approaches. Normal vectors of the native exact fine meshes can differ slightly due to Godot normal encoding; positions and UVs and original indices are tested, not assumed. One discarded trial's Godot auto-UV2 unwrap silently removed 426 of the then-authored near lid triangles. The final code authors a genuine separate secondary UV layout instead of overlooking the discrepancy. Automatic release, approval, whole-map placement, final gameplay controller, baked lighting result, target-device frame time, field LFS archive custody and GPU game screenshots are **not** implied.

One independent review found the narrower metal return clearly improves construction legibility in close view. The far lifting recess can still disappear at this rake; the metal perimeter can still read as a stripe. We do not assign an asset-wide visual score, invent performance data, or call it AAA.
