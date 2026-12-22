# Freight A · Forge

[Visual review](Review.html) · [Updated depot](Freight-A-Forge.blend) · [Asset library](Forge-Library.blend) · [Ten assembly studies](Assembly-Studies.blend) · [Asset manifest](Modules.csv) · [Part accounting](Ledger.csv)

**03.5, layout A.** The working file builds on [Mill](../Refinement/Freight-A-Mill.blend). Mill, the original brickwork and the planner approval state are preserved. The new outputs use Blender 4.3.2. All are self-contained Blender files.

## Using the resources

Unpack [Industrial-Library.zip](Industrial-Library.zip) into a folder of its own. Keep Forge-Library.blend and blender_assets.cats.txt together. In Blender, add that folder under Preferences → File Paths → Asset Libraries. Select the library in an Asset Browser and look under DOT. Alternatively, use File → Append → Forge-Library.blend → Collection and select a named module. Each of the 60 collections has a preview, a role, a site name and a two-digit setting identifier. In Assembly-Studies.blend, choose a scene by name, enter the camera view and render. Each study contains local collection instances, independent of the depot.

The scene units are metres. Fabrication scripts and manifest dimensions use millimetres. The front face points toward negative Y. Portal, glazing and service wall modules snap on 4 m centres at floor level. Their trims can project outward and the cavities have different depths. Keep space for both. The axial cassette uses a 720 mm pitch and is centred on its top mounting face. Leave at least 340 mm clear underneath it. Mount it above a real opening in the receiving surface. Landmark and equipment pivots sit at their bases. The manifest uses the stored mesh bounds before modifiers, excluding text.

| Setting | Identity | Test space |
|---|---|---|
| Breakwater | Hoist, hoist ropes and slotted cargo body | Traverse beneath a gantry and across crane rails |
| Cold storage | Paired cooling towers and white safety hardware | Two-storey cold room with a pipe apron |
| Refinery | Insulated columns and cross-yard pipes | Long pipe rack between stepped buildings |
| Turbine hall | Repeating northlight roof and braced gates | Tall glazed machine hall |
| Relay ridge | Antenna lattice and microwave dishes | Equipment court with ground panels |
| Railyard | Cantilever canopy and platform marker | Approach across tracks |
| Pump station | Elevated water tank and lateral mains | Pipe yard and pump controls |
| Kiln works | Striped stacks and floodlights | Low-light furnace court |
| Ore loading | Feed hopper, transfer truss and chutes | Oblique sloping loading line |
| Airfield | Glazed control cabin and approach markers | Long approach over runway markings |

The library supplies six asset roles per setting. It includes shared variants with different finishes, blade patterns, equipment, trim, proportions or lettering. The settings reuse a common industrial vocabulary. There are ten different landmark designs. The studies also include local dressing, floors, lighting and supporting structures. Those objects are accessible in the studies file. The separate library covers the 60 named collections.

## What changed in the depot

- Repeated finishes now follow each panel and its position. There are staggered sheet laps, impact patches with dished faces, alternate shutter bands, numbered electrical cabinets and local repairs along the two bays. The safety stripes and controlled brick surfaces remain.
- The 108 upper and 32 dispatch panes use transmitted scene light, a two-interface Fresnel approximation, perturbed glossy reflections and separate surface deposits. The old emissive reflection layer is removed. The last two comparisons switch the reflection contribution off in memory. Brightness, sky and interior remain fixed. The model treats glass as a thin sheet and omits refractive thickness and internal parallax.
- Four fan wells replace the filled decks. They contain formed lips, swept blades with thickness, guard wires, motor supports and exchanger fins. The tests sample 2,880 vertical rays per unit. The deepest hits lie 319 mm below the mounting surface. The assemblies are static and decorative. Their modeled blades and guards are too expensive to instance without a distance and shading budget.
- [The census](records/audit.txt) compares 8,097 Mill objects with 8,261 Forge objects. It counts 429 finish-only changes and 10 shape changes, including lettering. The 18 retired entries comprise the former fan assemblies, two housing decks and the previous sheet batch. The 182 additions group multiple fittings. Stored polygon count rose by 60,759 to 5,136,785, including hidden geometry. The 58 packed source maps retain their bytes.
- [Static lane tests](records/lanes.json) preserve 1,083.5 mm in freight and 722.501 mm in service. The 12 brick skins, 34 collision proxies, 1,056 portal rays, 352 window probes and 46,900 water tests match the parent. The old centred route can still intersect the cargo.

## Scope for ten maps

Use these as assembly and art-direction trials. They demonstrate reuse across ten industrial settings. Brick-level visual parity still needs review at close range, particularly the simpler study façades, repeated portal frames, connector seams, printed labels and background scenery. The portable library does not include the whole depot or its brickwork.

Before treating a site as a finished FPS map, build its playable blockout and sightlines, doors and traversal, full interior and boundary kit, cover, navigation and collisions. Validate player scale, spawns, objectives and readability for the 20-player cap. Bake or rebuild the procedural materials for the engine, budget texture density and geometry, test distance transitions and profile the integrated maps. None of the ten assembly studies is a completed playable level. Layout B and engine integration remain open.

## Rebuild in a copy

From the project root, keep the original Mill, Forecourt and v7 folders. Use the same Blender version and disable auto-execution. The scripts replace generated outputs in Workshop. The catalog step reuses existing thumbnails. Use an empty thumbnails directory when changing geometry. The library and studies have no dependency on the older depot when opened.

```sh
blender=.tools/Blender.app/Contents/MacOS/Blender
run_blender() { "$blender" -b -t 10 --factory-startup --disable-autoexec "$@"; }
run_blender Refinement/Freight-A-Mill.blend --python-exit-code 1 -P Workshop/views.py -- mill 1056 12 throat east aisle oblique fan-clay
run_blender Refinement/Freight-A-Mill.blend --python-exit-code 1 -P Workshop/depot.py
run_blender Workshop/Freight-A-Forge.blend --python-exit-code 1 -P Workshop/full.py -- "$PWD/Workshop/records"
run_blender Workshop/Freight-A-Forge.blend --python-exit-code 1 -P Workshop/qa.py
run_blender --python-exit-code 1 -P Workshop/kit.py
run_blender --python-exit-code 1 -P Workshop/catalog.py
run_blender --python-exit-code 1 -P Workshop/stages.py
run_blender Workshop/Assembly-Studies.blend --python-exit-code 1 -P Workshop/shoot.py -- map 1120 16
.venv/bin/python -B Workshop/audit.py --ready > Workshop/records/audit.txt
.venv/bin/python -B Workshop/review.py
node Workshop/check.cjs
```

[Fan and glass verification](records/physical.json) · [Local collection placements](records/placements.json) · [File hashes](records/hashes.json)
