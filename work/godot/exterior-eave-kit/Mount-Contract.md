# Relay 05 rear eave flashing

A placeable, metre-scale folded zinc flashing for an industrial rear roof edge. The editable Blender master contains one tagged asset collection with a procedural finish. The GLB contains one visual mesh and its stable baked PBR material, with no external dependencies. This is an artist asset, not a replacement level, prop pack, or new collision.

## Place it

- **Origin:** the middle of the part at the intersection of its bearings. Keep scale at (1, 1, 1). Nominal strip length **1.996 m**, envelope depth **0.121 m**, and profile height **0.113 m**.
- **Blender:** +X along the run, +Y toward weather, +Z up. **Godot/glTF:** +X along the run, −Z toward weather, +Y up.
- **Match an actual seat.** Horizontal flange sits at Blender local Z = 0, local Y from **−96 to −78 mm**. Upright flange sits at local Y = 0, local Z from **+70 to +83 mm**. The tested 2 m cut leaves about **2 mm** at each end. The original stock bounding surface is 3 mm beyond the fitted weather face. This is an art fit, not a load-bearing engineering specification.
- **Stock demonstration:** pivot is at Blender **(2.640, 10.472, 3.404) m**, or Godot **(2.640, 3.404, −10.472) m**, on Relay 05’s rear shell. Reproduce the matching cut/host or use the separate review fitting. Do not overlay this on uncut stock. Keep existing game collision and navigation; no such nodes are included.

## Material

Stable ID **relay05_shell_eave_pickled_zinc_v1**. The editable asset keeps the original authored procedural zinc graph and actual sampled variation seed. The portable version embeds **1536 × 768** sRGB base color, linear roughness and tangent-space **+Y** normal maps, with original metallic scalar **0.69**. No loose textures are required. A raster bake does not reproduce every high-frequency procedural response under every light or distance.

The two stock/candidate finish frames are genuine Blender evidence, not Godot screenshots. The same rear eye, opposed neutral lights and grazing close-up distinguish the folded corner. The original dark rear wall remains unchanged. This is one verified local artist asset, not a full-map finish, target-hardware performance, or AAA parity claim.
