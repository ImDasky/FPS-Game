# G17: independent native Godot visual geometry check

**Pass with mesh compression disabled. Hold the default import at this precision threshold.** Tested the same portable G14 stock Relay façade and shell GLB in fresh Godot 4.8 editor imports. No source or exported asset geometry changed. Independent ground truth came from the evaluated dependency graph in the pinned source-rebuilt Blender receiver, not the GLB exporter’s manifest or the original archived Blender binary.

| Fresh Godot import | Meshes within 0.10 mm | Triangles read from Godot | Surfaces with the native compressed-attributes flag |
| --- | ---: | ---: | ---: |
| Default | 50 of 52 | 39,172 | 18 |
| `meshes/force_disable_compression=true` | 52 of 52 | 39,172 | 0 |

Default misses: `Facade_011` at **0.1051 mm** and `Shell_016` at **0.1408 mm** on asymmetric directional support (bbox deviations **0.0452 mm** and **0.0319 mm**). With the single changed setting, the largest measured per-mesh bound/support deviation was **0.0870 mm**. LIFT, STOP and RELAY lettering bounding-box center anchors were within **0.041 mm** in both profiles. These are geometry measurement residuals, not physical displacement accuracy, a lossless binary transfer, or exhaustive vertex correspondence. [Default held](evidence/native-default-held.json) and [compression-disabled pass](evidence/native-precise.json) preserve both sets.

The audit traverses instantiated native meshes in world space, counts actual triangles, and independently matches each source mesh one-to-one against native bounds and eight signed projection extrema at a fixed **0.10 mm** tolerance. The same hashes, aggregate bounds and counts alone are insufficient: a planted front/back reflection preserves aggregate bounds/count but only 6 of 52 matches, and a planted collider is rejected while its visible mesh metrics stay identical. The clean visual GLB imported with **zero physics nodes**. This is deliberately **not** equivalence to or approval of the pilot layout’s separate explicit proxy collision; that needs its own same-scene regression. No texture/surface parity, rendered visual quality, player walking, performance or human approval is certified here.

## Replay

- Use the branch-pinned G14 GLB (SHA-256 `c91b60c2e775d579a2224999d27a8c4a62cbb762193506c098d7b36e3f4df571`) and the [independently measured Blender reference](evidence/source-stock.json).
- Optionally regenerate that reference from the precise source-rebuilt stock `Relay.blend` in Blender 4.3.2. No scripts embedded in the file are executed. Source-scope strings and the input SHA-256 are enforced by `blender_source.py`.
- The Python 3.11+ native audit creates a disposable Godot project. It compares evaluated world-space vertices (not accessor metadata), runs two independent intact boot/readbacks and both negative controls. Default arm should exit **1** at these exact source thresholds; precise arm should exit **0**. Replays do not alter G14's actual .import sidecar, original source or pilot project.

```sh
G=work/godot/visual-regression
# Optional separate source reacquisition; set STOCK to the pinned .blend path.
blender -b --factory-startup --disable-autoexec -t 2 "$STOCK" --python-exit-code 17 \
  -P "$G/blender_source.py" -- /tmp/g17-blender-stock-new.json
# Set GLB to the existing G14 portable GLB path.
python3 -B "$G/audit.py" "$GLB" "$G/evidence/source-stock.json" /tmp/g17-default-new.json
python3 -B "$G/audit.py" "$GLB" "$G/evidence/source-stock.json" /tmp/g17-precise-new.json --position-precision
```

**Next:** preserve the compression setting in the actual pilot asset import. Compare matched Godot first-person views separately and check same-scene walking/proxy physics under the art layer. Keep unported shaders, materials and the held Relay chip distinct from geometry transfer.
