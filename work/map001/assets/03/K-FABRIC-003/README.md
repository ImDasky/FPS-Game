# K-FABRIC-003 | open plain-weave architectural screen

Original charcoal coated monofilament screen for contemporary apartment window
and service-vent inserts. This is a porous membrane, unlike the existing backed
linen/wool finishes. Do not use for chain-link fencing, protection, structural
support, or a full game-ready window assembly. The artist-chosen textile
dimensions describe this asset, not a particular commercial product.

## Runtime: three portable native Godot files

Keep `production/MAT_URB_InsectScreen_PlainWeave_003.tres`, its adjacent
`.gdshader` and `screen_profile.gdshaderinc` together. Assign the material to
one correctly tangent-mapped pane. For an undistorted rectangular UV0 going
from (0,0) to (1,1), set `metres_per_uv` to the physical pane width/height.
An optional drop-in native scene, `PF_URB_WindowScreen_Insert.tscn` with
`WindowScreenInsert.gd`, performs this calculation automatically. Change its
`pane_size_m` inspector property (do not scale the node). It creates one quad,
keeps the shared shader, and isolates size parameters per instance. It adds
no collisions or other gameplay systems. The tested 140×160 mm and 700×800 mm
instances retained the same physical pitch without altering one another.
For instance, the original (0.14, 0.16) contains exactly 100×100 crossing
pitches. A 0.70×0.80 m panel needs (0.70, 0.80), not a scaled stock texture.
The material is two-sided, with original dielectric coating, calibrated oval
coverage at oblique views, rounded normal response and alternation of crossing
order. No pigment is painted into the open holes. No texture atlas or image
download is required. Do **not** tile the finite geometry coupon over a window.

Design pitches: 1.4×1.6 mm; yarn diameters: 0.260/0.290 mm; opposite-phase
centerline lift amplitude: 0.1375 mm. Aggregate mean head-on opening ≈66.67%.
A native physical 8×8 coupon additionally demonstrates true interlacing. Its
ordered surface comes from the manufacturing geometry, not applied dirt.

Coverage fades to the intended area mean between 0.24 and 0.48 pitches per
pixel (per axis). This suppresses the visible near-Nyquist checker artifact
found in an earlier test. Seven software sampling regimes are measured in the
receipt. Do not extrapolate this to Godot motion, shadows, mixed transparency,
temporal reconstruction, or target GPU frame time without a real engine pass.
View-angle coverage is an inexpensive cylinder/first-order intersection
approximation. It does not cost a full woven window's triangles and does not
claim to reproduce ray hits for extreme/edge-on views.

## Actual geometry and evidence

`source/ScreenCoupon.tscn` plus `source/WovenScreenCoupon.gd` create actual
native mesh geometry: 16 separately continuous yarns, 64 alternating crossings,
32 solid cut-end caps; 12,896 vertices and 24,960 triangles on **one 11.3 ×
12.9 mm diagnostic sample**. Its 0.565 mm physical envelope survives gray
clay and opposing views. Its density disqualifies it as the ordinary window
LOD. Preserve editable native source; its OBJ is reproducible and is not a
runtime dependency.

A clean Godot 4.8 native test loaded the production shader, instantiated two
metric planes, and independently built and checked the indexed coupon, triangle
normals, aperture controls and isolated uniform instances. The OBJ emitted
from the **actual native ArrayMesh**, not a separately rebuilt Blender model,
was used for Cycles proof and 884,736 BVH rays over six 0–60° directions.
A separate GLES3 software raster executed the exact native shader include:
its predicted openness differed from those rays by at most 0.91 percentage
point in the tested directions. Initial numerical issues in empty-hole normals
and incorrect oblique coverage were corrected. The earlier intermediate
sampling artifact was compared before/after; passing coverage tests do not
prove actual driver performance.

**Evidence labels:** 01–04 are actual Blender Cycles renders of the
exported native mesh (including untouched clay and a card behind the openings).
05–08 are actual per-pixel evaluations of the shared shader code in an EGL
diagnostic under synthetic controlled lighting. They are **not** screenshots
of Godot drawing a gameplay framebuffer. The planted opaque comparison is an
intentionally incorrect control, never a production asset.

## Replay

Use an isolated Godot 4.8 project. Copy the five production files (core material plus optional insert scene/script) into
`res://material/` and the source .gd/.tscn files into `res://source/`:

```sh
godot --headless --path PROJECT --import
godot --headless --path PROJECT --script res://source/validate.gd
godot --headless --path PROJECT --script res://source/verify_export_coupon.gd
blender -b -P source/raycast_coupon.py -- EXACT_NATIVE_OBJ evidence/physical-ray-groundtruth.json
python source/probe_and_preview.py production/screen_profile.gdshaderinc diagnostic --rays evidence/physical-ray-groundtruth.json
blender -b -t 3 -P source/render_coupon.py -- EXACT_NATIVE_OBJ preview/closed-ends
```

`EXACT_NATIVE_OBJ` is written to this **test project's user://** folder, named
`K-FABRIC-003-native-coupon.obj`. The native source lives in the repo; this
test export is an optional interoperable reproduction. Python probes use
NumPy/Pillow + EGL/GLES3, and emitted images use their real module outputs.

## Release boundary

Working status **VALIDATING**. No score, integral map placement, target GPU
budget, dynamic cast-shadow acceptance, or Ben approval has been inferred.
Test in the real frame/occlusion stack at the intended player angles; monitor
the transparency cost when windows overlap. Original asset, no third-party
models, commercial-game extraction, texture donor, music or audio.

Independent architecture review confirmed the local open weave, physically alternating crossings, and quiet coated finish on the corrected actual mesh. This is not an installed-map visual or complete rubric approval.
