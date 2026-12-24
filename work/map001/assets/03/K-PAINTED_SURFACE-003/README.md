# K-PAINTED_SURFACE-003 | rolled civic service enamel (candidate)

A fully covering, muted grey-green architectural recoat for bounded steel utility
cupboards, service-panel leaves and door returns. Unlike scuffed exposed metal
or painted wood, this finish has no bare substrate, baked scratches, rust, or
dirt. Do not use as a distressed wall, bare-metal material, or broad road layer.
Entire profile authored for Map001; no donor scan, texture download, licensed
third-party image, or game extraction.

## Native files

Keep the three adjacent files in `production/` together and assign
`MAT_URB_ServiceEnamel_Rolled_003.tres` to a mesh in Godot 4.8. Relative includes
and references support relocation. One UV repeat is 384 mm. For an undistorted
vertical panel, UV coordinates equal local coordinates in metres divided by
0.384; e.g. a 768×384 mm plate spans (2,1). Use real tangent space. Do not
multiply the UV again when it is already metric. Binder colour, tile scale,
relief attenuation, and roughness bias are separate instance controls. At
`relief_strength=0` the original roughness structure remains.

The editable procedural profile models three softly wandering roller lap
positions, two differently sized populations of elliptical paint deposits and
a sparse population of collapsed pinholes. A deterministic placement function
distributes the deposits; it is not an all-purpose noise layer. Analytic
derivatives give tangent-space slopes in physical units. Deposits influence
roughness; overlapping passes level slightly smoother. The opaque paint is
dielectric (metallic 0). No fake AO, reflections or shadows are in the colour.
The carrier is smooth, and this very thin coating does not displace silhouettes.
Area filtering fades the nap over a 0.65–2.5 mm pixel footprint; the far branch
uses the representative 0.38 roughness without evaluating the per-cell profile.
This design intent is **not** a target-GPU performance result.

## Reproduce

The runtime requires no Python, external images, binary package, cache or
Blender. To inspect or bake an **optional** editable physical/PBR profile:

```sh
MESA_SHADER_CACHE_DISABLE=true python source/capture_profile.py production/profile.gdshaderinc baked --size 1024
blender -b -t 3 -P source/render_proof.py -- baked preview
```

The baker requires Python 3 + NumPy/Pillow, a surfaceless EGL/GLES3 implementation
and a floating-point colour attachment; the test used Mesa llvmpipe. It executes
the identical shader include, measures its slopes and periodicity, and writes
base colour, OpenGL normals, roughness and 16-bit height. Height coding spans
−30..+50 µm; it is a diagnostic for this film, not a centimetre displacement map.
Metallic/AO need no texture for fully covered smooth steel; opacity and emissive
do not apply. Generated PNGs and Blender cache are **not** runtime dependencies.

The render script uses a metric curving sheet, metric sphere UVs, adjoining
384 mm swatches, real Cycles area lights, a changed key and matched flat material
control. Its GLSL-derived 1024 maps are the CPU renderer's companion representation,
not a Godot framebuffer. The two UV planes in `source/validate.gd` check the
actual native resource/shader sharing and instance controls in Godot. To rerun,
copy the three production files into `res://material/` in an isolated empty
Godot 4.8 test project; run `godot --headless --path PROJECT --import` then
`godot --headless --path PROJECT --script path/to/validate.gd`.

## Acceptance boundary

A candidate, not an integrated asset or claim of AAA parity. The detached native
import and CPU analytic data checks are real. Inspect the rendered evidence,
especially the same-camera flat control. Validate in the intended Godot
renderer on a real door, measure shader/frame cost, and independently review
the look under multiple angles. No map placement, shipping performance or
asynchronous human approval has been inferred from a file count.

On the 240-sample formed-sheet comparison, the paint change is concentrated in
the strip-light band. Architecture's independent review found it credible as
a scoped intact coating. Neither reviewer gave a numerical score. No critical
remaining item was waived. See `evidence/independent-review.json` and
`preview/actual-enamel-formed.webp` (the bottom row is two matched undistorted
native pixel crops from Cycles; the different lamp/beauty slides are labeled).
