# G02: native Godot import calibration

**Target:** native Godot 4. A real editor import and fresh engine readback, not a screenshot or an offline file-format check. This is one piece of the runner-capability milestone, not blanket F02 acceptance: the fixtures are synthetic and do not prove a playable Relay map, runtime collision, network scale, shipping exports, or human review.

**Sources:** [v7 bench](../../../DOT-FPS-Production-v7/primitives/bench/manifest.json) at `be942a2dde57232413cd92770fc3d3f1032d11c0`. Only the original hash-checked `control.obj` (intact) and `jamb.obj` (chip) are used. `prepare.py` copies their positions and triangle indices into glTF 2.0 GLBs; authored millimetres become metres via `(x,y,z) → (.001x,.001z,−.001y)`. No new art, collision or normals are baked into the input. Input SHA-256 must match even if the files were regenerated.

**Receiver:** Linux x86_64, Godot `4.8.stable.official.6b1d9928d`, executable SHA-256 `282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a`. A fresh Godot project (default glTF import settings) and isolated caches are used. Two additional headless Godot processes separately instantiate the imported PackedScenes and measure the level-zero triangles in world space. For each piece the bounds, clockwise triangle-volume sum (absolute for the volume check), and *asymmetric* front/back chip profile are measured from the mesh, not copied from glTF metadata. Numeric readbacks matched in both fresh processes.

| Transfer case | What the engine actually measured | Expected verdict |
| --- | --- | --- |
| Intact control | 120 × 40 × 60 mm (X,Y,Z), 59,760 triangles, top 40 mm at front and rear | Accept control |
| Chipped jamb | Same bounds/count; front top 36 mm, rear top 40 mm; removed 530.3002 mm³ | Accept |
| Wrong units | Same triangle count; about 1,200 × 400 × 600 mm | Reject |
| Turned backwards | Same bounds, count and volume as chipped jamb; front 40 mm, rear **36** mm | Reject even though dimensions and volume pass |

Reference removed volume 530.3008 mm³; test tolerances 0.03 mm on positions and 1 mm³ on absolute volume. The negative fixtures are expected rejections of an asset transfer, not runtime crashes. [Machine readback](evidence/native.json) includes gates, tolerances and SHA-256 hashes.

**Re-run:** Python standard library plus Godot 4 (tested version above). From the branch root, with a fresh output path:
```sh
python3 work/godot/asset-import/replay.py DOT-FPS-Production-v7/primitives/bench /tmp/g02-new-result.json
```
If the OBJ files are LFS pointers or missing, regenerate into a *new* destination with the checked-in `DOT-FPS-Production-v7/primitives/make.py` and its pinned recipe/dependencies; pass that destination instead. A pointer, mutated source, unexpected engine error, missing negative or nonreproducible readback fails closed.

**Next:** test one actual branch-pinned Relay asset in the playable Godot scene with a matched first-person view and independently verified transforms/collision, rather than treating synthetic metrology as game acceptance. Branch review only.
