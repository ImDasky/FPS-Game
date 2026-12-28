# F-BRICK-001 · Weathered half brick

**One detached original fictional art fragment, review-only.** A weathered fired face turns into a three-dimensional irregular broken end, with one actually modeled piece of adhered mortar under the heel. Distinct authored form and material, not a recolor of concrete and not a model of a real-world destructive process.

- The fired exterior uses exact clay-only atlas UV selections from [ambientCG Bricks 085](https://ambientcg.com/view?id=Bricks085), a surface-photogrammetry material released under [CC0 1.0](https://docs.ambientcg.com/license/). Original vendor PNG bytes are preserved and locked. No whole wall pattern or printed mortar joints are mapped onto the brick. The vendor height map modulates the actual near geometry by an authored total range ≤1.76 mm; it is not a vendor-measured depth. The exposed ceramic and attached mortar have separately authored original PBR and solid geometry, not scan claims.
- The saved Blender mesh is genuinely closed, about 0.168 × 0.066 × 0.100 m in Godot X/Y/Z plus a very small original mortar foot. Reopen proof checks the exact body and mortar, four physical overlap readings per level, and registered atlas-only UVs. The deliberately smoother gray control preserves the broad angled break and removes local physical chips, not just color. The actual local end-coordinate difference on sampled cut vertices is about 1.18 mm median, 7.06 mm maximum.
- `source/F-BRICK-001.blend` is packed editable Blender. `prefab/art/f_brick_001.glb` is ordinary GLB with corresponding authored detail/reduced meshes and embedded materials. Native sizes 9,580 → 1,074 triangles including the attached mortar. This proves mesh load and levels, not performance or a live LOD distance rule.
- `prefab/project.godot` starts the detached review. **L** selects detail, **Tab** switches side, **P** toggles only an off-by-default inset static art probe on its private layer. No gameplay placement, weapon, real damage model, game events, physics simulation, live scenes, or multiplayer systems are included.

Actual visual plates (material, reverse, paired texture-free clay, real wire overlay, physical 10 cm scale) are Blender Cycles CPU at 960×720 up to 64 spp (adaptive min 28), not Godot screenshots. Completed plates are recorded in `proof/render_receipts.json`. Their privacy copies remove only local-path metadata and retain identical decoded pixels. Native headless proof validates the detached Godot artifact and optional static layer, not GPU quality or live player motion.

## Rebuild and verify

```sh
python3 source/make_materials.py /path/to/official/Bricks085_2K-PNG.zip
blender -b -t 2 --python-exit-code 6 -P source/build_brick_chip.py
blender -b source/F-BRICK-001.blend -t 1 --python-exit-code 6 -P source/reopen_brick.py
godot --headless --path prefab --editor --import --quit
godot --headless --path prefab --fixed-fps 60 --script res://scripts/prove_chunk.gd -- "$PWD/proof/engine_receipt.json"
blender -b source/F-BRICK-001.blend -t 2 --python-exit-code 6 -P source/render_proof.py
python3 source/check_proof.py --full --output proof/technical_receipt.json
```

The private review input lock includes exact raw asset maps and all authoring sources. Python uses Pillow and NumPy. Independent appearance, performance and production placement remain open. No numerical visual score, AAA parity or live integration claimed.
