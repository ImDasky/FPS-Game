# F03 / N01 gated preflight (diagnostic only)

**HOLD.** No Unreal project, module, engine install, build or server process was created. No F02/F03/N01, art or game decision has been accepted. v7 replayed at main be942a2dde57232413cd92770fc3d3f1032d11c0; branch checklist checked at b635fe85a64065c718061c0e7796f20444e90c0a. Default live replay: 385 planned, 0 accepted, only F01 and F02 next. Use the coordinator's live state before starting gated work; this snapshot does not override it.

Main's docs/parallel.md permits detached fixtures while a predecessor is unaccepted, not accepting or propagating it. The review branch's work/pipeline/ue-pilot-bootstrap/README.md places actual minimal C++ project authoring **after accepted F02**. This lane authors no .uproject, Build.cs, Target.cs or game asset. The separate F02 lane owns Unreal import, editor launch, provenance, license/access and independently reviewed native readback. Blender import or a prepared OBJ does not satisfy it.

## Run the detached detector

Python 3.11+ (3.12.16 observed; standard library only):

    python3 -B -m unittest -v test_f03_preflight.py
    python3 -B f03_preflight.py probe

Twenty-one tests passed **of the detector**, not of Unreal. Tests write plain synthetic .fixture bytes in temporary directories; the descriptor test is in memory only. The actual runner probe returned exit **2**: no Unreal build tool on the checked PATH, no project supplied, no target output directory supplied. Separate F02 inventory also found no target Unreal tool. PATH discovery does not prove server-target support. Evidence is under evidence/.

Negatives include missing output/staging, stale or post-run artifact even with its right hash, same-size byte change, role reusing output, editor target or wrong architecture, nonzero exit, author plug-in/cache/pre-existing outputs, unrecorded cache state, wrong revision/build pin/run, and escaping or linked artifact. A structurally coherent synthetic envelope reports **static_checks_only**, not a build.

## Future authorized F03 clean-run handoff

1. Rerun the official planner with the chosen state; independently accept actual F02 and pin authority for the selected engine/runner. Author a blank C++ project only after that. Do not run a named tool simply because this detector finds it.
2. Independently pin the expected Client and Server target names/types, configuration, intended platforms/architectures, checkout, engine identity/provenance, compiler, linker, target SDK and plugin set. Descriptor preflight checks only a one-runtime-module blank project and presence of conventional Source filenames; it does not evaluate C# TargetType rules. If intentionally using other names, adapt and review rather than treating filename absence as an Unreal result.
3. Start a fresh disposable checkout and clean evidence directory; record project Binaries, Intermediate, Saved, local/shared DDC, author plugin/target cache and initial output absence/isolation before building. Use the same version-pinned engine/toolchain for explicit **Development Client** and **Development Server** targets. Keep separate fresh native receipts/logs and bindings to checkout, build role and machine. No Game/Editor substitution. Independently inspect actual build/toolchain and version-specific target receipts. A build is not a cook, package or launch.
4. Optionally run this **read-only static check** immediately against protected local files. It compares declared independent plan against recorded output identity and current file bytes/timestamps, not authority or native receipt semantics. Use trusted scratch, one clock and filesystem, no file copying or touching between build and check, and separate verified clean-run logs. File last-modified time is not a proof of creation; a forged or post-retimestamped record can still look coherent. Never derive a runtime result from this guard.

    python3 -B f03_preflight.py probe --project /authorized/path/Blank.uproject \
      --build-tool /authorized/path/to/BuildTool --output-root /private/scratch/new-run-artifacts
    python3 -B f03_preflight.py check --plan expected-local.json \
      --run observed-local.json --artifact-root /private/scratch/new-run-artifacts

Both JSONs require schema fps-game/f03-static/v1, purpose f03-clean-empty-client-and-server, planner_acceptance false, same unique run_id and pinned 40-character checkout, plus pins: engine_build, compiler, linker, platform_sdk, plugin_manifest (nonempty strings, exact captured identities). The plan has expected_targets with exactly Client and Server. Each has target_type equal to role, target_name identifier, platform, arch, configuration Development. The run has targets with the same expected identity fields, integer process_exit_code per role and artifacts (binary, native_target_receipt, build_log). Each artifact has relative path (no links or dot segments), nonzero size in bytes, and lowercase 64-character sha256. Run-global fields: process_exit_code, integer Unix started_ns and finished_ns, initially empty initial_output_entries, and before_run_cache_check with exactly project_binaries, project_intermediate, project_saved, project_ddc, shared_ddc, author_plugin_cache, project_target_outputs (all observed false, not omitted). For commands, use the already-authorized local paths; do not store credentials or EULA details. Exit 0 means static checks only; exit 2 means blocked or invalid. No engine or planner state operation occurs.

## N01 and pale graybox

N01 waits for F09, which waits for F07 and F08. F07 needs F03. F08 needs F03 plus human F05 **and F06** (both after F01): the F06 dependency comes from live v7, not the raw pilot table. Only after that, run the actual empty packaged dedicated server locally in isolation; record independently expected and actually observed build/mounted-map IDs, native readiness log, shutdown request and observed clean exit. Plant a wrong-map/wrong-build negative and reject it even if the process starts. Empty editor or freshly built target is not N01; the actual two-client run is N02, later. No socket or engine process started here.

See PALE-GRAYBOX-TRANSFER.md for the downstream scale/collision/route sequence. Rollback: discard only the detached scratch output. No source, planner, asset or branch was edited remotely by this lane.
