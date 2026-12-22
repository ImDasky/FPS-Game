### Read the package

Open the standalone viewer locally with JavaScript enabled. The two controls work on section calculations. Use the original PNG files in `junction/lab/plates` for close inspection. The packed Blender project is supplied separately as **Gate-03-Assembly.blend**. Place a working copy beside the extracted v5 folder to use the example command below. The archive contains the generators, plans, evidence and plates. No Blender installation is needed for the scheduler or the stored evidence checks.

Run these commands from the extracted v5 root in a clean Python environment. The full verification runs four suites in separate processes. `--inspect` describes a row without issuing an approval or bypassing dependencies.

```sh
python -m pip install -r requirements.txt
python verify.py
python junction/audit.py
python dot.py --inspect gate.j_floor
python dot.py --next
```

To measure the delivered scene again, use Blender 4.3.2 with its Python runtime. Leave the distributed snapshots intact. The second command compares the measured results to the model, verifies the scene digest in the report and prints whether the original bytes and original readback were reproduced. A rebuilt scene may have a new digest even when the contact checks still pass.

```sh
blender -b ../Gate-03-Assembly.blend -t 4 --python-exit-code 1 -P junction/lab/readback.py -- fresh-readback.json
python junction/recheck_scene.py ../Gate-03-Assembly.blend fresh-readback.json
```

### File contract

Use the project README for the general receipt schema, evidence directory, review roles and immutable input pins. `junction/forms` contains deliberately incomplete JSON shapes. The files in `junction/lab/data` are fixtures. Copying one does not create an accepted task. All 03.4 cards require a pass including an explicit absence test where appropriate.

| File label | Typed checks and review obligations |
|---|---|
| observation-extra | Add the eight fields to the normal stage 01 observation. Give distinct host and guest, distinct control and state, and an attribution of observed, specified, measured or documented_absence. Use the accepted kind and origin count from the catalog. Source rights remain separate. |
| datum | Match the bay, clear triplet, proxy depth interval, mm units, +Z up, −Y out and SHA-256 of the supplied graybox JSON. Enter project-approved nonnegative limits for contact, seam, trace distance, GPU time and resident memory before evaluation. |
| cut | L, R and H each contain lining width then reserved gap. The rough triplet gives left X, right X and head Z. The checker recomputes these and rejects invalid limits. |
| edge | Supply a NumPy NPZ archive of finite floating arrays. Use a and b of shape N × 3 in ordered world mm, stations of length N increasing, and axis_a and axis_b as unit 3-vectors. The expected turn is +X to +Y with cross product +Z. N must be at least three. Compare every position with seam_mm. This contract is for this hand. |
| fixings | A list with distinct IDs, named hosts, seat and back on a shared axis, radius and available margin. The checker requires at least two, fit within contact_mm and full radial support. Review completeness against the eight intended positions and the actual mesh. |
| envelope and sweep | Provide one record per L, R and H with nominal cut reserve, liner, gap, zero offset, limits and allowances. The validator checks the cut binding and recomputes trials, min and max. |
| paths | Include normal, short, long, swap and sealed. Each active entry gives source, first receiver, world hit, world foot and drop. Sealed must be empty. The checker tests receiver classes and selected changes. Independently check geometry and persistence. |
| clay and finished | Supply matched image files. A detectable change is tested. Matching camera, exposure, meaningful relief and a usable failure control require review. |
| rays | Use the ordered probes array in the fixture readback as the format. Each entry holds a, b and first. The last is null or a pair of object name and world hit. The checker tests endpoints, on-segment hits and expected clear or blocked classifications. |
| readback and source | Bind source and construction to the delivered file and the model submitted at assembly. Repeat the query probes and at least three edge errors. The separate fixture audit checks more fields, including support and recessed fasteners. |
| runtime | Match the site cook build and platform and hash the reopened source in artifact_sha256. Supply measured cost and trace limits, ten unique direction and mode combinations, parity results and capture identifiers. Independently inspect actual logs, traversal, configured collision and both clients. |

Other evidence slots are reviewed artifacts. The planner checks the files and hashes. It cannot establish that a claimed observation, screenshot, human decision or client measurement is authentic. Any unresolved control, changed host or missing receiving build stays on hold.

### Rebuild in a disposable working copy

The pressure on disk and memory is greatest during stock manufacture. Use a fresh work directory for every changed input. The stock tool caches intermediate source panels beside the data directory. The commands below reproduce the fixed nominal fixture. The scene reads the construction model and drain registration from `junction/lab/data`, while generated textures and depth enter from `work/data`. The reader expects the original panel shapes. A new layout requires new registration, probes and independent expected results.

```sh
python -B junction/model.py
python -B junction/lab/stock.py work/data
python -B junction/lab/coating.py work/data
blender -b --factory-startup -t 8 --python-exit-code 1 -P junction/lab/scene.py -- work/data renders 1680 48 save gate.lit jamb.lit toe.lit corner.lit head.lit gate.clay jamb.clay toe.clay corner.clay head.clay
blender -b renders/Gate-03-Assembly.blend -t 4 --python-exit-code 1 -P junction/lab/readback.py -- work/readback.json
python junction/recheck_scene.py renders/Gate-03-Assembly.blend work/readback.json
```

End the scene command after `save` to skip rendering. Keep the original plates and readback with their source. Publish a new set only after review. The original images used Cycles, 48 samples for the finished entrance, 30 for the finished details and 20 for clay. The entrance is 1,680 × 1,050. The four detail views are 1,360 × 850.

To regenerate the guides, forms and plans in a working copy, run the following in order. The last two commands rebuild the viewer and board from the reviewed plates at the original paths. Copy any newly reviewed plates there first. These commands also need ImageMagick 7, Bash and the DejaVu fonts.

```sh
python -B response/export.py
python -B history/export.py
python -B junction/export.py
python -B junction/view.py
bash junction/board.sh
```

Edit `junction/steps.txt` to revise the work cards. The integrated planner reads these definitions directly. Store actual external input revisions and toolchain digests in run state. Never edit a signed manifest to make a changed file appear current.
