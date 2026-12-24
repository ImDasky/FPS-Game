# C-MIRROR_CLOCK-001 · Rill corridor clock

Original static wall dressing for Map 001's apartment lobbies and covered office corridors. This is not a working time display. The fixed 10:08:38 silhouette keeps the black hour/minute hands visually separated. No game logic, sound, network state or physics simulation is added.

## Native source and installation

Preserve the directory under the receiving Godot 4.8 project's `res://Map001/Props/C-MIRROR_CLOCK-001/`; instance `C-MIRROR_CLOCK-001.tscn`. In local coordinates +Y is up; +Z faces into the room. The origin is the centre of the back wall-seat. The circular wall seat meets Z=0, so align that plane to the wall without burying the stepped case. The fixture measures 0.320 × 0.320 × 0.044 m. Do not use as walkable cover.

`clock_mesh.gd` is the authoritative editable mesh: millimetre bevel/return profiles, indexed near/far geometry, physically separated hands, central spindle, printed face and optical surface. The amount of setback, bent lip, ring and hand stack are exposed as physical source dimensions. The two mesh resources are cached by LOD and shared between instances. Near = 7,318 triangles, far = 1,066, one handoff at 7 m, four material surfaces each. A single static shallow cylindrical approximation is independent of the visual mesh; it is not a perfectly fitted collision around the optical rim. The open thin lens is a display approximation, not a volumetric or refractive-optics model.

The dial uses original vector glyphs, numerals, tick spacing and branding, with separately authored roughness for ink and dial stock. A registered 9 μm printed-ink edge normal is the only texture microrelief. The dominant scale is real formed trim, face setback, hand thickness and separation. Mipmaps are enabled on all three dial textures; the new fixture does not require material lookups beyond this directory. The satin rim, matte coat, pigmented hands and optical film have separate material responses; none is a scanned commercial-game asset.

`source/design_dial.py` regenerates the editable color and roughness SVGs and small normal PNG (Python 3 + NumPy, SciPy, Pillow and Inkscape rasterization). Included SVGs already contain all original custom paths; runtime has no font, generator, network or external image dependency. All asset geometry, lettering, pigment design, procedural profiles, materials, and scripts were originally authored for this project. No third-party meshes, fonts or texture assets were embedded.

## Validation and limitations

1. In a fresh Godot 4.8 receiver, copy the asset directory into the stated res path and re-import. Run the companion `verify_clock.gd` headless to inspect the actual native mesh, signed tangent frame, PBR links, wall contact, intentionally floating rejection, all four winding/degenerate counts, and both LODs.
2. To create an interoperable QA GLB, pass an existing scratch export directory after `--` to the validator. The prefab and editable source are native. QA GLBs are not a replacement for the source, and no LFS object was uploaded or disguised.
3. Inspection renders are actual GLB round-trip shots from Blender 4.3.2 Cycles CPU, not Godot viewport shots. The open-face clay and wire modes remove only the transparent optical surface from the diagnostic view, not from the delivered asset. The flattened negative changes depth only. Full target GPU performance, 7 m transition in motion, lit placement in the final map, and user visual signoff remain independent gates.
