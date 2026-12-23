# E-PWALL-001 · Alley brick, three physical art states

**Detached review candidate.** Original modern service-alley clay brick designed for the fictional Map 001 environment. No real-world damage modeling or operational destruction instructions. No feature has been enabled in the game. The production destruction lifecycle remains **blocked** pending the actual game-side system and independent review.

## What's in the asset

- **Intact:** editable two-sided solid brick volumes across 26 courses, recessed solid mortar beds, authored beveled edges and occasional physically chipped lips.
- **Damaged:** localized irregular loss at the upper right. Whole brick removal and closed meshed torn interior faces coexist; neither is a decal, transparent mask, or normal-only effect. Outside the local edge, 201 actual brick vertex sets are byte-identical to the intact state. All 95 full-base bricks are unchanged.
- **Destroyed/remnant:** independently exportable seated low stump. Original course line and origin remain fixed. This is another pre-authored display state, not a prediction of any force/material outcome.
- **Detail and reduced GLB levels:** corresponding authored meshes and same material family embedded in each GLB. Detail and reduced levels are mutually exclusive in the detached fixture. Do not infer frame rate or production switching distances from this comparison.
- **PBR:** original procedural 1024×1024 base color, roughness and tangent normal maps, four subtle fired-clay cohorts plus exposed interior and genuinely recessed mortar. Authored inorganic materials are dielectric by definition here (roughness varies; metallic factor is zero). The shaded interiors do not depend on a baked/AO image; there is room for neutral-light review. These are **not** photogrammetry scans. No third-party asset was added. Blender studio material and scene are not exported to Godot.
- **Native art envelope:** provisional 2.00 m wide × 2.00 m high × 0.25 m deep. Lower-left exterior origin, identity transforms, Godot +X width, +Y up, negative Z depth; reverse remains fully modeled. The standalone camera is 1.55 m high. A detached Godot review scene demonstrates collision variants and at most four inert gravity-only visual fragments with a private tray/layers and 1.75-second cleanup. Those bodies have no gameplay authority or networking.

## Exact paths and how to review

`PIN.json` ties the draft to the pinned Foundation, manifest E and original brick guide. The single-sided archival brick is a depth-method reference, not reused field geometry.

| What | Path |
| --- | --- |
| Packed editable Blender scene (with review cameras, gray material and private studio) | `source/E-PWALL-001.blend` |
| Repeatable authoring tools and original maps | `source/build_wall.py`, `source/make_materials.py`, `source/textures/` |
| Godot state prefab and private review scene | `prefab/epwall.tscn`, `prefab/review.tscn`, `prefab/project.godot` |
| Native self-contained GLBs | `prefab/art/epwall_{intact,damaged,destroyed,fragments}.glb` |
| Native import, visual activation, proxy, inert lifecycle and synthetic input checks | `prefab/scripts/prove_wall.gd`, `proof/engine_receipt.json` |
| Source counts, saved-mesh reopening, content attestations and matched pixel diagnostics | `proof/source_metrics.json`, `proof/edited_volume_receipt.json`, `proof/technical_receipt.json` |
| Actual image plates and per-plate receipts | `renders/`, `proof/render_receipts.json` |

Open `prefab/project.godot` in stock Godot 4.8 and run its standalone scene: **Space** advances the authored art states, **R** restores intact, **Tab** changes side, **L** selects the comparison mesh LOD. The proxy volumes are deliberately simple/safe where wall remains. They are neither exact per-brick collision nor production navigation/collision approval; unsupported open upper-right probes do not hit the damaged envelope. Reset does not perpetuate a prior fragment effect. Fragment/tray layers are reserved locally; no gameplay behavior is attached to them.

Rebuild or verify (run these from this candidate folder):

```sh
python3 source/make_materials.py
blender -b -t 2 --python-exit-code 6 -P source/build_wall.py
blender -b source/E-PWALL-001.blend -t 1 --python-exit-code 6 -P source/inspect_blend.py
godot --headless --path prefab --editor --import --quit
godot --headless --path prefab --fixed-fps 60 --script res://scripts/prove_wall.gd -- "$PWD/proof/engine_receipt.json"
blender -b source/E-PWALL-001.blend -t 2 --python-exit-code 6 -P source/render_proof.py
python3 source/check_art_source.py --require-full-renders --output proof/technical_receipt.json
```

Python uses Pillow and NumPy. Blender proof uses actual Cycles CPU with AgX, no denoiser (not supported by the installed build), 1152×864 and 64 spp cap with adaptive minimum 32. The real gray plates are a material override disabling textures and normal maps: `04_cut_clay.png` and `05_wrong_flat_cut_clay.png` use identical camera, low-angle light and framing. The deliberately false closing plane stays visibly flat under this override (zero true cut-X range); the seven correct exposed ends vary by 40–64 mm across their 3D surfaces. The saved Blender file is reopened to verify all 37 clipped cells (detail, reduced and negative) for non-folded vertices on all three axes, positive closed volume and zero degenerate fan faces. The proof fixture separately clears 45 native Godot checks after a clean import. Only original point positions/noncoplanar faces produce the silhouette and self-shadow difference. This is an isolated art method check; no calibrated visual score is assigned. The wrong control is present only in editable Blender proof, never in the Godot prefab.

### Technical disposition

| State | Detail triangles | Reduced triangles |
| --- | ---: | ---: |
| Intact | 189,852 | 48,568 |
| Damaged | 172,340 | 43,640 |
| Destroyed/remnant | 45,972 | 11,652 |

The reduced assets are about one quarter of the detail geometry with the same module envelope. These are still hero modules made to be inspected close up. Distance switch, visible transition, repeated-wall draw calls, packed texture/draw call overhead across repeated walls, performance on a real target GPU and a wider material/light junction remain **unverified**. Intact and damaged art are physically faithful to the **authored** source volumes and local measurements only.
  
**Not proven:** actual Godot rendered pixels or Forward+ quality, independent visual rubric/AAA parity, packed game integration, collision navigation, multiplayer synchronization, destruction gameplay, platform performance. Reviewable Blender evidence is specifically labeled as such. Only the root may promote the candidate after independent visual and technical review; the branch and game source were not modified by the asset work.
