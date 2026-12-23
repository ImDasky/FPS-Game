# G99 — G84 window opt-in against the exact Relay receiver

Native source-only guard; default unchanged. Both private stages use all 19 exact G63 runtime files (`b65b2abf17d4e6cbc3056a312c79f9c9517b99328db8860f5448b4e0e9ef2459`). The exact G03 map bytes (`5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27`) are the same ones proven by G14 and G84. The plain stage has no imported visual overlay. Only the disposable opt-in stage copies the previously authored GLBs, import settings and exact optional scripts; those are freshly imported inside scratch without a runtime role.

The G14 adapter hides its known **69** original render-only shell proxies, while the two original render floors and every original physics node stay. One further suppression in the opt-in guard prevents keeping two whole render surfaces at the same footprint: stock `StockArchitecture/StockShell/Shell_001` is a pure render leaf, its entire XZ bounds lie under the retained Floor, and its top is 12.000 mm below that Floor. Only that leaf's visibility changes. G84 replaces the original 108-triangle component within the same existing window receiver, not by stacking the standalone kit. The native batch goes **864 → 1,020 triangles**, the 51 siblings' native resources stay identical during the window swap, and attempted duplicate optional mounts are refused. These are mesh/data facts, not a render.

Every actual role audited the same two static bodies, 23 collision shapes, six authored markers and no navigation-node change. All 12 capsule casts across the stock screen pose (including its blocked cases), six grounded marker rays, and the live receiver's pre-Ready game state matched exactly. No collider, navigation object, camera or other programmable object was added by the render tree. The wider historical moved-screen controls from G14/G84 remain independent; this replay does not move the screen while players run.

Two sequential three-role 127.0.0.1 source runs both passed ordinary compatibility and the actual two-round authority path. The original pair captured after 60 independently measured exclusive grounded steps each, got both score/checkpoint receipts, and ended with empty registrations. Stock winners/ticks: Team 2 at 280, Team 1 at 567. Opt-in: Team 2 at 280, Team 1 at 568. Score/status transitions and authored routes matched; the native tick values are observations, not a requirement of clock identity. All six distinct roles exited 0. No Godot pixels, human visual review, target-GPU/performance result, production install, release or repo write.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B godot-boot/g99/replay_opt_in_relay.py \
  --godot /usr/local/bin/godot --report /tmp/g99-fresh-opt-in-proof.json
```

Use a new output path and keep the previously authored G14/G84 local assets intact. `G99-native-visual-coexistence.json` preserves the full native game and pre-Ready readback. `G99-compact.json` contains the smaller review inventory.
