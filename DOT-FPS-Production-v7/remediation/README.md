# Freight A · Yard repair and route review

**DOT v7 · 03.5 · Layout A only**  
The 1,200 mm service door stayed the same width. Moving the rear load into line with the front stack and narrowing the service crates increased the widest straight strip through the bay from about 286 mm to 722.5 mm. The guards and cargo now define the two edges of that strip. A straight approach down the middle of the door still reaches the load.

Open [the offline review](Depot-Remediation.html). Compare **10 · Service aisle**, then **11 · Leaving service**. Switch to **Route clearance**, try a test width of 680 mm, then 800 mm. Repeat with **Door centre** selected. Under **Parts register**, use the service preset to find the six profiles or search for `End board.036` to find the right edge of the service path. Use **Export filtered CSV** to carry a selection into a review.

- [Service approach sheet](Freight-A-Clearance.png) shows matching inbound and outbound camera positions.
- [Exterior sheet](Depot-Remediation.png) compares the drain, service door and pipe outlet.
- [All parts](Parts.csv) contains the union of both scene inventories. [Group totals](records/report.json) and [straight lane measurements](records/routes.json) include the saved file identifiers.
- The 32 PNGs in [plates](plates) are the full-resolution sources. The viewer embeds compressed WebP copies. Views 15 and 16 start one build earlier, before the window rebuild. The other 14 comparisons and the part register use the window build as their baseline.

## What fits

| Bay | Door width × height | Previous straight strip | Repaired straight strip | Repaired strip, world X | Limiting parts |
|---|---:|---:|---:|---:|---|
| 03 · Freight | 2,000 × 2,400 mm | 758.0 mm | 1,083.5 mm | 5,011.5–6,095.0 mm | Base fold and End board |
| 04 · Service | 1,200 × 2,200 mm | 286.0 mm | 722.5 mm | 9,611.5–10,334.0 mm | Base fold.008 and End board.036 |

The conservative check uses evaluated object bounds from the reopened Blender files. It selects directly visible mesh, lettering and curve objects overlapping the route from Y = −1,500 to +5,500 mm and Z = 20 to 1,800 mm. X increases towards the right on entry. Each part excludes its projected X interval for the full route. The widest remaining interval gives a straight strip common to every station. A transverse fence removes all strips. A 30 mm post down the best line splits the strip in both bays and both revisions.

A **680 mm illustrative width** on the best line leaves 21.25 mm on either side at the limiting edges of 04. An 800 mm strip is 77.5 mm too wide for that same check. This is a sensitivity test. No player dimensions have been approved. Bounds can include empty space and the line cannot bend. The method omits floor contact below 20 mm, swept movement, animation, headroom above the sampled band, weapons, collision response, the back wall beyond the test and network play. The visible box test can flag risk even when a curved route might fit.

At the opening, the independent fit check recorded 528 rays per bay, with 252 clear and 276 blocked as expected in each. All 15 sampled sill screws remained seated. Those short rays end 60 mm beyond the near or far face and cannot answer the cargo question. Across the four kit seams, 3,404 paired samples have a maximum measured separation below 0.00048 mm. The 12 masonry skins and 34 objects in the collision collection retained their sampled controls. The collection includes construction cutters. The scene contains 56 packed images and 4,804,382 stored mesh polygons. The polygon count includes hidden geometry and excludes the cost of evaluated modifiers.

## What changed in the yard

| Area | Construction and surface work | Check next |
|---|---|---|
| Forecourt | 190 paving panels with joint returns, broken edges and five 1,000 × 200 mm drain recesses. Each has seats, bars, crowns, channel edges and a catchpit. The stripe and tire marks follow the paving. | View 01 shows the paint at the joint. View 13 removes the finish. Check the grate silhouette at a low grazing angle and under motion. |
| Water | Six authored water levels yield 19 separate film objects and 22,528 quadrilateral faces. Wet cells follow the sampled paving. Flattening the reference to −18 mm yields zero wet faces. | Water is a static mesh selected from cells with a submerged corner inside a basin. Its edge can extend into the paving. Check the contact line in motion. There is no flow simulation. |
| Service lining | Six new atlas assignments cover left and right cores, lips and boots. The freight equivalents retain the measured geometry, placement and finish. | Compare 02 with 14. Check the protected steel edge behind the yellow boot and look up each receiver independently. |
| Bay interiors | Added panel returns, guard straps, rails, overhead fittings, numbered timber faces and hardware. Aligned the loads on the right. | Compare 05 and 10–12. The outward view still has a sparse horizon. Test the bright doorway against player silhouettes and finish the opposite yard before relying on that angle. |
| Bollards and pipes | Four shaped posts with separate base hardware, caps and bands. Added outlet shoes, fittings and supports. | Compare 04 and 07. The damage and paint fields have separate recipes. Check the match between each dent and rub before reuse. |
| Roof, signs, lamps and context | Folded canopy seams, vent returns, fixture cages, electrical housings, shutter guides and cabinet hardware. | Review 03 and 06–09. Check the light unpowered and verify repeated equipment from reachable positions. |
| Dispatch | The frame, upper glass and office trim retain the window rebuild. The office gains small props. All 352 sampled first surfaces passed after reopening. | Compare 15–16 against the older detail build. The pane reflection is approximate and the upper pocket is shallow. Inspect the window laterally and keep it closed to traversal. |

The five additional packed images are generated by the supplied scripts. The yard color and stock color maps use sRGB. The stock data map carries roughness, metallic response and bump height. The yard data map carries roughness, coat weight and bump height. The aggregate detail map is read as data. The five generated map files matched the packed bytes when regenerated in the working environment.

## How to read the census

The earlier scene contained 3,728 names. The repaired scene contains 7,529, including 19 secondary helpers. The register has 8,024 rows because 495 old names are absent in the new build.

| Classification | Count | Reading |
|---|---:|---|
| Added | 4,296 | New names. Inspect for replacements and renames. |
| Revised | 528 | 498 finish-only records and 30 with placement or scale changes plus a finish change. |
| Unchanged | 2,705 | Matching local shape, world transform and finish signatures. |
| Removed | 495 | Each name requires a replacement or a reason for retirement. |

A retained name did not acquire a new local shape signature in this pass. New shaped pieces are represented among additions. Counts give each named object one row regardless of size. They cannot measure visible coverage or visual quality. The census records selected geometry arrays, modifiers, transforms, UVs, slot assignments, shader properties, links and packed images. It is incomplete for some procedural graphs, curve edits, font properties, drivers and evaluated modifiers.

## Review in DOT

Run commands from the extracted project root with Python 3.11 or newer and the dependencies in requirements.txt. Ordinary verification needs neither Blender nor a network connection. Node.js is optional for the viewer logic test.

```sh
python -B verify.py
python -B remediation/bridge.py
python -B remediation/paths.py
node remediation/check.cjs
python -B dot.py --inspect yard.qa_interior
python -B dot.py --inspect yard.qa_lining
python -B -m remediation.bridge --draft lining > ../lining-review.json
```

The 20 family tasks in [Parts-Integrated.json](../plans/Parts-Integrated.json) wait for the saved fit and approach checks. The kit review waits for all 20 plus the existing repetition review. Each task has six checkpoints covering intake, contact limits, stock, installation, finish and independent challenge. The examples stay on **HOLD**. None of the included comparisons grants a production decision.

1. Keep the review folder separate from the distribution. Use the live planner to generate the normal receipt when eligible. The family ledger is its evidence file. Preserve the pinned scene and baseline, exact part names and fingerprints.
2. Give every current name an action of `retain`, `add` or `revise` consistent with its delta. Supply a basis and evidence group. For a removed name specify one or more current replacements in the family, or the single value `retired`, and explain why. For the lining review name the corresponding freight part and explain its relationship to each service part.
3. Each group supplies the same family, a review note and six distinct image captures keyed by `before`, `candidate`, `neutral`, `raking`, `installed` and `counterexample`. Each capture record needs a path relative to the state folder and a SHA-256 digest. A group may cover several instances visible in the evidence. The validator checks file content, readability and repeated decoded pixels within a ledger. Independent review must establish what the images actually show.
4. Match the author and independent reviewer to the receipt. Use `ACCEPT` only after the human decision. Run the attached omission, water or lane challenges and the local trial. A complete ledger still requires the ordinary checks, versioned input, evidence and reviewer decision in the [planner procedure](../README.md).

## Reopen and reproduce

The packed **Freight-Repaired-A.blend** is supplied separately. It opens on its own in Blender 4.3.2. To verify without modifying the distributed records, put the scene beside the extracted project folder and run the first command. The optional second command checks the earlier **Freight-Window-A.blend** from DOT-Window-Workshop.zip.

```sh
python -B remediation/verify_scene.py ../Freight-Repaired-A.blend
python -B remediation/verify_scene.py --baseline ../Freight-Window-A.blend
```

For a new build, work in a disposable copy. The generator requires the exact earlier window scene. Set WINDOW to its absolute path before running these commands. The scripts use Blender 4.3.2, Bash, ImageMagick 7 with WebP, the DejaVu fonts and the Python requirements. Allow several GB of RAM and space for the scene, maps and renders.

```sh
cd remediation
python -B bake.py
python -B finish.py
bash compress.sh
bash rebuild.sh "$WINDOW"
bash views.sh "$WINDOW" before
bash additional.sh "$WINDOW"
bash corridors.sh "$WINDOW"
python -B publish.py
bash board.sh
bash route_board.sh
node check.cjs
```

The rebuild refreshes the candidate measurements and ordinary after views. The two historical window before images are retained in the package. For an exact scan of an existing candidate only, put a working copy named Freight-Repaired-A.blend in this directory and run `bash measure.sh`. This overwrites the working records and CSV. Preserve the originals. Regenerating a Blender file can change its digest. Compare all resulting changes, update any fixture-specific expectations and rebuild the exports before considering a new revision.

From the project root, regenerate the versioned planner snapshots in order with `python -B response/export.py`, `python -B history/export.py`, `python -B junction/export.py` and `python -B kit/export.py`. The Node check uses a small stand-in for browser controls. It checks the viewer logic and leaves live layout, touch gestures and browser downloads for interactive inspection. Keep layout B separate until its own saved file, probes, collision and target build have been tested.
