# F02 runner capability: offline Blender probe

**Evidence only. No F02 acceptance, engine test, playable build or Relay art approval.** Code and controls originate at `be942a2dde57232413cd92770fc3d3f1032d11c0`. The diagnostic changed no original asset, reference receipt, or planner state. It belongs to the private review branch, not main. Applying a reviewed revision to main requires Ben's own verification and explicit approval.

## What actually ran

The positive fixture is the project's synthetic chipped jamb; the baseline is its intact match. Both original OBJ files were regenerated with [make.py](../../../DOT-FPS-Production-v7/primitives/make.py) and the unaltered [recipe](../../../DOT-FPS-Production-v7/primitives/recipe.json), then matched against the exact SHA-256 in the project's [archived manifest](../../../DOT-FPS-Production-v7/primitives/bench/manifest.json). These are generic metrology pieces, not a Relay replacement, scanned reference or approved player dimensions.

Blender 4.3.2's native OBJ importer opened both, using authored millimetres at scale 0.001, then saved separate .blend files. A fresh process opened them with embedded scripts disabled. Each kept 29,882 vertices, 59,760 triangles, zero non-manifold edges, and a 120.00001 × 60.00000 × 40.00000 mm world-space envelope. Measured intact minus chipped volume: **530.3012 mm³**; archived analytic difference: 530.3008 mm³. Each positive retained its own geometry signature over transforms, coordinates and triangle-loop order.

The deliberately bad fixture used exactly the same chipped OBJ at scale 0.010 (10×): topology still passed, but the reopened width was 1,199.99997 mm. Both size and volume checks rejected it. The bad .blend was saved and challenged again in the new process; its hash and world-space readback are in the records.

A matched 460 × 280 Cycles CPU capture used 12 samples, fixed seed, camera, light and material. The decoded RGBA bytes of two independent builds were identical for each plate; the file containers need not be. A 2-D picture does not validate collision, gameplay, a render budget, or the intended target engine.

| Intact | Original chipped jamb |
|---|---|
| ![Intact import](evidence/control.png) | ![Chipped import](evidence/jamb.png) |

## What is ready, and what is not

[Live planner output](evidence/planner.json) came from 41 [Git-blob-verified local inputs](evidence/source-blobs.json), not the archived queue, with no example state. The pilot reports 385 jobs, zero accepted, 78 reference gaps, 1,179 cards; the all-family graph has 540 jobs. Only **F01** (signed human brief) and **F02** (runner inventory) can submit evidence. On an explicitly standalone `concrete` target the queue is `concrete.intake`, checkpoint `01/A01`; that does not unlock the pilot's concrete chain, which still requires F05 and F06.

Relay study 05-PJ-01 is an exploratory local form test on a 03.5 receiver, not a dispatched production task. The *analogous Freight A* card `yard.qa_concrete` explicitly requires `yard.k_fit` and `yard.k_view`, which themselves wait on `yard.k_merge`. The concrete card requires a human decision and its inspection says `dispatch: false`. Do not relabel the Relay probe as this job, apply its results to Freight A, or ascribe the pilot's zero receipts to failure of this diagnostic.

- **Verified on this runner:** private GitHub connector read access to pinned source, Python 3.12.16 / NumPy 2.3.5 / SciPy 1.17.0 / Pillow 13.0.0, Git 2.56.1, Git LFS 3.6.1 installed, Blender 4.3.2 real OBJ import / fresh readback / CPU capture, and Node 24.24.0. Six specialist tasks were observed active together; the coordinator identifies their requested launch as Astra 6.2 Max. This does not prove six concurrent editor/GPU runs or an independent attestation of backend model settings.
- **Not demonstrated here:** shell credentials for the private remote (ordinary `git ls-remote` could not authenticate), full authenticated checkout or LFS restoration by this test, licensed UE access, Unreal Editor/commandlet/build tool, a dedicated client/server build, target GPU, named hardware performance, engine import/cook, multiplayer or human play. This probe uses non-LFS metrology controls and is separate from any Relay asset restoration another lane may achieve. No .uproject, .umap, .uasset or .uplugin is listed in the pinned Git tree. No license status is inferred from missing tools.
- **Next bounded step:** independently repeat this Blender claim or attach its evidence to F02 without issuing a receipt. On an authorized, licensed UE runner, repeat the positive and wrong-unit import into a disposable project; reopen and read actual asset bounds (12 × 6 × 4 cm for the correct fixture) and test that the 10× variant is rejected. Record the engine revision, platform, toolchain and device. Separately, the pilot requires Ben's signed F01. F03 (a clean empty C++ client/server build without a local plugin cache) waits on accepted F02; F04 (human-approved measurement conditions) waits on both F01 and F02. Do not infer budgets, grant approval or substitute a different engine.

## Reproduce (fresh folders only)

From a checkout pinned to the base above, with the listed Python dependencies and Blender 4.3.2 available:

```sh
H=work/pipeline/runner-capability-f02
D=.scratch/f02-replay-new
mkdir -p "$D"
python3 -B "$H/scripts/check_planner.py" . "$D/planner.json"
# The original bench/*.obj files can be used directly. To test deterministic source generation as well:
python3 -B DOT-FPS-Production-v7/primitives/make.py "$D/fixtures"
blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 2 \
  -P "$H/scripts/probe.py" -- build "$D/fixtures" "$D/receiver"
blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 2 \
  -P "$H/scripts/probe.py" -- readback "$D/fixtures" "$D/receiver"
```

Result files: [build and negative](evidence/build.json), [independent-process readback](evidence/readback.json), [capability inventory](evidence/inventory.json), [SHA-256 inventory](evidence/SHA256SUMS). The saved .blend files are disposable outputs named `control.blend`, `jamb.blend` and `wrong-units.blend`; the source OBJ digests and tolerances are fixed. GPU, OS, PNG metadata and Blend container hashes are not portable ground truth. The geometry triggers, limits and source bytes are what to verify.

**Handoff:** owner Pipeline; independent review pending. Write scope `work/pipeline/runner-capability-f02/` only. No changes to the Relay assembly, gates, engine, or example state. Rollback: omit this folder or leave it as unaccepted diagnostic evidence. Do not touch main.
