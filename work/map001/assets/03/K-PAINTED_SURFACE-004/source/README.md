# K-PAINTED_SURFACE-004 · architectural powder, shared metric finish

This is an original **runtime material and projection**, built for reusable hard trim, spandrels, meter housings and door surrounds. It reuses the already authored field from `A-DOOR_FRAME-002`. No photos, scanned article, external donor textures, real equipment specifications, or measured paint/lab characterization are claimed. No source PNG is duplicated by this directory. It is not rolled enamel K-PAINTED_SURFACE-003, a bare metal, weathered rust layer or a family of recolors.

## What is new / what was reused

The original fictional frame's three registered 512² bitmaps describe grouped fused powder domains on a 64 × 64 mm repeating field; painterly noise, random gray flecks and heavy pitting are not involved. Its recovered numerical authoring source has about 2.48 µm RMS relief; the 8× encoded OpenGL normal slope must be decoded at 0.125 strength. The intact dielectric compound has median roughness ≈0.443; there is no exposed raw metal. The original `MAT_Frame_Powder.tres`, its PNGs and original import options are pinned in `source/upstream-pins.json` at the listed integration-branch commit. They remain unchanged. No category credit for those PNGs, their channels, a color change, two binding modes, the control, the witness geometry or any image.

* **`MAT_URB_ArchitecturalPowder_004.tres`** is a native, UV- and tangent-independent material. It recovers physical object-axis lengths, rotates the field with the object, gives opposing faces correctly oriented 64-mm charts, blends three projections, transports each micro-slope into the receiving normal's frame and sets the final view-space shading normal. Actual authored roughness is sampled at the same point. It is useful on appearance-critical shapes that deliberately have no UV map or that need a new stable non-atlas application. It does not write normals blindly into any arbitrary tangent frame.
* **`MAT_URB_ArchitecturalPowder_UV0_004.tres`** is the inexpensive authored-UV route. Default `metres_per_uv = (0.064, 0.064)` exactly honors the frame's original chart convention. Supply the real metric extent for differently developed UVs and author correct native Mikk tangents for their actual corner normals/UVs. This route is not appropriate on the no-UV test beam.
* **`PowderFinish.gd.from_source(original_mat, use_mesh_uv, metres_per_uv)`** binds a permitted relocated instance without changing its source or duplicating textures. It checks texture roles/names/dimensions, roughness role, dielectric parameters and 0.125 calibration. The file hash provenance gate belongs to the installer; resource filenames are not cryptographic verification.

Do not replace the original trimmed frame material to use this shared resource; it remains visually and materially intact. In the existing repository layout the new `production` folder references its three exact original field files under the coordinated `assets/01/A-DOOR_FRAME-002/source/native/material/` directory. When moving work to an unrelated directory use the calibrated factory or retain the relative two-kit layout. A single .tres without its dependencies is not a deliverable.

## Controls / limits

Positive orthogonal node scale and arbitrary rigid rotation are supported by the metric route. Do not assume a sheared skeleton, mirrored/collapsed basis or world-space streaming seam across independently oriented modules behaves like a single physical sheet. Use baked transforms or the authored-UV variant where appropriate. `origin_offset_m` selects physical material origin; do not randomize per face. `relief_scale=1`, `roughness_offset=0`, original pigment and `blend_exponent=4` are the referenced default. Flat data are only for explicit controls. This film is genuinely shallow; no geometry displacement, metallic highlight, ambient-occlusion map or emissive map is invented to pad an inventory.

The three actual original textures are shared by Resource handle across all tested static/factory materials. Native reads showed a 512² base and nine levels beyond base. The UV route uses three texture samples per fragment, the triplanar route nine. The latter saves atlas work but is not intrinsically faster; target GPU frame time, native graphical appearance and final installed gameplay lighting remain separate gates. The 64 mm pitch is appropriate for subdued manufactured trim, not a license to tile a visible unique damage mark across a facade.

## Reproduce

Use an **empty temporary host**, Python/NumPy/PIL/SciPy, Godot 4.8 and (for optional visual proof) Mesa EGL/GLES3 + Blender Cycles. `FRAME` below is the full upstream A-DOOR_FRAME-002 source folder. No network, new donor or destructive checkout step is required.

```sh
here=/path/to/K-PAINTED_SURFACE-004/source
FRAME=/path/to/A-DOOR_FRAME-002
python "$here/stage.py" --frame "$FRAME" --new-host "$PWD/cold-host" --receipt "$PWD/staging.json"
export XDG_CONFIG_HOME="$PWD/cfg" XDG_DATA_HOME="$PWD/data" XDG_CACHE_HOME="$PWD/cache"
mkdir -p "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_CACHE_HOME"
godot --headless --path "$PWD/cold-host" --import
godot --headless --path "$PWD/cold-host" --script res://verify.gd
NATIVE="$XDG_DATA_HOME/godot/app_userdata/K004 projected powder finish verification"
MAPS="$FRAME/source/native/material"
INCLUDE="$here/../production/powder_profile.gdshaderinc"
python "$here/qa_fields.py" "$INCLUDE" "$MAPS" "$PWD/fields-receipt.json"
python "$here/bake_receivers.py" "$NATIVE" "$MAPS" "$INCLUDE" "$PWD/scratch-bakes"
blender -b -t 4 -P "$here/render_powder.py" -- "$NATIVE" "$PWD/scratch-bakes" "$PWD/actual"
```

The cold native test loads the actual shared fields, puts the material on a genuinely UV-free 1,544-triangle formed trim, measures rotated nonuniform scale, rejects a same-sized swapped roughness/normal and an incorrect full-strength source, and exports exact mesh streams for that beam, an 18-mm-radius native sphere and 128-mm square panel. A second source host tests different nested paths. Python does not synthesize a replacement paint texture: it compiles the unchanged production include into GLES and evaluates the original source textures. Signed projections are checked against an independent NumPy implementation, including calibrated near sample, all six axes, blended directions, no-relief and scale controls. For the CPU images only, generated scratch charts transfer evaluated colors/roughness and float object-space normals from the genuine native shapes to Cycles. They are **not** runtime UVs or extra production assets and do not belong in the repository.

## How to read the review

The actual studio views are **Blender/Cycles renderings of original Godot geometry and the real evaluated material**. No claim of a native Godot framebuffer, a target device or frame-time measurement. Compare 02 (original) with 03 (same camera/geometry/pigment, intentionally smooth median control). Judge the fine modulation in the actual grazing highlight, not a whole-screen change or noisy difference visualization. Views 04–07 provide other incidence, low-light sphere, and the real wrap at physical width. An independently judged original frame application is upstream evidence, not a substitute for the new reusable application. A filed rubric can still hold this candidate even when the native functional probes pass.


To rebuild all seven frames use the default render without a frame filter. Collate the actual output and draw the review contact sheet (requires Python Pillow, NumPy and optionally DejaVu Sans) with `python "$here/review_sheet.py" "$here/.." /path/to/render-folder`. The script verifies each frame against the real capture ledger and enforces exact agreement for the matched control. `evidence/independent-agent01-shared-scope.json` is the independent scoped inspection of the final controlled data, not a pass score; `evidence/final-canonical-native.json` and `evidence/final-relocated-native.json` describe actual resource readback from two cold Godot installations. Keep this independent review and the explicit missing hardware/native-lit gates when reusing the resource.
