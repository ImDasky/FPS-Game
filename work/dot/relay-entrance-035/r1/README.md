# Relay 05 local arris diagnostic · R1 (HOLD)

Source: be942a2dde57232413cd92770fc3d3f1032d11c0. The narrow concrete panel beside LIFT/STOP retains the original Cast aggregate object and finish. A reversible local subtraction preserves the intact ends and surrounding parts. No game asset or approved specification was changed. Do not propagate this shape.

**Geometry:** Independent Blender 4.3.2 audit reopened the 31-object source-derived facade. The parent retained 13 closed components and identical untouched siblings. 52,558 section rays gave 14.273 mm maximum sampled front retreat, 29.585 mm return setback, no new misses, and no significant off-target motion. Separation into another object is deliberately excluded because the stock shader depends on its original coordinates.

**Receiving test:** Blender 4.3.2 independently reopened the full source-rebuilt scene with and without R1. All 252 approach records matched: 0/84 left, 0/84 right, 56/84 on the intentionally blocked center. It does not validate a player capsule or the unavailable archived LFS blend bytes. The archived Detail camera is an unchanged hardware/occlusion control; use the unobstructed reach view to score the cut.

**Decision:** Hold R1. The cut is real but reads like a broad triangular scrape in matched clay; it does not yet meet the material benchmark. Test only the central shoulder within the existing envelope. Do not tune the shader or expand to other parts.

## Reopen the isolated fixture from the pinned source

From the checkout root with Blender 4.3.2 (new output directory each time):
```sh
sidecar=work/dot/relay-entrance-035/r1
out=$(mktemp -d)
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$sidecar/build_fixture.py" -- --repo . --out "$out"
blender --disable-autoexec -b "$out/relay-arris-fixture.blend" -t 4 --python-exit-code 1 -P "$sidecar/measure.py" -- --out "$out/geometry.json"
blender --disable-autoexec -b "$out/relay-arris-fixture.blend" -t 4 --python-exit-code 1 -P "$sidecar/render.py" -- --out "$out/plates" --views reach-left reach-right
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$sidecar/qa/fixture_audit.py" -- . "$out/relay-arris-fixture.blend"
```

The separate receiving audit accepts the independently source-rebuilt stock Blend, candidate Blend, and pinned `Range/contact/proof.json`. Its actual R1 output is in `evidence/receiving-r1.json`. Neither generated Blend is distributed in this source-only checkpoint.
