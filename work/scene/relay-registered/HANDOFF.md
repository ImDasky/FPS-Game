# Relay / registered in-context evidence (03.5; HOLD)

## Scope and lineage
Only the cast panel beside the original LIFT/STOP box on site 05 is being tested. The frozen reference scene has not been changed by this work. The archived receiving asset is `Range/contact/Relay.blend` at main `be942a2dde57232413cd92770fc3d3f1032d11c0`: LFS SHA-256 `743011fcb08f5f1fdfa29b46cb4f8208c77b4e48cd01fdf02faa5f79de92e526`, 157,392,147 bytes. The available Git connection delivered the pointer, not its large object; the cloud browser was signed out. We did **not** read that packed original or use a historical ZIP. Instead we recreated the site from this commit's pinned source. The generated file is a separate Blender scene, with different bytes. It is not an Unreal screenshot, cooked asset or saved game.

Inputs are the specific upstream blobs in `source-pins.json`. `rebuild_source.py` requires actual contents of those small scripts, data records, and ordinary PNGs, not *any* packed .blend, old ZIP or existing LFS object. The script fails closed if the source pins, geometry heights, visual-map pixels, site register or reopened probe differ.

- Generate only Forge theme 05 with the source `kit.py`/helpers, including the correct original Landmark and Equipment collections. A local link points the Range assembly to that generated industrial library. The catalog's thumbnails/layout are not needed by the geometry read; their metadata are not reconstructed.
- Run the unmodified Range site builder with its supported `-- 05` selector; preserve its seeded botany, terrain, facade, shell, interior, annex, apron, Forge props, lighting, cameras and relative placement. This produced 859 scene objects before the contact fit. All 15 site-05 catalog entries match the archived site register, including counts/bounds.
- Run the unmodified contact surface generator. The 4,328,412-byte cast, plank and rut `mesh.f32` files each matched the respective archived LFS SHA-256. All nine generated finish maps matched archived pixels; all three model JSONs matched bytes. Original Git PNG bytes were used in the .blend, avoiding encoder differences.
- Run the original v7 mesh/rig via `Range/contact/lab.py`, skipping only the isolated lab image renders after saving the three packed mesh masters. Run unmodified `crossing.py` to install them onto the regenerated complete site. Reopen that file with unmodified `probe.py` in scratch.
- The regenerated baseline `proof.json` matched the archived report **byte for byte** (SHA-256 `a28068605142ef16d4b054386ae13d32a941f6cd3ac41b995cc0e29df57b8bc0`). On each master: 1,080,000 quads; max sampled vertex error < 0.001 mm. Across both 1.47 m side placements, 0 of 84 route rays blocked on each; at the deliberately obstructed position, 56 of 84 blocked. This validates these specified ray samples, not collision, movement or gameplay.

## Controlled changes
Start from the fresh **source-regenerated** receiving .blend. `make_candidate.py` imports the pinned R1 form operator, targets `05 / Tie-hole concrete.001` by coordinates, original stock material and bevel, and saves to a *new* path. The stored Standing camera and source lighting remain. The regenerated receiving scene had 871 objects before the test; the trial adds the one hidden boolean cutter, not an overlay/second wall. The sealed base has 31 facade objects and 2,928 pre-modifier mesh polygons. The R2 form operation re-profiles only the central 61 mm of the R1 cutter's shoulder; no new stock material, color or normal treatment. R1 is retained, not overwritten. New capture cameras and diagnostic overrides are added in memory only, not to either saved scene.

These are the exact observed local reference hashes; do not expect .blend serialization hashes to travel across rebuilds/cross-platform locations:

| File | Size (B) | SHA-256 |
| --- | ---: | --- |
| Rebuilt reading control | 152,787,539 | `4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e` |
| R1 in rebuilt receiver (held) | 152,778,972 | `1fd6f619f5447ab623ef6f7aac58337953ba1b7a9435deb2fe60b1f6eed0c104` |
| R2 in rebuilt receiver (held) | 152,779,572 | `0e53115d0ec36b99045117a5dd4acc9ba97eacb02a6714b08fc5d041ebcb824e` |
| R1 form module `junction.py` | | `2f69e9484caba953204d69be8de41322a0feee46eaefb1636972ce5df8bef170` |
| R2 module `r2_profile.py` | | `fb58c2bf0bec947d6d8e62d1dd5502ec99076c97516971c4f3ee745427b50e2a` |

## Reproduce without any 150 MB file
Requires Blender 4.3.2, a writable **new** scratch folder, and Python 3.12 + NumPy, SciPy and Pillow. The validating local run used Python 3.12.16 / NumPy 2.3.5 / SciPy 1.17.0 / Pillow 13.0.0. Existing output images, JSON or candidate files are never replaced by these instructions. Keep the import checkout private, as indicated by the repository; no publish/push command is required.

```sh
# From a local copy of the pinned sources plus the review-branch form and scene modules.
REPO="$PWD"; SC="$REPO/work/scene/relay-registered"; F="$REPO/work/dot/relay-entrance-035/r1"
Q="$(mktemp -d)"; BLENDER=blender
python3 -B "$SC/rebuild_source.py" --repo "$REPO" --out "$Q/input" --blender "$BLENDER" --threads 3
STOCK="$Q/input/generated/Range/contact/Relay.blend"
mkdir -p "$Q/form"
cp "$F/junction.py" "$F/r2_profile.py" "$Q/form/"
# Verify the form modules against the table before executing. Linux / GNU sha256sum follows.
(cd "$Q/form" && printf '%s\n' \
  '2f69e9484caba953204d69be8de41322a0feee46eaefb1636972ce5df8bef170  junction.py' \
  'fb58c2bf0bec947d6d8e62d1dd5502ec99076c97516971c4f3ee745427b50e2a  r2_profile.py' | sha256sum -c -)
BASE_HASH="$(sha256sum "$STOCK" | cut -d' ' -f1)"
"$BLENDER" -b "$STOCK" -t 3 --python-exit-code 1 -P "$SC/make_candidate.py" -- \
  --module "$Q/form/junction.py" --sha "$BASE_HASH" --output "$Q/R1.blend"
"$BLENDER" -b "$Q/R1.blend" -t 3 --python-exit-code 1 -P "$Q/form/r2_profile.py" -- --out "$Q/R2.blend"
"$BLENDER" -b --factory-startup -t 5 --python-exit-code 1 -P "$SC/capture_relay.py" -- \
  --stock "$STOCK" --trial "$Q/R1.blend" --out "$Q/R1-images" --modes site-right
"$BLENDER" -b --factory-startup -t 5 --python-exit-code 1 -P "$SC/capture_relay.py" -- \
  --stock "$STOCK" --trial "$Q/R2.blend" --out "$Q/R2-images" --reuse-stock-from "$Q/R1-images" --modes site-right
# Original oblique camera is an occluded control. This diagnostic writes only a JSON ray record.
"$BLENDER" -b --factory-startup -t 3 --python-exit-code 1 -P "$SC/capture_relay.py" -- \
  --stock "$STOCK" --trial "$Q/R2.blend" --out "$Q/R2-oblique-rays" --modes site-detail --measure-only
```

## Reading the evidence
**Right-context production frame**: previously unblocked first-person oblique, camera (3.20, −1.30, 1.55) facing (2.73, −0.11, 1.18), 28 mm / 36 mm horizontal sensor, near 0.02 m, 960 × 600. Optical distance to the chip is about 1.33 m; this is not the separate 0.61 m literal-reach form fixture. Keep actual High signal world, warm sun, work lights and Door spill, AgX Medium High Contrast at −0.38 EV. Cycles CPU, fixed 40 samples, seed 44, no adaptive samples, no denoising. This local Blender binary lacks the upstream build's OpenImageDenoise support. The grain is expected. No image-generation or post-render geometry was used. The exact same stock PNG bytes are reused only after verifying same scene SHA, Blender version, all recorded camera/render/light settings, independently recomputed ray list and image checksum. Raw output images and complete per-frame camera/ray data are separate from any annotated crops.

**Original 05 Detail**: (0.624, −1.783, 1.480) facing (2.203, 0, 1.390), original 37 mm. The mounted box covers the candidate from this direction; it is a negative control, not evidence of a visible improvement. The committed `Range/plates/05-Detail-final.png` is a real pre-contact archive and `Range/contact/plates/relay-Entry.png` a real later archive, **not** freshly matched before frames. V7 archived reference images are larger (1,440 × 900) and use their original cameras/sampling. Use the separate translated form fixture for registered neutral/left/right/grazing comparisons. The solver's local wood/terrain samples are unchanged and not promoted to approval by a wall test.

**Decision**: visual HOLD. The 1.33 m image is only registered evidence of a very local subtraction; most of the surrounding cast face keeps the inherited flat, regular treatment. Pixel differences outside the chip footprint must not be called zero, or attributed conclusively to one effect without a further control. No rights-cleared scanned reference, complete material/lighting calibration, Unreal import, path/collision/multiplayer readback or target-hardware result was generated here. An independent approval from Ben is still required before any candidate integration. Rollback is simply discarding the extra scratch candidates: neither the upstream receiving scene nor its original modules were modified.

### Observed native plate identities (this run)
- Reused stock full PNG: `f8532ba3e17cfb26db2457536cdd78eeac6e3a0a4c2c34384294035bface1ece`.
- Retained R1 full PNG: `6135c2576413401aa7b44d1893fccd90e8ad6d4416cbc861ea4a2b6df3078e59`.
- Held R2 full PNG: `e3e3a0d07677a96b8cb0d70a467e6474e36ee78b87077d67d92e40ff31fc31f4`.

`registered-results.json` includes the complete camera/lighting data, first-hit checks and differences for all three native frames. `measure_frames.py` recomputes them from the raw PNGs and frame metadata. In the conservative target region [458,248,495,348) of the 960×600 R2/stock pair, 611/3,700 pixels differed by more than 12 RGB8 channel codes; outside that box 129/572,300 did. Neither is a lighting attribution or an art-acceptance metric. The native image shows a short, irregular break beside the box, not a complete upgrade to the broader frontage. The right context and form fixture complement each other: the latter includes the higher-magnification/clay lighting checks; no extra complete-receiver clay pair was run. For the official record, only the canonical LFS bytes opened in a matching engine/build can resolve questions about that packed source.

