# Folded sheet + captured woven screen: detached receiving witness

A purpose-built validation assembly for **K-PAINTED_SURFACE-003** and **K-FABRIC-003**, not another production asset, an electrical enclosure design, or Map 001 placement. No production shader or gameplay resource changes. The colored cards and studio lights are inspection aids.

Place the three native files `Witness.gd`, `ReceivingWitness.tscn`, `verify.gd` in `work/map001/production/validation/FoldedScreenWitness/`. The native relative references resolve the existing, unmodified `work/map001/assets/03/{K-PAINTED_SURFACE-003,K-FABRIC-003}/production/` assets. The remaining Python files are optional validation companions, not runtime dependencies.

## Actual receiver

* 400 × 260 mm nominal visible surround, genuine 1.2 mm formed double skin. Finished outer size is 401.2 × 261.2 mm including thickness. The inner 3 mm radius runs into a 9 mm recessed lip; 4 mm exterior bend runs into a 21 mm skirt, 1.85 mm centerline-radius 180° hem, then a 6.5 mm return. The main sheet and cap ends form a closed manifold, including behind the opening.
* The original resizable 240 × 132 mm visual screen sits nominally 2 mm behind the inner terminal. A 236 × 128 mm clear aperture gives a nominal 2 mm plan overlap at each side. Frozen pitch is 1.4 × 1.6 mm. Four painted visual captured heads sit 0.05 mm into the face; backs are intentionally embedded. No operational fastener or real-world equipment functionality is supplied.
* A physical front/side/return changes the edge silhouette and lighting without relying on a texture or parallax trick. Developed paint UVs are close to unit scale on the face/straight run; tight compound corners and embedded-head skirts stretch locally. The receipt reports measured scale rather than claiming a perfect unwrap. Dedicated end-strip UVs are nondegenerate.
* The screen is the original lightweight native screen material, not a whole-window mesh of tens of thousands of wires. At camera distance it resolves to average transmission; when close, the original field shows openings and interleaved yarn response. Native material output is not a simulation of a real protective product.

## Reproduce without overwriting assets

Let `here` be the directory containing these source files; let `PAINT` and `SCREEN` each point at the corresponding complete registered asset directory. In an **empty temporary directory**:

```sh
python "$here/stage.py" --enamel "$PAINT/production" --screen "$SCREEN/production" --new-host "$PWD/host" --receipt "$PWD/stage.json"
export XDG_CONFIG_HOME="$PWD/config" XDG_CACHE_HOME="$PWD/cache" XDG_DATA_HOME="$PWD/data" GODOT_SILENCE_ROOT_WARNING=1
mkdir -p "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_DATA_HOME"
godot --headless --path "$PWD/host" --import
godot --headless --path "$PWD/host" --script res://work/map001/production/validation/FoldedScreenWitness/verify.gd
NATIVE="$XDG_DATA_HOME/godot/app_userdata/Map001 folded-screen detached receiving proof"
python "$here/audit_native_transfer.py" "$NATIVE" "$PWD/topology.json"
```

`stage.py` rejects any changed frozen input, existing destination or existing stage receipt. The native test directly reads both materials in the receiver, measures 1,368 wall-thickness pairs, shoots through the aperture and solid sides, checks winding, UV validity and normals, then extracts actual positions, authored UVs and normals into three OBJ streams. The independent morphology pass welds to 0.1 µm, checks incidence and direction, and deliberately removes one triangle as a negative. Do not install any generated diagnostic OBJ alongside the runtime; the registered source is authoritative.

## Reproduce the CPU visual comparison

Requires Blender/Cycles, Python NumPy and PIL, and Mesa GLES/EGL offscreen. Use the registered K assets' **original** authoring files and their native-ray receipt. This fixture holds no duplicate donor maps.

```sh
python "$PAINT/source/capture_profile.py" "$PAINT/production/profile.gdshaderinc" "$PWD/paint-eval"
python "$here/bake_screen.py" "$SCREEN" "$here/views.json" "$PWD/screen-eval" "$SCREEN/evidence/physical-ray-groundtruth.json"
blender -b -t 4 -P "$here/render_witness.py" -- "$NATIVE" "$PWD/paint-eval" "$PWD/screen-eval" "$here/views.json" "$PWD/evidence"
```

The supplied production shared functions are actually run with GLES. The screen adapter evaluates the two original footprint axes at each registered orthographic angle and checks exact equality with the original evaluator in an isotropic control. The geometry is the native export (hash checked before rendering). Lighting, BSDF and final pixels are **Blender Cycles CPU**, not a Godot viewport, not a target GPU run and not a live map. Adjusting the renderer or precision may change final PNG bytes. Wide, aperture and reverse-hem views use separate legitimate scales; compare *within* each matched positive/negative pair only. No concept image stands in as validation.

* 01 / 02: same assembly vs screen omitted. Only the pane is masked out; the colored card stays.
* 03 / 04: close, same pane/omission at the inner lip. Crossings and transmission should not be present in the wrong empty opening.
* 05 / 06: reverse actual rolled edge vs deliberate front-faces-only shell. The negative really omits the depth geometry; the lights stay unchanged.
* 07: actual full folded shell in clay, with normal/roughness maps removed from shell and heads. The rolled edge still physically exists.

Open target gates: actual Godot graphical view, installed frame-level first-person/temporal filtering, target hardware cost. An internally convincing practical coating/screen receiving test neither certifies steel from imagery alone nor increases the Map 001 asset count.

**Runtime tangent correction.** The receiving shell and four heads generate explicit MikkTSpace tangents on the actual normal/UV/triangle corners, splitting vertices only if a true tangent seam requires it. Relying on engine fallback initially produced reversed signs across roughly half the shell; the original material normal map needs this basis. The current self-check compares each tangent and handedness with a fresh native reconstruction; the independent before/after counts are in the review receipt. The frozen screen quad already had the correct basis. This changed none of the POS/UV/NORMAL/index OBJ bytes; shade comparisons use the same exact geometry export.

**Section view.** `section_witness.py` takes the same five directory/view arguments as `render_witness.py` and runs separately. It clips the actual native shell at its center plane, reconstructs two closed cut contours from its triangle intersections, and renders the outboard return with a deliberately neutral inspection color on the freshly cut edge. This is not a prebuilt replacement shape and does not alter the source mesh. The independent second slice at an offset found two approximately 1.2 mm skins and 2.50 mm clear air inside the return at 15 mm depth.

To collate the three actual matched comparisons without retouching them:
```sh
python "$here/collate.py" "$PWD/evidence" "$PWD/actual-comparisons.webp" "$PWD/actual-metrics.json"
```
