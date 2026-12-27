# Varris: review what was actually produced

This is **new R4 source** for O-EMISSIVE_PRESET-002, not the lost R2/R3 source. No change was made to their receipts or to unrelated assets. The original cabinet scene, actual test wall and canonical source mesh pins are documented by the build below. The sign is a decorative stair index, not an emergency/wayfinding certification.

**Look first:** `previews/Varris-04-real-housing-and-moving-light.webp` is a compact board of actual-source images. The full lossless left and right cover views also exist, together with controls rendering after hiding only the cover. The ornament has a non-emitting faint registration line, a separately controlled warm numeral and a physical UV-registered protective sheet. On the wall at a 1.62 m eye, the intent is small and unintrusive. The dark housing still looks quite flush in that view; it does not receive a blanket 90/100 rating.

**Reproduce:** From the new R4 folder run `python source/cold_gate.py --wall <exact A-INT-005 R2 SM_URB_BlindServicePartition_005.obj> --study <scratch>`. This writes the transformed original coordinate/normal/UV data for this asset's actual three shells. Then run:

```
blender --background --factory-startup -t 3 --python source/render_optics.py -- <scratch> <A-INT-005/r2/native> <K-PLASTER-001/production/textures> <A-DOOR_FRAME-002 material/TEX_Frame_Powder_* folder> production <normal-output>
VARRIS_STABLE_LAYER=1 VARRIS_CAPTURES=02-dim-active,04-left-cover,06-right-cover blender --background --factory-startup -t 3 --python source/render_optics.py -- <scratch> <same original A-INT-005> <same plaster supplies> <same original powder supplies> production <stable-output>
python source/inspect_fixed_views.py <normal-output> production previews
python source/stabilize_proof.py <normal-output> <stable-output> <stable-output> previews
```

Fourteen material or original source mesh bodies plus the new control PNG are identified inside `evidence/registered-visual-gate.json`. The optional final replay requires PNGs and receipts only, not republishing .blend, EXR, temporary project caches or large third-party archive copies. Use the frozen originals; don't replace a missing source with an image of it.

**How to read the controls.** In the default Cycles reference mode, the cover's native 3.6% surface coverage is stochastically sampled. This causes discrete speckles along a specular strip, even at 80 samples. A second same-camera diagnostic computes its fractional field once in linear light from two genuine physical-source passes: actual underlying backprint radiance and the real front-facing optical shell's premultiplied radiance plus silhouette coverage (then AgX). No smoothing, blur or stochastic denoising was applied. The stock unmodified stochastic controls are included for audit. This is a renderer-specific source reference for low-alpha thin coats, **not a proof of the Godot GPU surface or of a production game screenshot**. The matte carrier and covered numerals remain separately modeled; target-device shading and actual game placement are still open.
