# A-WINDOW_FRAME-001 • recessed four-mitre picture frame

An original interior/exterior reusable 1.248 × 1.224 m rough-opening frame for Map001's contemporary urban kit. Keep the scene unrotated in its own local editor; +Y is up, +Z faces the facade. Origin is the lower-left corner of the receiving window opening, with z0 on the interior side of the 150 mm sample wall. The optional 2 × 3 m host puts the sill at y0.9 and x0.376. Only the frame is the baseline asset. No glass, door, gameplay, dynamic destruction, interaction, VFX, light or playable map is silently supplied as production content.

## Reuse
Install source/native/ at res://assets/map001/architecture/A-WINDOW_FRAME-001/. The two LOD tiers consume the same original powder coating as the earlier fixed A-DOOR_FRAME-002, and an asset-local matte bead. Use the exact seven previous material resources (one .tres, three original 512² images, three existing import receipts) locked in original-shared-coat.lock.json at their existing canonical relative path. Do not rename/duplicate the images or count the coating as a new material slot. UVs follow the rail and the real developed return at the earlier 64 mm pitch, not a unit-square stretched across the opening. The window does not instantiate the former doorway mesh. The material is original fictional fixed-building powder finish, not a scan or certification of any commercial product.

Use PF_URB_Recessed_Four_Mitre_Window_001.tscn as the frame. The thick core starts back from the exterior face and has four real closed rail sections. Each has two C-shaped protected mounting returns open on the unseen raw side, not solid metal stock; a centre lip separates the two voids. The upper and lower/side meeting faces of all four rails are cut on true 45-degree planes. Both flanges actually return to, and seat against, the two faces of a 150 mm wall. Dark beads are a removable nonstructural ring pair; hide the matching Near/Seal and Far/Seal nodes together to inspect the keyed pocket. No functional real-world sealing/load rating is asserted.

An **8 mm nonphysical inspection sheet** can sit between the two beads at z0.066–0.074, lower-left edge inset 38 mm from the frame rough aperture, but no such sheet is present or owns a baseline asset. Independent geometry/physics tests record the correct fit against a separated 6 mm test, an overthick 12 mm test, and a deliberately shifted test. Where a separate verified glass/pane asset is authorized, keep its ownership, performance and break state separate: a player ray travels clear through the unglazed opening, and the game proxy does not add a concealed panel. Twelve simple fixed narrow collider strips are not a precision physical rubber simulation. At a bare-window close-up, inspect native visual geometry, not simplified physics, to judge the hollow back channels.

## Measurement and evidence
The full material/scene reopen proof can additionally stage 13 original A-INT-003 source files and its two large existing CC0 donors. Those are independently locked, and optional: bare frame needs only its small 7-file coating dependency, not the old service room. The combined fixture in WindowFixture/ loads a complete 150mm host and an actual A-INT-003 room wall across a small interior. The four neutral Receiver wall pieces are test fixtures and are not four production assets. Renderer-specific ancillary room continuation surfaces, studio lights and camera are support only. Old, visibly grainier/partially ungrounded shots were kept as private diagnosis. Final beauty/controls derive from the actual final Godot-generated positions, UVs, normals, indices and original textures in companion Blender Cycles CPU; no claim they came from the Godot framebuffer or a target GPU.

The ear-clipped end polygon is triangulated at mm scale in its own plane, with a bounded strictly-convex interior edge-flip pass. World positions remain in metres. This fixes wrong cap overlap that an edge-count-only gate missed near the tiny folded fillets. Scale checks include closed signed volumes with opposite edge directions, precise cut area/coincident vertices, actual slot depth, rays through to the prior room, lower LOD geometry transfer, 2K host map resolution, packed resource identity, 10m LOD switch, and native source-backed CPU memory. A numeric GPU time or actual gameplay performance is not supplied.

## Reproduce in a new empty host
    python3 source/stage.py /new/host /existing/A-DOOR_FRAME-002/source/native /existing/A-INT-003/source/native /path/Map001-K-PLASTER-001-review.zip /path/Map001-K-CONCRETE-001-Concrete040-review.zip
    export XDG_DATA_HOME=/new/data XDG_CONFIG_HOME=/new/cfg XDG_CACHE_HOME=/new/cache WINDOW_OUT=/new/native-out
    mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$WINDOW_OUT"
    godot --headless --path /new/host --import
    for s in qa qa_assembly qa_tangents qa_resource_usage; do godot --headless --path /new/host --script "res://$s.gd"; done
    python3 source/solid_components.py "$WINDOW_OUT"
    python3 source/window_witness.py "$WINDOW_OUT"
    python3 source/cut_sections.py "$WINDOW_OUT"
    python3 source/window_uv.py "$WINDOW_OUT"
    blender -b -t 1 -P source/lod_probe.py -- "$WINDOW_OUT"

For the bare asset, omit A-INT-003 and both archive arguments; only the original coating lock is required. Leave the receiving assembly and its QA out. An application wishing to stream hundreds of window instances, actual glazing or animated destruction must profile that configuration independently.
