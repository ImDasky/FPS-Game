# Relay 05 / Blender-space route envelope

**Exploratory evidence only. No player-scale decision, collision or traversal acceptance.**  
The original side placement's thin lines all clear, and a wider body gauge still touches the original screen on the screen-side stripe. The centerline with the screen at the stock side stays clear. Preserve both facts, not just the appealing one.

The source-only branch record stores [native witness readback](evidence/native-witness.json) and [independent QA](qa/CLEARANCE-QA.md). Regenerate the full sweep report and overhead plates using the commands below.

## Pins, scope and IDs

- Local test ID `05-CLR-01`. Owner: exploratory form/clearance lane; independent static-geometry QA complete; human and engine review pending. Local scratch only, with no remote writes, no map change, no modifying either held R1/R2 arris experiment, and no v7 receipt.
- Source repository `ImDasky/FPS-Game`, base/rollback **be942a2dde57232413cd92770fc3d3f1032d11c0**. The unchanged input is the stock `Range/contact/Relay.blend` **regenerated** from the pinned source by the scene lane, exact fixture SHA-256 `4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e`. The historical private LFS pointer's SHA-256 is `743011fcb08f5f1fdfa29b46cb4f8208c77b4e48cd01fdf02faa5f79de92e526` and is **not** the file opened. Input digests before and after match; both diagnostic placements are only transforms in Blender memory and restored.
- [Original probe](../../../../Range/contact/probe.py) uses seven vertical travel lines at X −.60, −.40, −.20, 0, +.20, +.40, +.60 m from Y −9.0 to +3.1 in six fixed world-Z heights (.15, .48, .85, 1.02, 1.63, 1.95 m), both directions. This fixture replays the legacy probe and reports a distinct midpoint ray and an envelope result. The measured segment stops at Y +3.1, not the back of the room or a complete route.
- Existing `Relay / Low screen` placements X=+1.47 m (stock), −1.47 m (mirror), 0 m (deliberate obstruction). Other transforms untouched. There is no work on those objects, resolution, lighting, terrain, materials or the package at all; the renders add registered diagnostic drawings in RAM only. The mirrored condition is not a second layout.
- Authored duplicate gauges, not player proposals: radii **0.18/0.30 m** and total heights **1.70/1.05 m** as paired below. They all use a fixed **+0.035 m world-Z bottom** so the test asks a static surface-contact question, not whether a body finds sufficient floor support. A separate 854-point downward survey logged the visual grade; sampled gaps beneath the center stripe were ~41.7–53 mm and other stations sometimes hit fittings. This is not walking/step proof.

## Measured outcomes

Counts in the gauge columns are distinct station results (7 each). Forward and reverse motion sweep the same static volume; unlike thin rays do not double the capsule counts.

| Existing screen placement | Legacy thin rays blocked (of 84) | R .18 / H 1.70 touches (of 7) | R .30 / H 1.70 touches (of 7) | R .30 / H 1.05 touches (of 7) |
|---|---:|---:|---:|---:|
| +1.47 m, stock | 0 | 0 | 1 | 1 |
| −1.47 m, mirrored | 0 | 0 | 1 | 1 |
| 0 m, planted negative | 56 | 7 | 7 | 7 |

**Clean control:** both side placements, wide body at X 0, clear of tested render surfaces with ~35 mm nearest gap to the floor in this fixed-height test. **Discriminant:** on the outer **X +0.60 m** stripe for stock and **X −0.60 m** for the mirror, *the very same probe centerline* is clear forward and reverse; at the same 1.70 m total height, the narrower gauge leaves a **13 mm** nearest gap, while the wide gauge has **107 mm negative signed surface margin**. Shorter 1.05 m height at the same 0.30 m radius does not rescue that stripe. **Planted negative:** Centering the existing screen reproduces the 56/84 blocked rays and intersects every authored shape/station (21/21). Widening a bound is not necessary to manufacture a failure on that control.

### Inspect the counterexample

At right X +0.60 m, the closest stock screen part is the original nickel fastener mesh **`01 • Core and cap.007`**. One analytical witness is **(0.79299998, −4.45691751, 0.34835261) m** on the surface, at the same Y/Z as the swept spine point **(0.60000000, −4.45691751, 0.34835261) m**. The Euclidean spine-to-surface distance is **193 mm**. The signed margin **193 − 300 = −107 mm** is a static witness relative to the chosen radius, **not** a physical penetration solve, sweep stop time, minimum shove, or a proposed map adjustment. For R=.18, **193 − 180 = +13 mm**. Do not use the arbitrary witness Y as the first contact station: it is merely a nearest point.

The native cross-check counts **exactly one evaluated screen instance of that named fastener** and **exactly one of the concrete core mesh** for each placement. A Blender scene cast through the original face center Y=−4.452 and Z=.330 m hits X=.793 (or −.793). At that Y/Z a cross-check against the original core alone, ignoring the small hardware for that query only, hits **`01 • Core and cap`** at X=.8655 (mirror −.8655); distance 265.5 mm, i.e. **34.5 mm inside** the wide gauge. The check is therefore not solely an incidental fastener. At the exact analytical rim point, the native float32 scene ray hits the adjoining layer at X=.807; the inset center ray avoids the numerical edge tangent and proves the same fastener plane. See raw witnesses for both. No collision modifier or rigid body is present on either source mesh. Both are **visual geometry**; an engine could use a completely different approved shape.

## Computation and verification

An upright capsule of radius r is a sphere thickening of a vertical spine from Z=bottom+r to Z=bottom+H−r. Sweeping it continuously along the fixed Y path produces the sphere-thickened YZ rectangle at X. For each relevant evaluated render triangle, measure the closest distance to that rectangle (vertex/face, edge/edge, and edge-through-face both directions) and subtract r. A conservative AABB bound only culls provably distant triangles; it never classifies a contact. There is no forward stepping, endpoint-only answer, box-as-capsule substitution, physics backend, or engine asset. Signed margins within **1 μm** of zero use a conservative contact comparison, not an approved tolerance. Geometric proof is against observable triangle surfaces; containment without a surface query is not a separate test.

- `geometry.py` passed 13 analytical constructions, three input windings each, including an off-axis sliver, interior seam crossing, a rounded-cap/AABB false positive and tangency. 360 fixed-seed cases against a separate SciPy constrained convex-distance solve gave worst squared-distance difference **4.18e−14 m²**. These tests verify the calculation technique; they do not review art/device acceptance.
- The scene run does not silently drop an eligible nonmesh proxy: the one side-case (two in the center case) text proxies matched their evaluated triangular instances. The key witness pair was counted again with independent native ray calls. Early diagnostic attempts revealed an invalid evaluated text conversion/retained instance wrapper and were discarded; final script consumes evaluated mesh data during iteration. CPU render retried without unavailable denoising. Diagnostic logs are retained; these failures affected neither input file nor reported final frames.
- Two actual 860×620 stock-room Blender captures use one vertical orthographic camera near the existing screen, Cycles CPU Blender 4.3.2, 12 spp, no denoising. Dashed line is the unchanged X +0.60 m stripe; colored rails are the projected footprint limits, marker is the nearest point. Overlays are camera-only; no source scene is saved with them. This is a cropped geometry illustration, not gameplay or a view through a player camera.

## Planner dependencies and stop condition

Read-only live `dot.py --next` returned **F01 and F02 only** on the pinned Checkout. Human scale contract **F05** is behind F01; metric range **P01** needs F05/F09; engine movement **P02** and pose **P03/P04** are not established. Full graybox **M02** requires M01/P04, and movement audit **M03** needs M02/P03. Doorway **K04** additionally depends on `K01` and `metal.decision` on the live graph. This independent scratch gauge opens none of them. No human authorizes or signs through this script.

Next useful decision, once allowed: pick the actual scale/collision contract, then import a separately reviewed collision prototype and trace the identical stripe using the chosen engine representation, including starts, actual support, steps, both directions and transitions. Until then preserve the counterexample, do not move the screen based on an authored sample radius, and do not report 20-player, fair-route or runtime validation.

## Run in a fresh directory

Required: exact rebuilt stock fixture above, Blender 4.3.2, NumPy (embedded in the tested Blender), optional standalone SciPy for the independent test and Pillow for the review board. The test refuses to open a revision that does not match the pinned bytes; re-pinning a different reconstruction requires a separate baseline comparison.

```sh
mkdir -p "$OUT"
python3 -B "$W/verify_geometry.py" > "$OUT/analytical-controls.json"
PYTHONDONTWRITEBYTECODE=1 blender --disable-autoexec -b "$STOCK" --python-exit-code 1 -P "$W/relay_sweep.py" -- --out "$OUT/swept-clearance.json"
PYTHONDONTWRITEBYTECODE=1 blender --disable-autoexec -b "$STOCK" --python-exit-code 1 -P "$W/crosscheck_witness.py" -- --report "$OUT/swept-clearance.json" --out "$OUT/native-witness.json"
PYTHONDONTWRITEBYTECODE=1 blender --disable-autoexec -b "$STOCK" --python-exit-code 1 -P "$W/render_clearance.py" -- --report "$OUT/swept-clearance.json" --out "$OUT/renders"
python3 -B "$W/make_plate.py" --evidence "$OUT"
```
