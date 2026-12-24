# A-ARCHITECTURAL_TRIM-002 · Painted plaster ceiling cove
Original 2 m editable Godot architectural trim, intended for a contemporary apartment or small office. The physical shallow toe, two shadow lines and the concave plaster sweep work under opposing light without maps. The profile is deliberately restrained; no peeling/damage effect is intended. This is one architectural-trim candidate, not three separately counted assets.

## Manufacturing/placement contract
Godot 4.8, metres, +Y up, +X along run, +Z into room. Origin at lower-left/back. Bounds **2.000 × 0.184 × 0.152 m**. Place at y=2.816 m under a 3 m flat ceiling, with back plane at z=0. Requires a wall and ceiling; these do not ship as part of the trim. No collider: overhead, nonstructural applied finish. Provision 1.116 m extra nominal clearance above a 1.70 m body at this datum. One material slot/draw surface per active mesh. Editable parametric script and text scenes are the production meshes/sources; no frozen binary duplicate. No new donor textures.

* **PF_URB_Ceiling_Cove_2m_002.tscn**: 2 m straight (156 near / 116 far triangles). Straight exposed flat cap is an inspection/concealed-joint detail; don't leave these saw cuts on a visible free end. Disable coincident caps on joined ends. Adjacent straight modules may advance 2 m exactly, no user texture remap.
* **PF_URB_Cove_InsideCorner_Test_002.tscn**: native editable 90° inward miter example. The incoming uses inside_right, no right cap; the returning uses inside_left, no left cap, mirror_run_uv true and a −90° Y rotation at x=2.000. This physically bisects both profiles and keeps the 2 m scan phase. The enclosed seam spans 40 distinct welded positions near, 30 far. No two hidden caps render on top of one another.
* **PF_URB_Cove_Finished_Stop_002.tscn**: choose this option where the right end is exposed. The molding sweeps 90° back into the mounting wall instead of ending as an extruded saw cut. Near/far 764/284 triangles, same 2 m envelope. No flat duplicate end face at the hidden joint. For mirrored placement use an appropriately rotated/handed assembly; do not assume a negative-scale scene will preserve winding.
* **Visibility**: near/far transfer 10 m. BVH sampled actual mesh drift max 1.595 mm (straight), 5.180 mm (formed). Projection estimates for camera-centred 1920 px/90° horizontal FOV at 10 m: 0.153 / 0.497 px; these are not GPU performance or temporal flicker measurements.

## Shared dependency and provenance
Use the unchanged registered **K-PLASTER-001** material: Poly Haven Painted Plaster Wall, by Amal Kumar, CC0. Original source package, exact material, base colour / GL normal / roughness / AO and four import-sidecar hashes are specified in plaster.lock.json; 2 m material pitch. Native resource path res://MAT_URB_Plaster_Painted_001.tres. Do not substitute a flat or differently-scaled donor if unavailable. Normal-only scan microdetail does not imply extra plaster-aggregate displacement. The profile/stop/miter depth is actual hidden-surface-removing geometry, not parallax. Material use in the companion lights is not a GPU shader equivalence claim.

## Cold reproducible non-overwriting acceptance
Create only a *new* receiving folder. Supply the already authorized original material review archive from its durable private store. From this candidate directory:
```sh
python source/stage.py cold /existing/path/Map001-K-PLASTER-001-review.zip
mkdir -p receipt preview
godot --headless --editor --import --path cold
COVE_OUT="$(pwd)/receipt" godot --headless --path cold -s res://qa.gd
blender -b --python source/lod_probe.py -- receipt
python source/uv_metric.py receipt
for mode in solo fit stop rake; do blender -b --python source/render.py -- "$(pwd)" "$mode"; done
python source/build_preview.py preview
```
First running the staging command on an existing target intentionally fails. The clean Godot native gate tests actual exported vertex arrays, full-size bounds, winding/degeneracy/UV/tangents, hidden caps, smooth/flat silhouette control positions, exact four-map loading, 2 m straight / 90° miter geometry + UV phases, 12 mm positive gap and incorrect UV orientation negatives, finished corner state and both LODs. The scored receipts were produced twice in independently staged directories with byte-identical native geometry records. Six native readbacks are reproducible validation intermediates used to render, not mandatory source or alternate production assets.

## Developed free-end UVs
The 90° terminal is one continuous developed UV island, not a separate planar projection per band. It shares the straight strip’s exact first meridian and uses the original 2 m scale. The previous arc-length-per-row wrap measured a 3.62 aspect ratio at the 95th percentile of exposed near terminal area. The final area-weighted local/global development reduces this to **1.63** (whole visible profile 1.18, straight 1.00), with 0 reversed chart triangles. The low-frequency mottling and existing scan were not retouched. Some curvature distortion remains; max 2.09 on a small portion of the near stop. The full proof compares the actual native triangles and their UVs, not normal-map appearance.

To edit the source profile, recook the small UV chart from engine measurements; do not hand-stretch the scan. After a cold stage with a compatible profile:
```sh
COVE_PROFILE="$(pwd)/receipt/return-profile.json" godot --headless --path cold -s res://dump_profile.gd
python source/cook_stop_uv.py receipt/return-profile.json /new/path/cove_return_uv.gd /new/path/uv-cook.json
```
Install the recooked text chart alongside cove_mesh.gd, repeat the clean receive and inspect matched finished/clay views. Unmodified sources and the pinned final geometry reproduce the shipping chart byte-for-byte with recorded NumPy/SciPy. The packaged chart is only a small UV-metre table for the editable parametric geometry; no converted/encoded mesh or texture is stored in it.

## Evidence and limitations
01 vs 10 tests a cut termination versus a returned one, identical camera and lights. 02 and 11 are the corresponding clays (normal/colour/roughness maps disabled). 03 deliberately collapses both rebates and concavity into a flat chamfer. 04/05 opposing light, 06 native wire, 07/08 exactly fitted vs a deliberate 12 mm miter error, 09 from a 1.55 m eye, 12 shows returned end with a neutral wall and ceiling. 13 is the same wall/camera as 12 with a raking side-window; 14 is the installed end from a 1.55 m eye under that same key. All images are native Godot mesh readback rendered by Blender 4.3 CPU/Cycles, 704x448, 72 spp, not concept imagery, native engine frame-buffer pixels or a complete apartment image.

Detached cold material/mesh and construction tests only. No hardware GPU, final-map placement, dynamic lighting/shadowmap/UV2 bake, GPU/target frame timing, third-party game comparison, or full asset-library visual gate was measured here. This is a candidate (VALIDATING), not an automatic ≥90/100 approval or integrated game-release asset. No collision, gameplay, map layout, shared-scan or main-branch changes.
