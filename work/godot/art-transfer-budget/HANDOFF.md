# G48 • native budget for the optional Relay stock visual

**Scope:** the pinned 52-mesh G14/G17 stock façade/shell GLB only. Two fresh headless Godot 4.8 projects, exact same source and precision import settings, one isolated candidate setting. No receiving scene, proxy, art source, main or other lane changed. This is disk footprint plus decoded native array accounting, not measured RAM/VRAM, render cost, map budget, performance approval or a visual review.

| Item | Measured stock import |
| --- | ---: |
| Source GLB | 1,493,160 bytes |
| Native imported cache scene | 699,559 bytes |
| Import sidecar / cache hash index | 1,248 / 91 bytes |
| Mesh instances / unique ArrayMesh resources / surfaces | 52 / 52 / 52 |
| Distinct material resources / bindings | 17 / 52 |
| Triangles / indexed vertices / index elements | 39,172 / 50,855 / 117,516 |
| Decoded CPU position / normal / tangent / index arrays | 610,260 / 610,260 / 813,680 / 470,064 bytes |
| Embedded GLB images / native Texture2D refs / image bytes | 0 / 0 / 0 |
| Generated shadow meshes / decoded shadow arrays | 52 / 714,384 bytes |

All counts are read from native indexed surface arrays and resource IDs, not GLB accessor estimates. Position/normal/tangent/index bytes use the decoded array widths; they omit engine overhead and do not model GPU packing. Godot supplies a tangent channel even though this GLB has only POSITION/NORMAL and the import retains tangent generation disabled. All imported render attributes are counted for within-surface exact vertex equality. No identical complete mesh-and-material binding was found. The 30,495 position-only repeats reduce to **42 exact render-vertex repeats** once normal and tangent are included. Do not weld seams or treat the two numbers as equivalent. The texture budget is zero **for this scalar-only asset**, not a forecast for a textured map.

## Controls and one optimization worth testing

- Reopening the stock import from two fresh processes produced identical full receipts. Native world bounds match the existing G14/G17 reference at the preset 0.10 mm limit. The wrong-10× instance fails bounds at the same 39,172 triangles and with no collision nodes. The injected collider fails isolation while all native art array, material and transform digests stay identical. The stock GLB itself has zero physics nodes; this is not approval of the receiving proxy collision.
- **Test removal of generated shadow mesh duplicates only where disk size is a verified bottleneck.** A fresh detached import changed only `meshes/create_shadow_meshes` to false. It produced **472,447 bytes** vs **699,559 bytes** for the native cache scene, saving **227,112 bytes (32.47%)**. Array, material, transform, counts and bounds receipts matched; only generated shadow mesh resources fell from 52 to zero. Keep the original profile in the playable scene unless an actual matched grazing/normal-light shadow and silhouette comparison passes and named target hardware confirms no unacceptable shadow-pass or GPU timing regression. Storage savings alone do not warrant a production choice. No shadow imagery, GPU performance or release artifact size was measured.

Reproduce with Python 3 and the exact verified Godot build, a fresh destination under isolated scratch, and the pinned G14 GLB and sidecar:

```sh
python3 -B run_budget.py /path/to/relay_stock_architecture.glb \
  /path/to/relay_stock_architecture.glb.import /path/to/isolated-scratch/g48-repeat.json
```

[Native stock, candidate and two negatives](native-budget.json) bind the GLB, import profile and tool hashes. Original input hashes were rechecked after the run; no binaries are part of this packet.
