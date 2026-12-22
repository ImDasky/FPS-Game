### Reproduce the lab

Run from the root of a fresh extraction using Python 3.11 or later. Use the included requirements. Blender is needed for rendering. ImageMagick 7 is used only to produce the compact viewer and board. No installation of an engine is needed to run these local controls.

```sh
python -m pip install -r requirements.txt
python verify.py
python history/lab/check.py
python dot.py --inspect site.h_water
python dot.py --inspect site.h_replay
python dot.py --next
```

To reproduce the stock, run these commands in a working copy. The first two output folders must be new. Allow several GB of working memory for the intermediate grids. The supplied history/lab/inputs directory already contains the shader maps, four mesh sections, numerical proof and per-file digests. Use it directly in place of study-data for rendering without remanufacture.

```sh
python history/lab/stock.py study-stock
python history/lab/build.py study-stock study-data
python history/lab/check.py study-data
blender -b --factory-startup -t 8 --python-exit-code 1 -P history/lab/render.py -- study-data renders 1800 28 rain.wide dry.wide bypass.wide clay.wide rain.near dry.near bypass.near clay.near rain.foot dry.foot bypass.foot clay.foot
```

The last arguments are an explicit list of comparisons. A single rain.wide is sufficient for a smoke test. The scene is built in memory and writes the selected PNGs. For interactive Blender inspection, run the script without background mode and supply no comparisons after the sample count. The initial wall uses neutral clay and the camera is positioned inside the comparison loop, so a single named comparison is preferable for a ready-to-view scene. The wall is split at X 1500 and Z 700. Positions, normals and UVs use one source domain.

In a working copy only, substitute validated rerenders in history/lab/plates and the corresponding numerical data in history/lab/inputs. Regenerate the outputs using the following commands. The board needs Bash and DejaVu fonts. The viewer has no network dependency.

```sh
python history/view.py History-Lab-033.html
bash history/board.sh History-Study-033.png
python response/export.py
python history/export.py
```

The lab recipe is specific to this topology, size, crop, camera and event sequence. The replacement crop is a second mould run. Its five cells are merged through a declared transition. Editing the site to use a different domain also requires updating crop, sampling, camera, stamp and test bounds. The code does not parse arbitrary buildings or serve as a general 3D drainage simulator.

### File contracts

Each stage inherits DOT's exact evidence roles, separate reviewer, current pin, trial records, required human decisions and ordered card checks. All 03.3 cards require a pass. For an absent mechanism, submit the real negative, a separate positive tool control and the reason. The JSON files in history/forms have deliberately empty fields. They are not approval records.

| Stage and role | Format and automatic checks |
|---|---|
| h_brief and h_sources | Catalog checks apply at h_sources. Add the extra observation fields in history/forms to complete 01 observations. Allowed attribution values are observed, specified, measured and documented_absence. Use an accepted evidence kind from the question as well. The work list is available at h_brief. |
| h_contract · contract | JSON with site, tier, platform, renderer, camera, baseline, axes, mm and nonnegative budgets. Use one agreed definition of frame cost, residency, normalized seam difference, shimmer and absolute signal error. |
| h_hosts · hosts | JSON list of distinct host IDs with family, frame, integer born tick, exclusive end tick or null, and outgoing ports keyed by target ID. Use contact, fall, continuous or sealed. Cover exactly the configured site families. |
| h_ledger · ledger | JSON list in strictly increasing integer tick order. Serialize simultaneous causes by a reviewed tie rule. Include id, kind, owner, receiver, parents and persistence. Persistence is active, persistent, reset or absence. Parents must be earlier. A cross-host operation requires a nonsealed outgoing port. A fragment, residue, transfer or reset requires a parent. |
| h_water · balance | JSON with positive input and nonnegative retained, drained and outlet in common units. A dedicated positive test requires relative accounting error at most 0.000001. This is a numerical integrity constraint. |
| h_replay · trace | JSON with exact event_ids in order, ledger_sha256 and controls_sha256 bound to the submitted files. |
| h_replay · controls | NPZ containing the matched scalar challenge below. The actual site snapshot is a separate role. |
| h_partition · grids | NPZ containing a nonconstant normalized floating witness named truth and four two-dimensional pages a, b, c, d in lower-left, lower-right, upper-left and upper-right order. Increasing rows point up. Both sides own the same boundary sample. Reassembly must be exact. Include a crossing at both cuts in the first page. |
| h_repeat · repeat | JSON with at least two windows, seed_override_stable, planted_repeat_found and independent_context true, unexplained_repeats zero. Preserve actual crops and blind review separately. |
| h_cook · readback and runtime | NPZ with the decoded array alone. JSON binds that file and the grids by digest, matches target and site, checks normalized decoded error, four budgets, build label, client parity, collision and sightlines. Instrumentation and capture authenticity require external verification. |
| h_reuse · reuse | Same structured repeat record plus first, second and unchanged. The first must equal the contracted site. The second must be different. Additional roles carry the independent site and audit. |

**Matched scalar replay challenge**. All twelve planes must have identical 2D shape. Four boolean masks named reset, protected, eligible and edit each contain a positive and negative region. Eight floating planes named prior, memory, off, pulse, dry, rebuild, original and changed must be finite in [0,1]. Apply these to a deliberately isolated challenge, even where the actual site is clean.

- The prior plane has some earlier deposit within reset. Memory is zero inside reset, bit-identical to prior elsewhere and nonzero in the preserved control.
- Off and dry measure active water only and must be zero. Pulse reaches both renewed and older areas, skips prohibited and ineligible samples, and equals the independent rebuild.
- A planned change must alter at least one sample. The difference between original and changed must stay inside edit and outside protected. Include authorized downstream changes in edit before running the test.

The full wall proof uses a different set of raw diagnostics and a feathered boundary. Do not submit the lab NPZ for the production challenge. history/replay.py provides an ordered scalar composition helper and a registered crop detector. history/transport.py provides the projected transport example. Site teams must supply measured inputs, approved limits and actual decoded results.

**Review boundary**. The checks above validate selected numerical arrays and structured claims. Other evidence roles are checked for path, content identity, freshness and presence. A qualified reviewer evaluates the substance of those files, compares the candidate and planted defect and signs the decision. The planner does not certify capture provenance, evaluate artistic quality or run multiplayer clients.
