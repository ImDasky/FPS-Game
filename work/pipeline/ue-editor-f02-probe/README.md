# F02: native Unreal Editor import/readback probe

**Revision 2: source and offline tests only. F02 is not accepted.** The [UE runner checklist](../ue-pilot-bootstrap/README.md) still governs host/engine choice and license approval. No Unreal installation, account, or EULA action was taken. Base and rollback: `be942a2dde57232413cd92770fc3d3f1032d11c0`; no changes to main or the Relay scene.

This probe asks one narrow question: can the intended runner import a real static mesh, save it, and reopen both the correct mesh and a deliberately bad one? The only inputs are the two [pinned synthetic jamb OBJs](../ue-pilot-bootstrap/evidence/fixture-plan.json). It does not import the Relay assembly, make an F02 receipt, cook a project or test GPU, collision, gameplay, F03 or visuals.

## Default OBJ router, with explicit legacy/Interchange guard

Epic documents native [OBJ static mesh import](https://dev.epicgames.com/documentation/en-us/unreal-engine/migrating-assets-from-unity-to-unreal-engine). The script submits an [AssetImportTask](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AssetImportTask?application_version=5.7) via [AssetTools](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AssetTools): unattended, synchronous, no replacement or auto-save. It deliberately leaves `factory`, `options` and `destination_name` unset; Interchange may not honor the latter. It does **not** pass legacy FBX options to the default importer or force a feature flag. Both files have a pinned asset name, observed path and SHA-256. Predeclare which default path you expect and freeze the actual selected build/project settings and signed axes before the trial. The report pins the engine-reported version and .uproject, not executable or importer-config hashes; record those separately if asserting the same effective engine or importer settings:

| `RELAY_F02_EXPECT_PROFILE` | Required native metadata on both saved/reopened meshes |
|---|---|
| `legacy` | [FbxStaticMeshImportData](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/FbxStaticMeshImportData), inherited filename access |
| `interchange` | [InterchangeAssetImportData](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeAssetImportData), documented script filename access |

These are expected signatures, not a guarantee that a given build's default OBJ translator uses either route. When naming, units, provenance, default settings, commandlet asset APIs or routing differ, **HOLD** and retain the log. A version-specific importer adapter needs a new reviewed run, not a silent fallback or edits to a failed run ID. The code checks the [native StaticMesh](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StaticMesh) local `get_bounding_box()` and documented [Box `min`/`max`/`is_valid`](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Box?application_version=5.4), with both extensions zero and nonempty actual LOD0 render data. It does not rely on half-extents, actor transforms or sorting dimensions; recorded renderer geometry counts are not source triangle equality claims. API names were checked against Epic's public editor Python references (5.4–5.8 pages); the actual selected build needs a native run.

## Future run, on an already approved UE host

1. Create a fresh **content-only** `RelayF02Probe.uproject` outside the project/review worktree. In this empty project, enable Epic's Python Editor Script Plugin (and Editor Scripting Utilities if the selected build needs it); use no third-party plugins, imported content or source-control integration. Epic's [Python commandlet guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python) shows `-run=pythonscript -script=...` and the Windows `UnrealEditor-Cmd.exe` entry. On Linux, use the selected install's verified UnrealEditor commandlet entry. The script checks [UE project paths](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Paths), the exact project name/path and a marker before writing.
2. Run the previous [offline prep recipe](../ue-pilot-bootstrap/README.md) for the two OBJs. Set the full editor, project, source and script paths. Choose a fresh run ID and an explicit predeclared profile and axis mapping. `2,-1,3` means authored X = UE +Y, authored Y = UE −X, authored Z = UE +Z; it is an example, not a recommended preset.
3. First exercise the launcher with a deliberately nonexistent editor binary and a *different* unused run ID: the launch must fail with no new package or report. Never count an old file or a version printout as access.
4. Run the two phases in separate editor processes, checking each real exit status. This example is **not executed** and placeholders must be configured:

```sh
P=/absolute/disposable/RelayF02Probe.uproject
UE=/absolute/authorized/editor-commandlet
PROBE=/absolute/review/work/pipeline/ue-editor-f02-probe/relay_f02_editor.py
printf '%s\n' 'FPS-Game F02 disposable project' > "${P%/*}/.relay-f02-disposable"
export RELAY_F02_PROJECT="$P" RELAY_F02_RUN_ID=run_001
export RELAY_F02_EXPECT_PROFILE='<legacy-or-interchange>'
export RELAY_F02_AXIS_MAP='<predeclared three signed axis indices>'
export RELAY_F02_INPUT_DIR=/absolute/fresh/ue-f02-inputs
RELAY_F02_STAGE=import "$UE" "$P" -unattended -nop4 -stdout -run=pythonscript "-script=$PROBE" &&
  (unset RELAY_F02_INPUT_DIR; RELAY_F02_STAGE=readback "$UE" "$P" -unattended -nop4 -stdout -run=pythonscript "-script=$PROBE")
```

The script's only native writes are the two saved packages under `/Game/RelayF02/<run-id>`; it does not delete, overwrite, reimport, or rename anything. Evidence is under that disposable project's `Saved/RelayF02Evidence/<run-id>/`. The editor itself may generate its ordinary scratch logs/caches. Each saved `.uasset` (and any recognized bulk companion) gets a digest. The separate readback uses the pinned package paths and [asset subsystem load/save API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorAssetSubsystem?application_version=5.5), never the OBJ files. Its run/build/script pins must match the import, its PID must differ, and package bytes must remain unchanged. Preserve a failed run under its original ID; rerun with a new ID only.

**Expected evidence, not an observed Unreal result:** positive full size `12 × 6 × 4 cm`; wrong-unit package also exists with LOD0 and measures `120 × 60 × 40 cm`; both checked at ±0.01 cm inclusive per authored axis. Compare directly with the nearest binary64 values of the interval endpoints, without an additional epsilon. For example, 119.99 and 120.01 cm are valid endpoints for the planted X = 120 cm; the next representable value outside either endpoint is not. The same positive guard must reject the 10× case by size (not for invalid data, missing geometry, bounds padding, an origin shift or a different-size mistake). Preserve the editor logs, `import.json`, `readback.json` and native packages. Require observed exit success and matching `PASS_UE_IMPORT_PROBE_ONLY` readback, then independent review. This is not a rendered or cooked result.

## Offline validation now

```sh
cd work/pipeline/ue-editor-f02-probe
python3 -B -m unittest -v
sha256sum -c evidence/SHA256SUMS
```

Thirteen guard tests passed. The new test reproduced both 120 cm endpoint failures on revision 1, and revision 2 accepts ±0.01 cm endpoints on all axes while rejecting the next representable value outside each endpoint and nonfinite values. Independent QA's filesystem-only audit used inert text stand-ins: it checked the package-name and file hash allowlist, missing and empty primaries, path aliases, and refusal to overwrite output. It did not exercise an Unreal API or load a real Unreal package. The editor script was parsed with Python 3.11 grammar, but the local shell lacks the `unreal` module, `UnrealEditor`, `UnrealEditor-Cmd` and `UnrealBuildTool`. There is no native runtime result, fabricated adapter result, or license decision. [Offline record](evidence/offline-check.txt).
