> **Earlier edition, retained for research.** Paths, command examples and review rules refer to the original distribution. Use the root README and Physical-Surfaces-031.md for v2. All releases require the integrated planner.

# 03.1 / Making the brick read in 3D

**A revision to the procedural tool hierarchy for an original 20-player FPS**

Open the packed Blender scene in the plates folder. Compare the original and revised clay images first. They use the same neutral material with no bump or color maps. Then compare the two directions of light on the revised clay. The dark bands should move. Finally inspect the colored wall, the pinned detail, the grazing view and the lighter mesh.

The cutout is 1.20 × 0.90 m from the left wing of the original depot. It retains the original 58 brick IDs, 12 damage records, one explicit pin and original running bond. Both scenes hide the hardware. The baseline wall continues around the inspected area. The revised geometry ends at the study boundary, so indirect lighting at the perimeter can differ. The study is a front surface. It does not replace the full module, its collision or the interior of a broken wall.

## Why the old generator passed a bad result

The earlier checks tested stable placement, depth signals, overrides and clearances. The original end product still put a flat rectangle behind every chip. Most of each brick had one normal, every front edge was cut the same way and the backing was a single plane 18 mm behind the wall datum. The shader could change the appearance of a missing piece without actually removing any material at its boundary. A test of the depth map alone could never catch that discrepancy.

**New gate before the material library.** A brick family meant to look uneven must survive an untextured review at the intended camera scale. Keep a smooth manufactured sample as a control. A polished tile or a precision panel deserves a different standard. Use measured or artist-approved ranges for the chosen stock and repair history. The numbers below describe this experiment.

## What the production evidence supports

- A [Battlefield 6 artist's New Sobek City portfolio](https://www.artstation.com/artwork/P6WE2n) describes making a separate wall kit from existing building textures. This supports reuse. The entry does not disclose the shading or mesh budget of each brick.
- An [earlier DICE environment breakdown](https://80.lv/articles/001agt-dice-behind-the-art-of-battlefield-and-battlefront), in the section about the castle's visual polish, describes sculpted brickwork, height and normal baking, parallax, separate brick geometry on corners and masks controlling wear. The example is from Battlefront II. It shows how to divide visual work across representations.
- [Rosen Kazlachev's mortar study](https://80.lv/articles/creating-mortar-covered-bricks-in-substance-designer) treats the bricks, joint filling and mortar layers separately. It also describes large, medium and small damage. [Eymen Akmaz's aging study](https://80.lv/articles/how-to-create-realistic-aging-brick-wall-material-using-substance-3d-designer) demonstrates irregular units and a height-based mortar blend.
- [The glTF specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) defines tangent-space normals, units and texture semantics for the exchange asset.

All generator inputs here are original synthetic controls or the project's earlier study data. No Battlefield textures or meshes were used. Nothing in these sources establishes the exact rendering method of the wall the player remembers.

## How to insert the work into DOT

These are proposed substeps inside 03.01, 03.03–03.09, 03.12 and 03.13. DOT should assign one bounded change per worker, using the prior approved fixture and the same light rig. Each step below gives a concrete reason to stop.

| Order | Owner | Work product | Evidence and rejection rule |
|---|---|---|---|
| 01 | E | Brief with a brick type, era, condition and repair history | Require an elevation, calibrated side profile and two light directions before claiming fidelity to a real wall. Link R01, R03, R04, R05, Q06 and R07. |
| 02 | F | Reference crops and a hidden comparison area | Match scale, camera and exposure. Exclude images with unknown scale from numerical estimates. |
| 03 | A | Bond, pitch, clipped faces, row offsets and protected zones | Compare host keys and clear opening against branch 03. A lost pin blocks integration. |
| 04 | B | Shared construction history | Pick continuous regions for one laying run, damp area or repair. Keep the broader field continuous across brick edges. A random tint per cell cannot define a repair. |
| 05 | C | One dry-set course | Fit each unit's setback, tilt in two axes and course drift. Inspect the top silhouette and junction with a jamb. Freeze the gameplay envelope separately. |
| 06 | C | One uncolored face | Bow or cup the face, then add twist and broad pressure marks. Fit and subtract a plane to identify a tilted flat rectangle. |
| 07 | C | One edge and one end | Vary corner radius, arris width, rough cut and small deviations along the bed. Review the highlight from both directions. Reject perfectly continuous manufactured bevels for this stock. |
| 08 | D | Wear events | Transfer the earlier chip shape in the edge frame. Test a cut with the bump node disabled. If the event should cast a shadow, require a real geometric change. |
| 09 | D | Brick surface variations | Add intermittent flaking, directional tooling and sparse shrinkage. Keep some quiet faces. Reject identical comb marks, noise everywhere or a fixed crack motif. |
| 10 | C | Mortar without color | Vary recess, shape a trowel stroke across multiple joints and let residue ride over selected edges. Check voids and ensure the bed cannot appear through the middle of intact units. |
| 11 | A | Owner and transition masks | Derive masks from relative heights. Keep the mortar contact, exposed interior and mineral inclusions separate from object identity. |
| 12 | F | Neutral renders | Compare under fixed left and right keys, face-on and along the wall. Inspect contact and shadow breaks before adding color. |
| 13 | B | Fine features | Vary density and orientation by stock. Use pits and inclusions with matching response and local relief. Reject a second noise layer that repeats an existing frequency. |
| 14 | D | Surface response | Apply firing tone, exposed interior, roughness, mineral color and broad weather independently. No permanent cast shadow belongs in base color. |
| 15 | E | Projection check | Check both front and side flanks. Switch stretched areas to object-space detail or a separate side projection. Confirm compression and texture orientation after import. |
| 16 | F | Repetition test | Compare several square-foot windows aligned to the same bond phase. Look for repeated landmarks and raw noise hiding a repeated silhouette. |
| 17 | E | Lighter representation | Fit a mesh, bake residual normals and record average and worst losses. Add vertices where large differences survive. Reimport the exchange asset and render it. |
| 18 | F | Play-distance evidence | Capture near-wall motion, an oblique approach and a moving target against the wall. Compare visibility, mips, cost and collisions in the intended renderer. Hold production until this is reviewed. |

**First reusable primitives to extract.** A single bowed clay face with an independent edge profile. A joint section with a width, recess, edge overlap and tooling direction. A shallow chip with a position, handedness and support. A sparse inclusion patch with linked height and reflectance. Test these in isolation before combining them. This experimental implementation still groups several operations in one generator.

**Order of control.** The level designer owns the clearance. The author owns explicit damage locations. The placement rule owns remaining edge events. A shared wall field governs broad variation and an individual brick key governs local variation. Fine detail can never change a gameplay obstruction. The experiment keeps the source events but reshapes their support to meet the uneven edge. The parent coordinates stay fixed. The exact lowest surface point is free to move.

### How to avoid a repeating surface at production scale

For the next integration, make a small set of reviewed face shapes for each clay stock, with reusable borders and corner returns. Test the same base material on all of them. Give each placement a persistent choice of shape, a valid orientation, modest rotation and a constrained seating depth. Derive broader repairs, staining and moisture from the wall or world coordinate frame, where they can cross unit boundaries. Only apply details appropriate to each material. A face that was wire-cut should carry coherent directional marks.

Make a four-meter trial with two independent passes. First, apply a common material and vary the geometry. Second, freeze that geometry and vary the finish. Repeat the first 1.2 m panel unchanged at the other end as a deliberately bad control. Include a reviewer who has not seen the seed map. If a reviewer finds the repeat from a sprint camera or identical damage becomes a navigational distraction, correct the cause before scaling. This kit demonstrates one unique patch and does not test a full modular street.

## Measurements from this run

The sculpt uses a continuous, single-valued front surface sampled every 1 mm. The source signals use four samples per mm in each axis. Large edges, mortar and deformation are geometry. Finer variations use a bump input and procedural side detail. Because this is a height field, it cannot form true overhangs, undercuts, open holes or free silhouettes around a corner. Those require separate geometry.

| Measurement | Result |
|---|---|
| Median absolute tilt from the wall plane | 1.44° |
| Median interior span after subtracting each brick's best-fit plane | 2.39 mm |
| Interior spans, smallest to largest across 58 visible units | 1.08 to 3.80 mm |
| Median span in the original ideal planar interiors | 0 mm |
| Three lower square-foot windows | 2.58, 2.19 and 2.72 mm |
| Three upper square-foot windows | 2.52, 2.36 and 2.29 mm |
| Median absolute correlation across the 15 pairs of windows | 0.088 |
| Changed visibility to one narrow beam when reversing its horizontal direction | 7.57% of tested sites |
| High-resolution front surface | 1,080,000 quads, equivalent to 2,160,000 triangles |
| Reduced front surface | 14,470 vertices and 28,508 triangles |
| Absolute front-depth error at source vertices after reduction | Median 0.246 mm, 95th percentile 0.951 mm, maximum 2.596 mm |

The span is the 95th minus 5th percentile in a region that starts 12 mm inside the visible brick rectangle. It excludes tilt but can include face wear and surface deposits. Windows are 304.8 mm squares separated by 400 mm horizontally and vertically so the running bond lines up. Correlation uses only comparable interior samples. These tests can reveal literal repetition. Unstructured noise could also pass them, so a blind art comparison remains necessary.

The light test uses bilinear interpolation and a single ray direction, with a perimeter removed and a small bias to limit self-intersection. It estimates geometric blocking. The rendered key has a finite angular width and the sky provides fill. Use the images to judge perceived shadows.

### Mesh transfer and limitations

The reduction starts with a sparse lattice and places more vertices near the largest height errors. The initial 2 mm candidate spacing left a maximum error of 5.544 mm. Three refinement passes on the 1 mm grid brought this down to 2.596 mm with 488 additional triangles. The measurement compares front depths at the sculpt vertices. It does not bound the actual error everywhere between samples.

The GLB embeds 2400 × 1800 base color, roughness in the green channel of the metallic-roughness texture, and tangent-space normals. A total of 4,498 of 4,320,000 normal samples needed a grazing-angle clamp. The new mesh lacks the Blender-only side-grain shader. The lighter candidate merits an oblique and motion review. It is a single-sided close-up study with no thickness, collision, LOD chain or seamless border. A 98.68% reduction in triangles has no guaranteed relationship to frame time. For repeated walls compare this approach against shared materials, sparse relief geometry, baked normals and selective geometry at silhouettes.

## Files and reproduction

- The plates folder contains the saved Blender master and ten matched renders. The two main cameras use perspective. All comparison images are 1440 × 900 with 48 Cycles samples and a fixed exposure.
- The data folder contains the original scene and production study records. The root recipe is the earlier stamp definition. The root preset is the surface experiment.
- The relief folder contains the 1 mm mesh grid, per-brick records, elevation and ownership mask. The three other master textures are packed into the Blender scene. Use the extraction script below before rendering the raw master from code.
- Elevation is linear unsigned 16-bit. Decode the normalized signal as 40 × value − 20 mm. Positive displacement points toward the viewer. The residual micro map is 3 × value − 1.5 mm. PNG rows begin at high Z. The mesh file begins with two little-endian unsigned 32-bit dimensions followed by rows of little-endian float32 samples from low Z to high Z.
- The transfer folder contains the self-contained GLB and measured errors. The profile JSON provides every per-brick result and all 15 window comparisons.

Tested using Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Blender 4.3.2. From the extracted folder, create a separate fresh run and compare the results. Generation takes several GB of working memory. The default 1 mm mesh and four samples per mm are required for the transfer script.

```sh
python skin.py run01
python diagnose.py run01 > run01-profile.json
python transfer.py run01 run01-transfer
blender -b --factory-startup -t 8 --python-exit-code 1 -P views.py -- run01 1440 48 review01 save main clay clay-right close grazing
```

To render the packaged versions from their original inputs, run the commands below. Use a fresh destination for renders. The extraction script writes only the missing packed maps and refuses to replace a different file.

```sh
blender -b plates/relief-patch.blend --python-exit-code 1 -P unpack.py
blender -b --factory-startup -t 8 --python-exit-code 1 -P views.py -- old 1440 48 review02 main clay close grazing
blender -b --factory-startup -t 8 --python-exit-code 1 -P views.py -- relief 1440 48 review02 main clay close grazing clay-right
blender -b --factory-startup -t 8 --python-exit-code 1 -P views.py -- transfer 1440 48 review02 main
```

The transfer view reads the provided transfer folder. To compare a new export in the same setup use a separate project copy, with that new export and its results in the transfer folder. The generator is tied to the specified crop and wall coordinate system. It is an offline prototype. No automated DOT session, Frostbite, Unreal build, frame budget or multiplayer test has been verified.
