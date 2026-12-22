# Branch 03 • Offline DOT study

Read the chapter for production scope. Open the packed Blender scene in `example` for the original control view. The guide and scene are included so the archive can travel independently.

Tested on Linux with Python 3.12.16, NumPy 2.3.5 and Blender 4.3.2. The planner uses the standard library. For matching the numerical environment run `python -m pip install -r requirements.txt` inside an isolated environment. The byte-for-byte PNG tests depend on the numerical and compression libraries. Inspect decoded differences first if testing on another platform.

## Planning

Run from the folder containing this file.

```sh
python workflow.py
python workflow.py --targets 01
python workflow.py --targets 07,08 --json > selected-work.json
python workflow.py --hold S04
python workflow.py --targets all --json > all-work.json
python upstream/plan.py --intake > working-catalog.json
python workflow.py --catalog working-catalog.json
```

The default depot includes the four presentation and gameplay questions in addition to primitive requirements. Custom producer lists cover their own primitive questions. Define any other required context checks in the actual integration. The role suggestions do not dispatch jobs.

Pass a branch 02 receipt file with `--state02` for the selected upstream family set. Use `--state03` for a JSON object containing a receipts mapping from full task IDs to artifact, revision, author, reviewer, decision_record, accepted and input_pin. Use the proposed pin from the corresponding ready job. The last entry also needs human confirmation. Only record real approvals after checking the evidence. The source scripts evaluate supplied data without authenticating any record. Override the recipe fingerprint with `--recipe` when planning a different job. Planning does not run the numerical generator.

## Numerical study

```sh
python -m unittest -v test_tools
python forge.py run-01
python forge.py run-02 --recipe presets/shallow.json
python forge.py run-03 --recipe presets/extension.json
python probe.py > my-probe-report.json
python sampling.py --output my-area-candidate > my-sampling-report.json
```

Choose fresh output directories. The generator writes the study and refuses to overwrite an existing folder. Try the clean and highwear recipes too. The sampling comparison uses the default depot and four fixed resolutions. It preserves partial-pixel coverage. This is a separate candidate for evaluation. It does not replace the seven center-sampled data channels in the base build.

## Blender

Use the following in a new background process for the run-01 folder created above. The script clears the Blender scene in that process.

```sh
blender --background --factory-startup -t 8 --python-exit-code 1 --python stage.py -- run-01
```

It checks incoming checksums, builds the scene, checks the opening, saves a packed scene, then renders a still. The Blender file is a staging example for the supplied default dimensions. The Python geometry and map study has wider numerical bounds than the approved visual scope, which is currently empty.

## Contents

- The chapter and hierarchy describe 117 checks. The depot route contains 101. The file depot-work.json is a read-only snapshot of that route with the supplied register.
- The upstream folder contains the required branch 01 and 02 source copies and data. The reference catalog stores descriptions and source links.
- The example folder stores the baseline scene, render, stage report, manifest, recipe, geometry and seven linear maps. The numerical manifest precedes staging. The archive inventory covers the subsequent files too.
- The coverage-candidate folder stores two alternate channels for each of four resolutions. Compare both together. The sampling report includes the reference calculation and errors.
- The probe report covers decision sweeps and ten numerical bakes. The automated test log was captured locally. No game runtime or multiplayer benchmark is included.
- The inventory SHA256SUMS lists all packaged files except itself. On systems with sha256sum, use `sha256sum --check SHA256SUMS` from this folder.
