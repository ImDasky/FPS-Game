# Cold batch source importer and native resource closure
Small reusable production speedup. This eliminates repeated identical editor startup/import and dependency-loading work for a family of compatible original asset candidates. It **does not reduce art QA or change an asset, approve visuals, validate geometry/collision or claim any GPU or gameplay budget**.
 
## Real pilot
Agent02 selected nine distinct existing civic frontage fixtures: five signs (Vellwick R1, Canal Walk R1, Meregate R1, Orchard Mews R1, Havencross R2), Branwick R1.1 and Kinsley R1.1 receptacles, Brookmere R1.1 fixture, and Rookery R2 planter. All their existing states and visual holds remain intact. The selected later revisions use exact original base and overlay native paths; no recreated low-detail asset or earlier revision substituted. Other agents retain their existing quality, mount/physical geometry and visual-test responsibilities.
 
At pinned repository commit a69e85cb00a7f884c24ec967a9a52687ff157e20 the exact pilot manifest's **312 distinct source and original sidecar bodies (78,632,037 bytes)** match published ordinary Git blobs and actual local SHA-256. The existing Godot 4.8 pilot config is pinned byte-for-byte. The 16 distinct relocated shared donor textures have no original sidecar pin at receiving native path; normal Godot import regenerates their metadata in both modes.
 
Using this standard Godot 4.8 headless setup, one isolated cold batch host and nine individual cold hosts all imported successfully. Every candidate's direct native dependency graph and expected resource classes match exactly between modes, all nine packed scenes instantiate off-tree, zero actual native resource errors, zero import error lines, zero raw source changes and zero rewrites of pinned original sidecar metadata. The batch loads 189 unique native resources.
 
| Actual observed work | Batch | Separate 9 cold hosts |
|---|---:|---:|
| Staged verified raw/sidecar files | 312 | 353 |
| Staged source bytes | 78,632,037 | 80,915,700 |
| Editor import wall time (seconds) | 10.089 | 37.746 |
| Native resource probe wall time (seconds) | 1.386 | 3.454 |
| Host total inclusive of staging (seconds) | **11.674** | **41.375** |
 
**3.544× faster / 71.8% observed wall-time reduction for this specific source import and resource closure step.** One common preflight took .463 seconds before both modes; this is separate from per-host timing. Source file OS page caches are not controlled; batch then sequential separate hosts in a busy environment. Don't extrapolate the ratio to complex map art production, GPU rendering, target-hardware frame time or full game speed.
 
Additional actual import fidelity witness: importer parameter section hashes and actual generated cache bodies compared from both sets of completed native imports. **180/180 imported-source uses matched importer parameter bytes and actual generated mesh/texture cache bytes.** This is a same-import-output check within the exact source/configuration, not a quality rubric or renderer screenshot. Cache files remain scratch-only and are not part of source publication.
 
Two actual negative controls: an intentionally incorrect source pin stopped before any host was created; omitting Vellwick's actual face-material dependency in an isolated input correctly failed Vellwick while unchanged Canal Walk still passed. Normal editor import alone reported no error in that negative; native resource closure caught the missing resource. Original candidate assets were never modified.
 
## Use
Supply a manifest with unique asset IDs and their exact revision, root scene, required_source_files and expected_native_resources. The shared files list binds each native relative path to current ordinary canonical repository path, expected original SHA-256, byte size, Git blob SHA-1, and optional alternate staged original source path. The project_config is the actual exact pinned Godot project config bytes plus hash. Include the exact original native .import sidecar where pinned at the same receiving path. The source body, not a standalone .import record, is mandatory. Source resolution prefers exact canonical checkout body; a prior verified original reconstruction may supply the same bytes. Input paths are confined to the explicitly approved workspace.
 
Example from a checkout containing the exact pinned files (or current approved workspace containing the recorded exact source reconstructions):
 
    python work/map001/production/tools/cold_asset_closure/run_cold_asset_closure.py --manifest work/map001/production/tools/cold_asset_closure/civic-nine-pilot-manifest.json --source-root . --run-dir .scratch/map001-civic-cold-unique --mode both
    python work/map001/production/tools/cold_asset_closure/compare_imported_cache_identity.py --manifest work/map001/production/tools/cold_asset_closure/civic-nine-pilot-manifest.json --benchmark-dir .scratch/map001-civic-cold-unique --output .scratch/map001-civic-cache-comparison.json
 
Use --mode batch for production, --mode both or separate when proving a new family or diagnosing an independent control. The run directory must be fresh; the tool will not delete an existing cache or overwrite another agent's work. One batch host stages the dependency union only, requiring exact bytes for every reused native path and refusing conflicting source paths. Standard headless editor import explicitly opens an existing asset scene, not the missing or live pilot main scene. The native minimal SceneTree loads actual resource dependencies and every expected declared source resource, and instantiates each root off-tree without running gameplay or animation. It emits separate per-asset results and hashes actual logs. An input/source/import failure prevents an overall pass; an individual failed resource does not silently turn another source into a failure or success. Keep the full raw report/logs in scratch if needed, but don't commit cache directories or duplicate stock. 
 
After initial family proof compare actual imported cache identity with the optional comparison helper. Future changes may require explicit native-relative path assembly rules and original sidecar pins. Dynamic runtime loads inside scripts, human judgments, GPU visuals, collision behavior and all prior specialized native quality receipts remain separate gates. Run the real original per-asset QA after the batch import (or in the shared native host only when the specialized checks support independent asset results). This runner never marks a task integrated, approved or AAA.
