# G60 · Relay control-box mounting step under the sill

**Held: a one-light Blender study, not an adopted scene.** The local mounting
step reads better in the adjusted finished view, but the same change brightens
and warms the adjacent wall significantly. Keep the stock key for production
until a wider receiving view and another person judge this tradeoff. There is
no Godot render, collision change, new geometry, asset, prop, material or map.

## What was found and changed

The test uses the existing LIFT/STOP housing and dark rear mounting flange on
the cast panel below the window sill. They are separate visible faces, but the
stock reach shot leaves their dark finishes at nearly the same low tone. The
stock Sun's center ray from the right enclosure side hits a fir about 9.04 m
away; from the rear flange it hits existing window trim about 0.20 m away.
The front zinc face has a direct path. The neutral clay view already shows
real physical form, so do not mistake the stock finish's dark merge for an
absent backplate.

Only the existing Sun's azimuth was changed, from +55.64° to +32°. Elevation
(about 20.92°), power, color, angular size, world, five light objects, exposure,
materials and all mesh data stayed the same. At +32° the two protected
right-facing witnesses have a direct center ray to the sky with a positive
normal cosine (about 0.495). The fixed near-normal 0° control gives that face
zero direct cosine even with a clear center ray. At the oblique camera the
−32° reverse diagnostic puts the same side away from the key instead; no render
comparison changed geometry to exaggerate this effect.

At the matched right-context reach pose, the rear-flange/side sampled
display-encoded luma medians move from **6.65/7.79** stock to **30.12/24.63**
adjusted, out of 255; the front-on wrong-key control gives **21.84/17.42**.
The adjacent wall rises from **95.14** to **140.16**; the wrong control is
**138.88** on that same wall. The main box edge is **27.42** adjusted versus
**13.72** front-on, even though the walls have nearly the same local tone.
So the effect is not just a higher exposure. The switch text and shape remain
readable in the matched finished still. In clay, the adjustment raises side
illumination and puts a distinct cast band under the sill, but compresses
the flange-versus-side gray-step contrast; it does not improve everything.
The matched grazing finished reversal darkens the flange from 17.42 to 2.93
and the main side from 18.06 to 8.21 while the adjacent wall actually becomes
slightly brighter (141.51 → 146.37), again showing a directional effect.

## Evidence and replay

- **Exact input:** source-rebuilt Relay stock SHA-256
  `4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e`
  from pinned source `be942a2dde57232413cd92770fc3d3f1032d11c0`, not the
  archived LFS blend or a geometry candidate. Stock bytes remain unchanged.
- **Actual renders:** Blender 4.3.2 Cycles CPU, 2 threads, 544×340, 32 samples;
  no denoiser. Reach pose (3.2, −1.3, 1.55) m, about 1.3 m to the junction,
  is the same prior registered right-context eye-level view, not a gameplay
  capture. Same off-normal grazing camera for adjusted/reverse. Six native
  reach frames (stock/adjusted/wrong, each finished/clay) plus four grazing
  frames (adjusted/reverse, each finished/clay). Clay is a neutral diffuse
  material override only; its primary/source light stays the keyed scene.
- **Protected state:** same native geometry fingerprint of 4,038 mesh
  instances and six authored assembly meshes/material slots. All selected
  camera first-hit objects/faces/points stay identical with the lighting
  cases. No gameplay file touched; no movement/collision/playability
  assertion follows. `evidence-final/result.json` pins all sources, cameras,
  light settings, probes and raw rendered image hashes. Pixel records
  in `evidence-final/pixel-samples.json` are 5×5 display samples, not radiance.
- Early setup under the optional denoiser stopped because this installed
  Blender lacks OpenImageDenoise. That diagnostic log is not credited.
  The completed comparison uses the same 32-sample, undenoised pipeline for
  all views, with native images untouched in the evidence directory.

```sh
blender -b /path/to/exact-source-rebuilt/Relay.blend --disable-autoexec -t 2 \
  --python-exit-code 4 -P render_probe.py -- --out /path/to/new-output
python3 -B read_pixels.py /path/to/new-output
```

This is supporting evidence for physical junction inspection, not a
`gate.j_inspect` receipt. No human approval, global light adoption or
shipped-quality claim.
