# A-INT-003: recessed service-room wall bay

An original **2.0 × 3.0 × 0.150 m** static Godot 4.8 modular partition with a blind logbook niche. X runs right, Y up and +Z faces the occupied room. The origin is the back-left foot. Place the neighboring module at X±2. The 1.26 × 0.72 m clear outline is centered at X=1.04 and Y=1.47; the cast shelf occupies the lower 25–27 mm, and the opening is never an extra passage or a gameplay objective. Leave near/far defaults at 11 m unless the receiving configuration independently profiles a different switch.

## Install and dependencies
Place source/native/ at res://assets/map001/architecture/A-INT-003/. Use the referenced root Godot materials MAT_URB_Plaster_Painted_001.tres (original Poly Haven painted plaster, CC0) and MAT_URB_Concrete_Cast_001.tres (ambientCG Concrete040, CC0). Each has four exact pre-existing image channels and matching importers, locked by original Library archive, path and SHA in plaster.lock.json and concrete.lock.json. The cast sill uses the original runtime RGB8 normal, not a mislabeled 16-bit supplier alternate. There is no replacement donor, duplicated texture kit or newly authored sound. The concealed folded steel has a restrained opaque factory-primer material. No gameplay, core renderer or prior-art code is edited.

PF_URB_ServiceRoom_Logbook_Alcove_003.tscn is the native asset. Pair it with other grid-aligned same-thickness walls. fixtures/PF_URB_Door_and_Service_Alcove_003.tscn is an optional real prefabricated assembly: prior A-DOOR_FRAME-002 placed at X−2.624 so its original 4m host ends at 0; the new service module starts at 0. It references the first-party old frame at the exact canonical path and has a harmless floor, daylight and 1.55m camera. Neither the floor nor the old door is counted as a new asset. The original material interfaces remain explicit: large archived sources did not become Git objects, and the referenced paths must be resolved when mounting the map. Do not silently replace their original sidecars or call detached proof live-map integration. This component has no broken form; static utility wall only.

## Actual construction
Six editable generated geometric parts: a faced 18 mm board with a rounded, formed opening; continuous 13 mm opposite skin; an 8.8–9.7 mm thick recessed plaster liner; a discrete 9.3 mm panel closing the back; a profiled, slightly falling concrete sill with radiused nose and 23 mm overhang; and two closed, 1.5 mm sheet-gauge folded channels sheltered inside the raw ends. These are environment visuals, not a real-world engineering specification or load claim. There is a true 107.7 mm visual depth. The liner ends against the panel, not a black painted hole. Side and rear board edges are thick; the channel flange has both side folds. The plaster, lining and sill use PBR at the donors' metric 2m and 1.4m tile sizes. The lower sill hides the perimeter chart join. Do not represent normal-only scanned microtexture as aggregate-level displaced geometry.

## Repeatable native verification
Run with clean, new locations. Both ZIPs must be the exact approved objects; the old door must pass its frozen 12-file pin. No network, editor GUI, secret, external service or main-branch edit is involved.

    python3 source/stage.py /new/host /path/to/Map001-K-PLASTER-001-review.zip /path/to/Map001-K-CONCRETE-001-Concrete040-review.zip /existing/A-DOOR_FRAME-002/source/native
    mkdir -p /new/out
    export WALL_OUT=/new/out
    godot --headless --path /new/host --import
    for t in qa qa_tangents qa_doorkit qa_assembly; do godot --headless --path /new/host --script "res://$t.gd"; done
    python3 source/uv_geometry.py /new/out
    python3 source/layer_witness.py /new/out
    python3 source/solid_components.py /new/out
    blender -b -t 1 -P source/lod_probe.py -- /new/out

The tangent comparisons, bounded LOD sampling and closed-volume tests apply to actual instantiated Godot mesh data. Controls include false flat front; actual prior join translated ±8 mm; loose/over-inserted sill; same camera without the pocket; omitted back liner. Compare the source-derived Cycles images with the real detached native data. No target Godot pixels, target GPU, branch-wide gameplay performance or whole-map visual acceptance is implied. Install the exact original dependencies in the receiving project; don't synthesize them.
