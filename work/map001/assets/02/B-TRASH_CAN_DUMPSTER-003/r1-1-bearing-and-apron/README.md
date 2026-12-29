# B-TRASH_CAN_DUMPSTER-003 · Quenby Yard R1.1

Original Map 001 back-of-shop wheeled refuse bin. Place `PF_QuenbyYardRefuseBin.tscn` on level ground. Metres, Godot +Y up, front +Z, grade pivot between the two rear wheels and two front soles. Actual dimensions: **0.580 × 0.986 × 0.6715 m** (width, height, depth). The bin is static, closed and noninteractive. Neither destruction nor gameplay is introduced. Not an alternate treatment of Fenwick's public cylinder.

## Construction

The drafted four-sided tub is a closed, thin, rounded shell with separately formed front indentations, diagonal side flutes and rear wheel-well setbacks. Its rolled lip sits beneath a physically crowned closed lid with an actual scoop and paired molded ribs. Two bored hinge groups support a closed pose. The projecting rear grasp has an open finger space, not a dark texture. Each rear wheel includes a recessed tire cheek, open rim, five shaped internal webs, retainer and spindle. Front skids and real wheel contact fix it at grade.

Near: 41 named closed original components, **33,004 triangles**. Far: 41 lower-resolution components, **6,876 triangles**. Four material slots/draw surfaces per visible LOD. Native ranges: 0–5.5 m and 5.5–45 m; the renderer may coalesce/draw differently. Four draw submissions and frame-time on target hardware have not been measured. The broad shell, lid, wheel silhouettes and rear grip remain intact in Far. This is the separately frozen R1.1, not yet visually approved.

## Finish and custody

Atley's registered thermoplastic skin supplies sampled normal/roughness variation. Only the colour bodies are re-authored in fatigued olive for the shell and charcoal for the lid. Wheel tread uses the existing Fenwick return-rubber channels. The axle ends reuse the existing weathered zinc finish; its larger maps are shared, not asset-unique. No new real-world material scan is claimed. Source paths, bytes and hashes are in `source-stock.json` and `proof/surface-register.json`. No external assets were fetched.

Run `python author/rehydrate_native.py <repository-root> <empty-folder>` against sources at this revision, then `godot --headless --path <folder> --editor --import` and `godot --headless --path <folder> --script res://verify_quenby.gd`. This checks incoming ordinary bytes; it does not overwrite files that differ. `proof/runtime-files.json` identifies donor paths in other assets rather than duplicating their originals. `author/geometry.py` generates both portable OBJ LODs. `author/native.py <folder-of-original-stock-PNGs>` generates the finish/prefab after the geometry pass. `author/source_photos.py` packs the editable working source and renders exact source meshes, not an in-game GPU screenshot.

Native verification checks actual imported face counts, normals, UVs, PBR resources, LOD intervals, all ten static collision shapes, balanced side contacts, four grade contacts, open underbody and rear-grip void. One enclosing cube is a deliberately failed negative control. Passing an isolated receiver does **not** establish full-map multiplayer, GPU performance, or final art acceptance.

Private preservation contains the complete packed .blend and actual native bodies. The .blend is not ordinary Git content: use only existing authorized LFS when no-extra-charge allowance is verified. Do not treat a pointer, screenshot or this README as having backed up that source.


## R1.1: formed axle carrier and undercut

R1's studio image exposed too much unsupported spindle between wheel and tub. This candidate adds a pierced molded axle bearing and a tapered root buttress on either side. The five-spoke wheel remains open rather than compressing it into a decorative disc. A curled upper-front apron now has an actual open underside and three tapered return webs. The native front-apron collider preserves that opening. Nothing in R1 was overwritten.

Both exact exported LODs pass the separate body/tire/spindle triangle intersections and physically joined mold-root tests in `proof/true-exported-bearings-apron.json`. The cheaper Far mesh drops hidden internal tub faces below the closed lid, retains original apertures, and does not drive the body collision. Four checks failed when the collider was regenerated from a coarser, asymmetric sampling; that rejected receipt is preserved. Reusing R1's original 392-triangle static hull then passed all 79 native gates without relaxing tests. The original D-SIDEWALK-003 threshold receiver also passed 24/24, including four genuine contacts, positive/negative vertical misplacement controls and a clear lane at all 31 capsule stations. These are **not** proof of performance on target hardware or full-game integration.

Use the complete source R1 first, then overlay the changed R1.1 folder when running its authoring scripts. `proof/runtime-files.json` resolves unchanged R1 and existing donor body paths for clean native assembly. The packed R1.1 .blend is independently complete for the editable high mesh; 41 actual named objects and eleven embedded material images were reopened. See the actual matched front image and the far silhouette diagnostic; independent visual acceptance is still pending.
