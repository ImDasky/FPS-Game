### Quick review

Run from the extracted v7 project root with Python 3.11 or later. The guide, screenshots, HTML viewer and data fixtures are usable without an engine. `verify.py` runs four Python suites. `kit/audit.py` checks stored evidence. `kit/experiments.py` reruns the known failures and the sightline isolation tests.

```sh
python -m pip install -r requirements.txt
python -B verify.py
python -B kit/audit.py
python -B kit/experiments.py
python -B dot.py --inspect yard.k_service
python -B dot.py --next
```

The integrated exports are snapshots. For executable decisions use `dot.py`, a clean state, versioned inputs and the receipt procedure in the root README. No worker, version control system, engine instance or remote account is connected. The examples have no approval standing. The 03.5 cards require explicit positive tests, including for a documented absence.

**Editable scenes.** The two large Blender files are in a separate archive, Freight-Yard-Scenes-035.zip. Extract it into a folder called scenes next to the v7 folder. Open Freight-A.blend or Freight-B.blend in Blender 4.3.2. Each bay has a named parent and collection, local transforms, material assignments, camera rigs and packed texture maps. Each source is a high-resolution art fixture. Moving a parent by hand does not regenerate yard-side objects such as bollards, drains or lights. Use the compiler to change placement consistently.

To verify both exact distributed files, run the following. Supply the Blender executable as an optional second argument if it is not on PATH. The utility reads the file hashes, runs separate Blender processes, validates the measured profiles, world edges and portal tests and reports whether each full result matches. The exact-report comparison can differ on other software versions. A changed source must be measured as a new candidate rather than passed as the original.

```sh
python -B kit/check_scenes.py ../scenes
```

### Repaired first site

The two original kit references use 33 packed images each. The v7 first-site review uses Freight-Repaired-A.blend with 56 packed images. The planner recognizes its measured digest during fit. Each of the 20 part reviews then requires the repaired scene and its matching readback. The original baseline remains usable for the kit audit. Site B has no corresponding repair. See remediation/README.md for details.

### What to put in a receipt

The regular DOT checks for distinct authors and reviewers, record locations, input pins, all required files, hashes and local plus inherited challenges remain active. Unmeasured evidence slots are inspected externally. A string identifying a capture is not proof that the capture is valid.

| Job or file | Contract and limitations |
|---|---|
| survey and brief | Add fields from `kit/forms/observation-extra.json` to each standard observation. Record kit, run, module, different neighbor, datum, different control and state, and an attribution of observed, measured, specified or documented_absence. The catalog names the independent origins. Generated work cannot answer a physical question. Acquire further rights before using third-party material as an input. |
| metrics / contract | Freeze the canonical library revision, SHA-256 of the prior construction JSON, mm basis, grid [200, 100], named platform, 20-player target and signed positive limits for seam, GPU time, resident memory and trace error. Blank limits are deliberate. |
| solve / layout and trials | Emit A using `compile_run`. Submit the exact `stress()` summary and inspect all per-case results in `kit/lab/trials.json`. These checks fix the approved domain for this fixture. New dimensions need a reviewed revision. |
| service / sockets | Supply a map of all five host keys to their local outlet coordinates. Run both marking exclusions. Retain the known 620 mm obstruction separately. |
| variation / bank | One JSON object with five host keys. Each maps to its corresponding panel record, including full pre-cut addresses, stock identity, local wet inputs and height digest. Review the actual source arrays independently. Signatures and hashes are not a broad visual test. |
| fit / readback | Use the A saved artifact in the merge scene slot. The reader records its digest, layout identity, map count, transform roots, edge counts and peaks, panel extents, inlets, lining and proxy boxes, labeled segments, hits and seated screws. Review actual sections as well as summary values. |
| repeat / crops | Supply a non-pickled NPZ archive containing equal-size scalar grids reference, planted and different, at least 16 × 16. The positive control must be changed in gain or offset and correlate above 0.98. The different example must score below 0.8 in this exercise. Keep anonymous image review and exception reasoning separate. |
| runtime / second | Bind each source digest to a named cooked build and agreed platform. Submit 20 trial combinations per site across two gates, two directions and five modes with capture IDs and parity verdicts. The independent load requirement is a 20-player session. Record costs and trace deviation. The second build and scene hashes must differ from the first. Human review must inspect the captures, timing, network and actual build provenance. |
| reorder / isolation | Supply the B layout plus changed, stable and moved lists and the original scene SHA-256. A moved local definition can remain stable. Any uncontrolled definition change is a hold. |
| transfer / readback | Submit B's own source and readback. Rerun the world checks and paired stock test. Reusing A fails. |
| release | Name the exact supported scope, deterministic and human controls, outstanding limits, rollback and downstream consumers. No local result publishes content. |

### Rebuild the measured fixture

Use a disposable project copy. Keep the distributed original files and evidence unchanged. The following commands create a new high-resolution stock lot and derive spatial fields, geometry and coating maps. The lot directory must be fresh. The study used NumPy, SciPy, Pillow, Python and Blender 4.3.2 with CPU Cycles. Allow several GB of memory and working storage. The scenes include dense geometry. Rendering time depends on hardware.

```sh
mkdir -p work/data work/render
python -B kit/layout.py
python -B kit/lab/stock.py work/lot
python -B junction/lab/coating.py work/data
python -B kit/lab/panels.py work/lot work/data
blender -b --factory-startup -t 8 --python-exit-code 1 -P kit/lab/scene.py -- work/data work/render 1840 52 A save yard.lit yard.clay eye.lit eye.clay turn.lit turn.clay glass.lit joint.lit
blender -b --factory-startup -t 8 --python-exit-code 1 -P kit/lab/scene.py -- work/data work/render 1840 44 B save yard.lit other.lit yard.clay
blender -b work/render/Freight-A.blend -t 4 --python-exit-code 1 -P kit/lab/reopen.py -- work/A-check.json
blender -b work/render/Freight-B.blend -t 4 --python-exit-code 1 -P kit/lab/reopen.py -- work/B-check.json
```

End either scene command after `save` to skip its renders. For a new candidate compare each result to its own scene and the corresponding declared geometry. For example, the following checks A. Repeat with B. Source digests may change on a fresh build.

```sh
python -B - <<'PY'
from kit.audit import verify,read,compile_run,check
from quality import digest
from pathlib import Path
for k in 'AB':
    m=read('work/'+k+'-check.json')
    check(m['source']==digest(Path('work/render/Freight-'+k+'.blend')),'Wrong file')
    print(k,verify(compile_run(k),m))
PY
```

The generator reuses local fields in the two layouts and changes the service cut and rear depth. A genuinely new part family needs new local stock, anchors, protected zones and reference claims. `kit/layout.py` implements the five roles for this named fixture and rejects unsupported topology. The layout sweep is not a general floor-plan generator. It does not implement structural analysis, automatic artistic sign-off or gameplay validation.

### Maintain the branch

Edit `kit/steps.txt` for the work register and `kit/library.json` for geometry parameters. Update the corresponding catalog, state, reviewed expectations and regressions whenever the design changes. Keep a complete set of measured reports bound to the matching artifacts. All assembly code and external inputs that affect production must be recorded in a version manifest. The planner also pins selected local sources. Run these commands on a working copy to refresh planning exports and guides.

```sh
python -B response/export.py
python -B history/export.py
python -B junction/export.py
python -B kit/export.py
```

The following optional steps use the reviewed files in `kit/lab/plates`. They require ImageMagick 7 and WebP, Bash, DejaVu fonts and Node.js for the control test. The Node test uses a DOM stand-in. It verifies state changes and media bindings without launching a graphical browser.

```sh
python -B kit/view.py
node kit/check_view.cjs
bash kit/board.sh
```

The root SHA256SUMS belongs to the distributed project. Regenerating reviewed files creates a new revision. Review differences before writing a replacement manifest.
