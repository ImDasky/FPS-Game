# DOT workshop 02 · quick start

Read **FPS-Primitives-02.md** for the research and full cards. The archive includes precomputed results, so reading it needs no setup. The scripts operate on local files. They cannot issue jobs in a DOT account, retrieve sources, approve usage, install plug-ins or publish assets. Keep this kit separate from the original branch 01 folder.

## Inspect in five minutes

1. Open `bench/Field-study.png` for the plotted numerical fields. The tiles use normalized axes. Do not measure physical dimensions from this plate.
2. Open `bench/Section-study.png` or `bench/Section-study.blend`. From back to front are the clean control, the 120 mm specimen and the 180 mm specimen. Orange indicates the cut. Use the supplied OBJ files for other tools. Vertex coordinates are millimeters with +Z up. The Blender scene converts them to meters.
3. Inspect `chip-audit.json` and `reference_requests.json`. The current demonstration case has no approved production operations. The technical bench is independent from the production queue.
4. Inspect `filter-diagnostic.json` and `transfer/anchors.json`. The 24 placements belong to cell IDs, in millimeters. The two placed-depth maps are numerical tests of the same list. They are intentionally sparse.
5. Find a field in `bench/manifest.json`. Each pair has an editable function in `make.py`, a single-channel float32 NumPy array and an unsigned 16-bit linear grayscale PNG. Read normalized values by dividing integer codes by 65,535. Use data settings. Check orientation and bit depth in your importer. The top row is minimum V. Discrete IDs need nearest selection and decoding. Avoid treating alpha, height, roughness and coverage as interchangeable.

## Run the planner

Use Python 3.10 or newer from this extracted folder. Planning needs only the standard library. Commands are in shell syntax. A local path supplied through --catalog can point to a working branch 01 register. The original snapshot and its checker are bundled in ref01.

```sh
python3 plan.py --families 07
python3 plan.py --families 07 --hold S04
python3 plan.py --families all --json
python3 plan.py --intake > next-register.json
python3 ref01/check.py --catalog next-register.json --routes desk,survey
python3 plan.py --families 07 --catalog next-register.json --state empty-state.json --json
```

Use a fresh destination for the redirection. The intake switch prints the original sources and questions plus all eleven new research requests. Add real evidence to a versioned working copy and run the original review process. The branch 01 checker still displays its original consumer list. The branch 02 planner evaluates the extra questions for the selected families. Preserve the question IDs when authoring follow-ups. Change the graph explicitly for another project.

The archived plan has 113 unique definitions. A selected family expands the common first and last cards. Adjacent checks may be batched. The planner suggests at most one ready task per actor. Complete the initial consumer records for each family to expose more concurrent work. It does not lock paths or detect workload outside this file.

### Receipts

Begin with a copy of `empty-state.json`. Insert accepted receipts keyed by the exact instance returned by the planner. Supply the matching input pin and the fields shown below. This is an illustrative structure only. A receipt should identify an actual review record.

```json
{
  "receipts": {
    "01/02.00.01": {
      "input_pin": "copy from current eligible_batch item",
      "author": "role or person ID",
      "reviewer": "independent reviewer ID",
      "artifact": "versioned output locator",
      "revision": "1",
      "decision_record": "review record locator",
      "accepted": true
    }
  },
  "reference_releases": {
    "01": {
      "reference_pin": "copy from current families report after evidence review",
      "scope": "exact authorized action and physical claim",
      "record": "reference release locator",
      "reviewer": "responsible lead ID",
      "human": true
    }
  },
  "extra_questions": {}
}
```

Human checkpoints also require a human flag on that receipt. For a direct file derivative, extend the selected family's extra_questions with the relevant file-use question, such as Q09, before commissioning. The shipped studies are analytic. Their reference requirements default to link research. Other projects must make every intended use explicit. The software cannot detect an omitted permission requirement.

If a source, receipt or pinned input changes, affected checks must be revisited. A proposal with stale receipts must not overwrite the last accepted release. The check for a reviewer's identity compares recorded names only. Store the real approval and version history independently. A printed task indicates eligibility for scheduling only. A checker's successful exit includes cases with gaps. The release decision belongs to the authorized project lead.

## Rebuild the synthetic bench

The build and tests require NumPy. The plate additionally uses Matplotlib. See the manifest for the tested Python and NumPy versions. The plate was plotted with Matplotlib 3.10.8 and the independent 3D check ran with Blender 4.3.2. For the default recipe, use an empty output name.

```sh
python3 make.py trial
python3 anchors.py trial-transfer
python3 sampling.py trial
python3 plate.py trial
blender --background --factory-startup --python-exit-code 1 --python scene.py -- trial
python3 test_workshop.py
```

The Blender command imports only the locally generated OBJ files in the given folder, tests the meshes and creates a diagnostic scene and render there. Run it in a fresh background process. The numerical test suite checks the bundled baseline and independently rebuilds it in a temporary folder. It does not launch Blender, a game client or a human review.

For experiments copy the recipe and run `python3 make.py trial-b --recipe variant.json`. The procedural examples have bounded assumptions. Changing physical span or axes may also require changing the functions. The anchor demo, plate labels, regression expectations and tests target the supplied recipe. Do not rewrite baseline thresholds to accept a new design without documenting why. The controls are deliberately simple. In particular, the one leaf is synthetic, the grooves are analytic, and the runoff field does not simulate fluid flow.

## Hand over to the next branch

Supply the selected family ID, approved scope, editable source, exact contract, pivot and axes, controls, manifest, known rejects, cost and review receipts to the next owner. The graph is data for an orchestrator to read. It is not a native DOT plug-in or a final orchestrator prompt.
