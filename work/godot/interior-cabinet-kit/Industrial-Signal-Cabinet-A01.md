# Asset fit card: Industrial Signal Cabinet A01

**Status:** Self-contained environment-art candidate. Verified in standalone
Godot 4.8 and test-fit in source-rebuilt Relay 05; not installed in the game.
No gameplay, collision, release, or surrounding map edits are attached.

## Package and scale

- **IndustrialSignalCabinetA01-Kit.zip**, 16,533,597 bytes, SHA-256
  255a85dbca229437476b24f4366814283ab6ea96cb7b651660cda47f135b1c71.
  Its Blender master, embedded-PBR GLB, optional Godot wrapper, and
  isolated verification files are separate from this text-only Git record.
- Floor-centered root at (0,0,0), one unit per meter. Blender +Z up
  and −Y front; Godot +Y up and +Z front. Godot AABB (−0.565,0,−0.409) to
  (+0.565,2.260,+0.580) m, or 1.130×2.260×0.989 m (W×H×D).
- Feet at X ±0.484 m, Y=0, Z ±0.345 m. Top conduit interfaces at
  X ±0.408 m, Y=2.260 m, Z=0; room-specific risers are excluded.
  Front datum Z=+0.580 m. A 0.9 m front access band is only an art placement
  suggestion, not a gameplay adjustment or regulatory clearance.
- The GLB is relocatable. Godot wrapper path:
  res://art/kit/signal_cabinet_a01/IndustrialSignalCabinetA01.glb
  (preserve that folder or update its reference). The wrapper adds sockets
  only. Collision is a receiving-project decision.

## Build and caveats

96 editable master parts/groups: 2 mm pressed front skin, 1.5 mm formed
side panels, actual returns and hardware, 2.5 mm plinth corners, and four
6 mm bearing plates; plus the original nearby center cabinet gauge faces,
grille, lamps and editable CTRL 05 label. Native Relay fit replaces only
the center shell and face primitives. Surrounding fixtures, route, dials,
grille, lights and floor are unchanged. Blender test location is
X=0/Y=8.680/Z=0 m, not an assertion about Godot map route coordinates.

The original Blender shaders remain editable. The portable GLB embeds
native 2K base color, tangent +Y normal and emissive textures, and
linear R=AO/G=roughness/B=metallic. Procedural bakes are not photo scans or
scene-light bakes; the portable material uses stable per-piece random
variation, not bit-for-bit Blender grain parity. Godot supplies a tangent
basis and verifies all baked channels. One portable render surface,
20,544 LOD0 triangles; no manual LOD1 or target-GPU evaluation.
[Commercial enclosure](https://www.rittal.com/uk-en/products/PG20231215SCH101/PG20240111SCH301/PRO70035?variantId=8815000)
and [formed plinth dimensions](https://www.se.com/us/en/product/NSYSPF8100/front-rear-plinth-panelset-sfn-spacial-sf-spacial-sm-for-electrical-enclosure-w800mm-plinth-h100mm/)
were scale references only. No supplier mesh or imagery is in the kit.

## Exact receipts and replay

- Source-rebuilt Range/contact/Relay.blend:
  4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e
  (source revision be942a2dde57232413cd92770fc3d3f1032d11c0, not archived LFS bytes).
- Editable master SHA:
  a9e1003abae8e06c0bf3dc92bb8a617f59841a413fb14088b013c3a4bed3ca6c
- Embedded GLB SHA:
  788817101fbf6c3c7b06a4accc6cbe878d92ad5f2b0c42684a25fdb36fe2e6ae
- Native Godot import/feet receipt SHA:
  ceaf1ca98ed2ddaedee9ba81a7e178b239dfb325c41ee672bcae6728a92b6495
- Atlas receipt SHA:
  4da02a7682e6c2e26dfc409611450dc54e546994605f92438f911986ae3afe91

Native shot matrix: 12 paired style/pose/stock-candidate-float images plus
three matched low contact checks, fixed original scene lighting.
Stock shows the blank toe; modeled plates seat at 0 mm and the +32 mm
floating control visibly separates. Twenty unchanged slab samples and
unchanged meter/grille first-hit witnesses are recorded. The Godot 4.8
import separately verified actual triangle contact at all four markers
to <1e−8 m and zero runtime colliders.

Generation entrypoints: cabinet.py (two-component Relay fit), low_contact.py
(evaluated clay footing), verify_evidence.py (raw PNG and floor readback),
make_master.py (standalone editable extraction), bake_export.py (native
two-thread packed PBR and GLB), atlas_check.py (embedded byte and physical
normal readback). Requires Blender 4.3.2 with Cycles, the standard glTF
exporter and NumPy; image readback uses Python with NumPy + Pillow. No
network dependency; local verification only.

In the unpacked kit, native Godot checks:
    godot --headless --editor --path . --import
    godot --headless --path . --script check.gd -- ./godot-proof.json

These are offline Blender renders and an isolated Godot import, not new
gameplay evidence or a substitute for human art review.
