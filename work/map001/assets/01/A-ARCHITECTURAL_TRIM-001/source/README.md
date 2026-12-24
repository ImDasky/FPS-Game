# A-ARCHITECTURAL_TRIM-001 · Shopfront pilaster base shoe · native pilot R2

**Status:** isolated native asset and review evidence, not art-approved, integrated, or a finished building. The two recovered backdrop walls remain held. No gameplay or existing project scene changes. This original small cast shopfront foot is a socket for a future pilaster, not a structural design, roof trim or another wall variant.

## Runtime and fit

Place the four files in `native/` together under `res://map001/architecture/A-ARCHITECTURAL_TRIM-001/`. Instance `PF_URB_Shopfront_Pilaster_Base_050_001.tscn`. It references the registered K-CONCRETE-001 material at `res://MAT_URB_Concrete_Cast_001.tres` and its four original texture dependencies. Do not substitute the supplier RGB16 normal for the registered runtime RGB8 normal. Preserve exact sidecars; this historical material disables mipmaps and needs graphics-device inspection at distance before final map use. The source lock describes the exact durable material archive and file checksums. Production-scale photo textures are not duplicated here or hidden in text.

* 1 Godot unit = 1 m; Y up; bottom/rear centre origin; +Z faces the street, panel runs X. Nominal 0.50 m frontage, 0.320 m high, projects 0.242 m. A single convex shape is a conservative player proxy, not an architectural replica; don't assign the trim as cover or a trigger. No destruction or multiplayer logic is claimed.
* Top socket is 0.402 m wide and 0.181 m deep, with 17 mm rounded front returns. A nominal 0.374 × 0.158 m gauge fits the top, not part of the inventory. Grade y=0. For a flat receiver put the rear on its actual visible plane. For the two tested placements on the existing A-WALL-002 V7 (x=.75 and 2.25 m), seat the foot at z=−.018 m. Using that wall's nominal collision plane z=0 leaves 11–17 mm air behind the shoe. Do not generalize the wall-specific offset to all receivers.
* Profile remains actual edit-ready native triangle geometry. `shopfront_shoe_mesh.gd` supplies the metres-based profile, fillet stations, local edge losses, signed UV charts and smoothing. The .tres resources select near/far; the scene provides their 9 m handoff and collision proxy. Both are shared native resources, not per-instance generated textures. Lower native LOD removes subdivisions rather than replacing the casting with a box. No POM, displaced microaggregate, baked GI or native GPU frame is claimed.
* Native measured: 3,540 near / 576 far triangles, one surface and one material each, all 5 physics control rays correct; no degenerates, inverted winding, UV collapses, boundary or non-manifold edges after positional welding. Whole-mesh UV anisotropy p95 1.48:1; front p95 1.02:1 (rejected initial p95 13:1). Maximum sampled near-to-far surface movement 2.56 mm across 10,622 samples; reverse 2.17 mm across 1,730, not an exhaustive bound. No target-hardware or map performance claim.

## Reproduce with existing authorized source archives

Start in an isolated review directory containing this source tree as `source/`. The proof harness **refuses to overwrite** an existing host.

```sh
python source/stage_fixture.py native-clean /path/to/Map001-K-CONCRETE-001-Concrete040-review.zip /path/to/A-WALL-002-V7-Detached-Review.zip
mkdir -p receipt preview
export SHOE_QA_DIR="$(pwd)/receipt"
godot --headless --editor --import --path native-clean
godot --headless --path native-clean -s qa.gd
godot --headless --path native-clean -s wall_fit.gd
python source/uv_metric.py receipt/Near.mesh.json
blender -b --threads 2 -P source/lod_probe.py -- "$SHOE_QA_DIR"
blender -b --threads 6 -P source/render_cpu.py -- "$(pwd)"
blender -b --threads 6 -P source/render_cpu.py -- "$(pwd)" --extra
```

The two `*.mesh.json` outputs are throwaway *test readbacks* of the instantiated native meshes for CPU inspection. They are not production geometry or a transport around large-file policy. Preserve the GDScript, .tscn and .tres source instead. Reuse the current repo's approved material/large-file mechanism; don't push binary copies, .godot or import caches through Git's text connector.

Beauty, opposed view, textureless clay, matched flat negative, and topology are actual Blender 4.3 CPU companion renders of the Godot-read mesh, not Godot GPU captures. The assembly views use the exact recovered A-WALL-002 V7 near GLB, a lighting/floor calibration fixture, and a clearly non-deliverable reference shaft. Do not tally any as a new or approved wall, pilaster, or playable building. Target GPU readback, distance blend/mip review, full map assembly/performance and independent art review are still separate gates.
