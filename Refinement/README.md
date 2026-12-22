# Freight A · Mill revision

[Open the visual review](Review.html) · [Open in Blender 4.3.2](Freight-A-Mill.blend) · [Inspect the part ledger](Parts.csv) · [Read the measurements](records/audit.txt)

**03.5 · Layout A · HOLD for art and runtime review.** The working file is independent of the [forecourt study](../Forecourt/Freight-A-Contact.blend). The planner, v7 distribution and earlier approval records are unchanged. The original brick is the visual and measured control.

## What to inspect

Use Before, After or Wipe. Drag across the image, use the slider or move between views with the arrow keys. Select a family below any plate to open its parts and the original v7 review criteria. The movement section samples nine positions on each of three paths. The lamp test switches the service lens and its local light in memory. The clay plates override the materials and preserve the cameras. Parent and candidate pairs use the same 1,056 × 660 camera framing, AgX exposure and 12 Cycles samples. The added yard bounce and local clerestory lights affect beauty renders. Clay also receives those lights.

| Area | Result in the scene | Remaining checks |
|---|---|---|
| Freight and service | Six cases sit within their original lateral envelopes. The timber has fixed-scale growth rings, knots, pores and scoring. Formed corners, strap closures, grips, fasteners and separate drawer faces establish the load. The rear glazing is a warm or cool wired diffuser. | Cases remain on the right. The steel case and drawers share the original box proportions. Test silhouette recognition against moving characters. Check narrow-case lettering at full resolution. |
| Exit and approach | A stepped transfer building, shutters, overhead services, plant and cross-yard lighting replace the empty view. The old reflection stand-ins are hidden in render and viewport. | The opposite block is scenery with no authored gameplay collision. The doors, background sides and rear lighting are designed for this camera area. Some repeating panels and reused signs remain. |
| Bays and hardware | Wiring, fluorescent cages, struck posts, cast drain outlets, clamp ears, screened vents, tag seals, locks and hinges add close-range cues. Return anchors and electrical cases retain their source positions. | Run a low pass along both jamb faces. Check fine screen wires for flicker at target resolution. The drains have recessed mouths with a closed boot behind them. |
| Roof and glazing | Four high reveals have 693.5 mm to the pocket and 755 mm to the main backing. Internal bracing and practical lights sit behind the pane stops. The roof has folded pans, rain caps, mesh, pitched blades and rolled cowl profiles. | The fans are static. The air handler deck closes the space below the blades. The pane shader still blends part of the earlier approximate reflection with traced light. Review the dark second span, the bright oblique sky reflection and the far-wall transition. |
| Dispatch | Clock, console, files, indexed shelves, blind pull, metal stops and sill brackets give multiple depth cues. | The sealed office is a set. Test transparency in the engine before baking reflections or simplifying the interior. |
| Ground and structure | The same clipped water and submerged joints are retained. Another 3,159 small fragments are seated on 12 selected panels. The original six detailed panels remain. Fresh interior joints, rubbed lane edges and damp-course clips meet the wall base. | Water is static with a dark approximation over submerged joints. Verify wet highlights in motion. Keep fragment density selective pending a bake and cost comparison. |

## Accounting and controls

- The [parent census](../Forecourt/records/full/candidate.json) has 7,532 eligible objects. The [new census](records/candidate.json) has 8,097. Of the original objects, 4,298 retained their measured signatures, 3,136 changed and 98 were retired from the visible scene. There are 663 additions. Of the changed objects, 3,034 changed only in finish. An object can group many fittings. The ledger excludes cameras, lights and hidden helpers.
- The 98 retired entries comprise 19 secondary yard stand-ins, 70 pieces of former fan and flue assemblies and 9 filled outlet parts. They remain hidden for inspection. The ledger records each name and disposition. Its family notes describe why a group changed or stayed. It does not claim every retained part has individual art approval.
- Stored polygons rose from 4,973,284 to 5,076,026 including hidden geometry. The difference is 102,742, about 2.1%. Bevel evaluation, draw calls, shading, memory use, engine triangulation and frame time require separate measurement. All 56 original packed images retain their bytes. Two packed stock maps bring the total to 58.
- All 12 brick skins and 34 collision proxies retain their control signatures. Panel seams, gate measurements, 1,056 two-way doorway ray records and the sill screw hits match the parent. All [352 window probes](records/windows.json) match. The [46,900 water probes](records/verified.json) found no supporting slab above its sampled pool centroid.
- [Static lane scans](records/lanes.json) cover Y from −1,500 to 5,500 mm and Z from 20 to 1,800 mm. Freight stays at 1,083.5 mm. Service reads 722.501 mm against 722.5 mm previously. The 0.001 mm difference is insignificant at this scale. The straight strips run left of the load. The centre of the nominal opening can still intersect cargo. Fence and central-post negative controls run on both scans.
- The first bounds scan caught a shutter batch spanning both approaches. Splitting it by shutter corrected the false obstruction. The final scan uses the original v7 bounds algorithm. The shutter meshes now belong to independent local assemblies.
- [Targeted checks](records/fit.json) cover six closed case envelopes, a 1 mm protrusion rejection, four directional scrape fields, reversal rejection, outlet centre and lip depth, four glazing pockets, four guard and blade stacks and both exit sightlines. Each fan has 288 samples with 48 guard, 137 blade and 103 deck hits. The measurement classifies visible geometry by hit name and depth. An initial 240 mm cutoff misclassified the deck at 239 mm. The solid deck is visible through the blades.
- The family checks are art criteria. Several manufacturing, destruction, alternate lighting, layout B and game integration tests remain open. This review does not advance the planner.

## Reproduce

Use a working copy of the project root. Rebuilding replaces the Mill output in that copy. The parent hash is checked on input. The two texture files already exist. Regenerate them with `.venv/bin/python Refinement/mill.py` only when rebuilding the timber stock. The data map stores height in red and roughness in green. The colour map is sRGB. The world-space projection uses 0.5 mm per texel on planar stock. The build also uses the parent bounds and census, the v7 camera definitions and the Forecourt verification routines.

```sh
blender=.tools/Blender.app/Contents/MacOS/Blender
base=Forecourt/Freight-A-Contact.blend
new=Refinement/Freight-A-Mill.blend
"$blender" -b -t 10 --factory-startup --disable-autoexec "$base" --python-exit-code 1 -P Refinement/build.py
"$blender" -b -t 10 --factory-startup --disable-autoexec "$new" --python-exit-code 1 -P Refinement/test_scene.py -- "$PWD/Refinement/records"
"$blender" -b -t 10 --factory-startup --disable-autoexec "$new" --python-exit-code 1 -P Refinement/fit.py
.venv/bin/python -B Refinement/audit.py > Refinement/records/audit.txt
"$blender" -b -t 10 --factory-startup --disable-autoexec "$base" --python-exit-code 1 -P Refinement/views.py -- before 1056 12
"$blender" -b -t 10 --factory-startup --disable-autoexec "$new" --python-exit-code 1 -P Refinement/views.py -- mill 1056 12
"$blender" -b -t 10 --factory-startup --disable-autoexec "$new" --python-exit-code 1 -P Refinement/travel.py
.venv/bin/python -B Refinement/publish.py
node Refinement/check_view.cjs --complete
```

The review is local. Keep the plates folder beside the HTML file. The Blender file can open independently with its textures packed. The production scripts remain in this directory.
