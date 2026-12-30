# Linton laminate shared native mip policy — isolated candidate only

This is a small shared import-policy test, not a new asset, not an original material rewrite, and not visual/performance certification. It applies to the exact registered original Linton laminate used by C-TABLE-006 and the original Ashwick C-KITCHEN_COUNTER-001 native draft.

## Corrected actual canonical baseline

At pinned commit 921d8cdfc710c18525a9d102fe5ab9d87253877b, all four raw original PNG source Git blob IDs and the original material Git blob ID exactly match local retained original bytes. The three Linton color, roughness and AO .png.import paths are genuinely absent (Git 404). Current Elsen NormalGL source sidecar **does exist** and already has mipmaps enabled; its exact current UTF-8 content and Git blob ID are preserved in `author/current-canonical-witness.json`.

The earlier Ashwick detached receipt correctly measured zero mip levels for all four images *in that fixture*. That fixture omitted the current canonical Elsen normal sidecar, so do not infer current canonical normal had no mips. The corrected canonical baseline below includes the actual existing Elsen sidecar. No Ashwick old evidence was erased.

## Actual cold Godot 4.8 proof

Three independent cold projects use original Linton table and Ashwick counter scenes and exact original shared source material. Each binds the same actual native laminate on both Near and Far (2 + 2 actual native mesh nodes). All four decoded native level-zero arrays exactly match the original decoded source bytes, unchanged in all three cold hosts.

| Actual configuration | Base mips | Roughness mips | AO mips | Normal mips | Native decoded image data bytes |
|---|---:|---:|---:|---:|---:|
| Corrected exact-current canonical baseline | 0 | 0 | 0 | 10 | 9,437,183 |
| Three missing Linton sidecars candidate | 10 | 10 | 10 | 10 | 11,184,808 |
| Independent actual wrong roughness negative | 10 | 0 | 10 | 10 | 10,835,283 |

Each added chain is actual 1024×1024 down to 1×1. All existing normal mip bytes exactly identical across all three hosts; current canonical normal sidecar untouched and exact. Actual encoded lower-level source arithmetic differs from adjacent native parent 2×2 arithmetic averages by ≤0.5 digital number. This numerical observation does **not** prove gamma-correct/material-accurate filtering, optical quality or a rendered visual improvement. The actual candidate adds 1,747,625 B of decoded native image data (+18.52% relative to corrected baseline); this is **not** a measured GPU VRAM or frame-time figure. Original all-body source and material shader values are unchanged.

64/64 actual imported native array checks pass, including the deliberate wrong roughness metadata cold control losing only its own mip chain. The initial diagnostic harness had one Godot API error, not an asset failure; retained `proof/initial-probe-harness-failure.txt`, then corrected the harness and independently cold-reran.

## Candidate overlay and usage

The exact three proposed lossless import sidecars are in `candidate_sidecars/`, not in original C-TABLE-006 or C-TABLE-005 paths. Each preserves generated canonical source UID/path, source channels and lossless mode, explicitly disables normal-map interpretation for nonnormal data and 3D auto-compression, and enables mip chain. Proposed destinations are separately enumerated in `candidate-overlay-map.json`. Do not replace original raw PNGs or existing Elsen import sidecar. Apply only after coordinated project review, and verify rendered appearance, texture budget and any broader material policy impact. Existing assets remain held.

Reproducibility: `author/run_native_policy.py` reads exact initial stock pins and requires local roots LINTON_STOCK_WOOD, LINTON_STOCK_TABLE and LINTON_STOCK_WORKTOP with those runtime paths. Set LINTON_MIP_HOSTS to a writable local JSON to store temporary fixture locations. Run `author/verify_actual_native_mips.py` with that same variable. Source donor bodies, imported caches and native raw dumps are not duplicated in this supplemental deliverable; their hash evidence is included.
