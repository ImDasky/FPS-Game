# Map001 detached multi-fixture lighting gallery (QA only)

A single actual Godot4.8 GL Compatibility inspection scene loads four already authored lighting prefab candidates in one native host: O-ILIGHT-001 R3 (counter task pendant), O-ILIGHT-002 R2 (service stair wall practical), O-ILIGHT-003 R1 (four-field ceiling tile), O-ELIGHT-003 R1 (storefront overhang practical). This is not a production map, complete asset zoo, or credit for an additional baseline/demonstration deliverable. No existing game files, lighting settings, map/gameplay, audio or main branch change.

## Reproduce from the exact pinned native sources

From this QA directory:
1. Create writable host/, fixture/, evidence/, previews/, and xdg/{cache,config,data,runtime}; set runtime dir private.
2. python3 source/stage_gallery.py --inputs-root /path/to/Map001/agent06-assets-root --host host. The inputs root must contain the four asset ID folders, each with production/ and its exact canonical evidence/handoff-source.json.
3. python3 source/build_gallery.py creates original neutral gallery inspection cells, positions, receiving geometry, fixed cameras. Copy source/verify_gallery.gd to host/verify_gallery.gd; host/project.godot is included. Real assets' paths stay relative inside each disjoint host/library/<asset-id>/ folder; no rewrite, duplication in repository, generated packed binary workaround, or modification of sources.
4. godot --headless --audio-driver Dummy --path host --editor --import
5. COMBINED_LIGHT_RESULT="$(pwd)/evidence/native-gallery.json" godot --headless --audio-driver Dummy --path host --script res://verify_gallery.gd
6. Optional desktop Godot: run host/lighting_gallery.tscn. Switch the four named Eye155 cameras using Godot editor/run inspector when needed. Check native actual pixels, light and shadow behavior, roughness/mip response and target performance before production integration.
7. Blender companion: blender -b --factory-startup -t 3 -P source/render_gallery.py. Loads exactly 36 original visible OBJ parts from staged manifests and native TSCN scalar material assignments. Separate Blender light power/ambient/camera optics only; no numerical Godot equivalent. Actual same-camera on/off pairs for each gallery cell, only five proxy spots change.

## What passed

- 44 runtime files from 4 exact pinned source manifests (all per-file hashes and mount paths in evidence/staging.json). Existing equal output reused; any mismatch refused before staging. Planted conflicting output negative rejected and original planted bytes unchanged.
- Four actual PackedScene instances, five editable shadow-enabled SpotLight3D sources, 36 native mesh components, 13,578 native imported triangles, all active material references resolve, zero collision objects, one shared WorldEnvironment.
- Native ceiling fixtures' upper bounds align with ceiling underside; facade fixtures' rear bounds align with actual wall plane. Each receiver point contacts actual native counter/floor mesh AABB. Each 1.55m eye sees local source and receiver. Original per-asset seating face controls remain separately preserved.
- Each source positive receiver geometry, original energy/range/cone/distance fade/shadow settings. All 15 foreign cell receiving memberships outside each respective source radius (minimum margin ~5.8768m). This is geometric isolation, not measured photometry.
- Five independent visibility/energy mutations then restoration; other fixtures/global ambient unchanged. Duplicate pendant instance separately editable; no shader/material/game script mutation.
- No audio generation or new recordings. No LFS object trick.

## Storage / remaining gate

Preserve source/stage_gallery.py, source/build_gallery.py, source/verify_gallery.gd, source/render_gallery.py, host/project.godot, host/lighting_gallery.tscn and listed receipts. Do not duplicate staged 44 runtime assets, .godot/sidecars or transient xdg. Existing assets keep their own source manifest/repo destinations. This is integration-support proof, not the larger full production lighting test or added baseline credit. evidence/staging.json pins inputs; evidence/stage-conflict-negative.json captures failure-safe staging negative; evidence/native-gallery.json actual native outputs. Only headless dummy rendering is available on this environment; no native rendered contrast/shadows, GI, device texture response, actual map placement or measured frame/draw/memory budget claims. No additional approval, no merge to main.
