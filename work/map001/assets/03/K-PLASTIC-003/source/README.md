# K-PLASTIC-003 · Service ivory / drawn mould lay

Original, intact, warm off-white hard thermoplastic for small urban interiors: closed appliance trim, a cabinet insert or molded cover. The finish is **not** metal, powder paint, a dark rubber, organics, an aged household prop or a photogrammetry scan. Bench witness shape is a new decorative non-operational fascia; do not credit a prop, print a functional part, or infer mechanical specifications from it. The library item is the reusable surface itself.

## Material, physical coordinates and use

The original authoring model follows discontinuous, feathered finishing passes in the forming tool. The final appearance comes from the material's optical response, not a scanned or painted scratch photograph. The pigment is homogeneous within a very narrow warm range. No generic noise-based distress, painted highlights, dirt, ambient-occlusion freckles, metallic highlights, emission, transparency or black gouges are used.

The source tile is **64 mm along the UV-U tooling direction, 48 mm across**. The editable deterministic builder `mould_lay.py` produces distinct color, OpenGL tangent-space normal and linear roughness PNGs plus a genuine 16-bit grayscale physical height field. Physical height ranges over ±10 micrometers around mid-gray in the authoring file. This is a micron finish: bind its normal and roughness at runtime, **not** a visibly extruded geometric displacement to make it look rougher than intended. Do not multiply by centimetres. The optional physical height reference is outside the runtime texture directory and marked `.gdignore`. Existing Mikk tangents and credible metric UVs are prerequisites for the normal channel; do not put a surface on arbitrary UVs or stretch it on an entire building.

The native `MAT_URB_MouldLayIvory_003.tres` expects UV coordinates in meters, using repeat `(15.625,20.833333…)`. Use `MouldLayFinish.gd.for_uv_extent(Vector2(metresU_per_1_U,metresV_per_1_V))` when UVs are normalized to a known real size. A normalized 72 × 50 mm panel therefore uses `Vector2(0.072,0.05)`; one 64×48 mm repeat uses `Vector2(0.064,0.048)`. On a cylinder/sphere give the true developed circumference and meridian distance, not its diameter on both axes. Changing tangents changes the tooling direction. Orient U with the intended original draw of the case; don't randomize each polygon.

The normal PNG uses **4× slope encoding** for quantization fidelity, decoded at `normal_scale=.25`. The material is opaque dielectric `metallic=0.0`, specular level .45; these are original art parameters, not measured bulk chemistry or IOR. Repeat + mipmaps on all three fields, anisotropic/mip filtering in the native resource. Runtime asset loads only the three optical channels; the physical height PNG and photographs are optional sources/evidence, not runtime textures.

## Actual tests

The verification host accepts a fresh canonical or relocated directory. It imports the pure decorative receiver into Godot 4.8, tests the real material and variant with a deliberate same-pigment nonrelief control, checks distinct metric scales, refuses invalid inputs and resolves all field images with shared texture handles. An independent byte comparison covers every base level after native import. The 71.12×49.12mm physical witness, 26mm sphere and 128×96mm panel are actual native meshes with exported data; the latter spans two repeats per axis. No diagnostic fixture geometry, runtime cache, imported CTEX, clone or Blender scene is an extra production inventory item.

`verify_fields.py` recovers slopes directly from the original 16-bit physical source in meters; checks both normal axes, correct normal scaling against flipped/overstrong controls; checks that two cold installations resolve identical source bytes and actual native geometry; isolates a 90° lay control with identical native position/winding. The engine re-encodes its normals when the UV/tangent rotates (max error recorded). The published matched CPU orientation control freezes the original native normals and uses the genuinely cross-oriented UVs only. Depth is not simulated by a dark line in pigment.

`render.py` produces **Blender Cycles CPU** frames using the actual mapped Godot mesh data and the exact validated images, not photographs, generated illustrations, native Godot screenshots, hardware measurements or final map-placement proof. Use the real grazing original and matched flat + cross-axis shots; interpret the entire molded silhouette and moderate first-person view before treating a strong macro as representative. Texture byte sizes and real CPU-side Godot image readback are measurable; target frame time and VRAM are not.

## Local verification recipe

All scene creation is detached. Use fresh, new scratch directories; never write into a user's existing game scene or overwrite its files.

```sh
A=/path/to/K-PLASTIC-003
H=/new/path/to/cold-host
python "$A/source/stage.py" "$H"
export XDG_CONFIG_HOME=/new/path/cfg XDG_DATA_HOME=/new/path/data XDG_CACHE_HOME=/new/path/cache
mkdir -p "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_CACHE_HOME"
godot --headless --path "$H" --import
godot --headless --path "$H" --script res://verify.gd
N="$XDG_DATA_HOME/godot/app_userdata/K003 original moulded polymer proof"
python "$A/source/mould_lay.py" /new/path/field-regeneration /new/path/profile.json
blender -b -t 4 -P "$A/source/render.py" -- "$N" "$A/production" /new/path/actual
```

Repeat in a differently mounted native root, e.g. `stage.py "$OTHER" --mount alternate/independent/finish` using separately allocated XDG state. Use the same mips, PNG decode and calibrated normal strength as the source. `stage.py` can emit the relocatable import settings for a new empty project; neither originals nor the shared repository need alteration.

**R1→current.** Full garnish was not accepted just because the hero view looked like plastic. A 26mm grazing shot revealed conspicuous brushed-looking bands. First the roughness transfer alone was narrowed (R1 1st/50th/99th ~.427/.455/.475 → final ~.443/.455/.463); the signed tool height, modeled sample, normals and pigment source stayed bit-identical for that comparison. Then only the visually quiet pigment map was reduced from 1024×768 to **128×96**: >98% source pixels reconstruct with all three RGB codes exact, maximum error one code. Normal and roughness retain 1024×768; the full authoring height still exists. The three decoded native Godot images with mips dropped from **7,340,025 to 4,243,449 bytes** (−42.2%). This is actual recovered image data, not a rendered-device allocation. Use `mould_lay.py --reference-r1` for the rejected original settings or `--full-pigment-reference` to isolate only the compaction. Do not use the rejected shiny roughness as the main resource. The compact texture is appropriate here because pigment is intentionally uniform across the molded body, not general advice for any material.


**Final independent internal review:** 91/100 (18/20 geometry of the material relief, 23/25 materials, 18/20 construction, 14/15 art direction, 18/20 technical). The separate reviewer created a fresh Godot import, verified all three native pixel hashes and inspected the final actual wide, macro, flat/control, rotated, tiling and low-light views. See `evidence/independent-agent01-final-five-axis-review.json`. This score applies to an intact small-cover material at proper metric UV scale, not a whole game, certification, chemical data or proof of a native GPU screenshot/performance. Repository and Ben's review/approval are tracked separately.
