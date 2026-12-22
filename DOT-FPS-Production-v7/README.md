# DOT / Depot · FPS production system v7

**Open [the depot comparison](remediation/Depot-Remediation.html) and [the part review guide](remediation/README.md).** Start with the service aisle in camera 10, then check both routes and the six service profiles. The review includes 16 before and after comparisons, 20 family checks and the measurements from the repaired Freight A scene. The separate editable file is Freight-Repaired-A.blend. Its images are packed. No art or engine decisions have been granted.

**Earlier kit example [Kit-Lab-035.html](Kit-Lab-035.html) and [Modular-Architecture-035.md](Modular-Architecture-035.md).** Compare layouts A and B, try 72 dimension combinations and isolate the change in angled sightlines. [Kit-Study-035.png](Kit-Study-035.png) is the overview. Both original kit scenes are supplied in Freight-Yard-Scenes-035.zip, separately from this source distribution. The kit studies use the previous profile generator and a newly manufactured clay lot. They do not require the older standalone Blender project.

**Previous example [Junction-Lab-034.html](Junction-Lab-034.html) and [Physical-Assembly-034.md](Physical-Assembly-034.md).** Use the five clay and finished pairs to inspect the same entrance. Try shortening the sill or increasing placement error. See Junction-Study-034.png for the still overview. The packed Gate-03-Assembly.blend is delivered separately. The project includes the source generators, readback, evidence and original plates. See junction/CONTRACT.md for instructions.

**Environmental-History-033.md and History-Lab-033.html** cover the previous site study. Compare one leak across four wall sections. Open the local viewer in a browser with JavaScript enabled or inspect History-Study-033.png. See history/CONTRACT.md for commands and evidence formats. Originals are in history/lab/plates. The local 03.3 planner joins brick and metal at the assembly level. Earlier documentation retains historical counts. Use this v7 README and the live graph for current planning.

**Material-Response-032.md** remains the response reference. The integrated 03.2 chapter covers material capture, pigment, reflection, detail, coatings, dust, water, composition, filtering and the cooked receiver. See response/LAB.md to open the Blender project, inspect the maps and reproduce the two four-state studies. The 03.1 chapter is retained for physical form. Where its historical task counts or procedures differ, the live v7 graph and this README take precedence.

**Start a new state for v7.** The planner code and contracts have changed. Re-evaluate existing evidence against the new inputs before issuing any new receipt. The supplied examples are unapproved.

**Start with the review, then run the plan.** This is a local production planner, a set of original test pieces and a regression suite for a proposed 20-player FPS. No worker, Unreal server, external model or publishing service is connected. Use Python 3.11 or later. Development checks used Python 3.12, NumPy 2.3.5, SciPy 1.17 and Pillow 13. Blender 4.3.2 is needed only for the Blender operations. Extract the complete folder before running commands from its root.

- **Physical-Surfaces-031.md** explains the manufacturing decisions, pass conditions, studio references and twelve stock-specific sequences.
- **Regressions.md** lists a concrete way to fail each of the original 82 pilot tasks. **regressions.json** binds 32 recurring defects to all applicable material stages and named pilot jobs.
- **studies/Surface-Studies.blend** includes eight physical meshes with 24 packed textures. Use the camera view and inspect the surfaces under changing light. **studies/Surfaces.png**, **Neutral.png** and **Reverse.png** share framing.
- **examples/** contains the old boxes in images, revised master and GLB evidence. **review/build.py** creates the earlier eight-study viewer with the updated graph. Use response/view.py for the material response viewer.
- **plans/** holds read-only graph exports and incomplete JSON forms. **dot.py** recomputes the live graph and is the authoritative entry point. The individual branch utilities only plan or test their own module.
- **documentation/** keeps previous research and observations with their old paths clearly labeled. The earlier pilot list in **pilot-v1.json** is for comparison. Use **pilot.json** for new work.

## Quick check

Use a clean Python environment. Install the dependencies if needed. The verification utility runs the four test suites in separate processes. No engine or network access is required by the tests.

```sh
python -m pip install -r requirements.txt
python verify.py
python -B remediation/bridge.py
python -B remediation/paths.py
python -B dot.py --inspect yard.qa_lining
python kit/audit.py
python kit/experiments.py
python dot.py --inspect yard.k_turn
python junction/audit.py
python dot.py --inspect gate.j_floor
python history/lab/check.py
python dot.py --inspect site.h_water
python dot.py
python dot.py --next
python dot.py brick --next
python quality.py
python recheck.py
python response/view.py
python response/lab/check.py
python response/lab/probes.py
python dot.py brick --inspect brick.r_water
python review/build.py
```

Open Response-Lab-032.html for 03.2 and DOT-Surface-Review.html for the original physical controls. The PNGs and work cards are embedded. External research links open only when selected. The same test data can be inspected directly in the supplied PNGs, Markdown and JSON files.

The initial plan shows 385 tasks, zero approvals and 78 open questions. DOT can define the pilot while lane E verifies execution access. The default working assumptions are PC, UE5 C++, dedicated server, up to ten per side, one infantry objective, a single rifle, graybox and two dressed encounters. Vehicles and systemic destruction are outside this pilot. Nothing in the study establishes a shipping performance budget.

## Choose the smallest useful scope

| Command | Scope |
|---|---|
| `python dot.py --graph` | 82 original tasks, seven 31-stage material workflows, 20 site stages, 22 junction stages, 24 kit stages and 20 part reviews. All 385 lead to S06 |
| `python dot.py all --graph` | 540 tasks for an explicit all-family review. Avoid this for day-to-day work |
| `python dot.py timber,concrete --graph` | Two independent workflows without pilot or external release |
| `python dot.py --cards` | The indexed set of 1,179 reusable checkpoint definitions |
| `python dot.py --json` | Ready packets, unresolved references, held receipts, input pins and waiting dependencies |
| `python ref01/check.py --catalog reference/catalog.json --json` | Detailed reasons each observation qualifies or fails |
| `python dot.py --hold S01 --json` | Simulate a source hold for this run. Persist a real hold in the source catalog |

The default graph contains 4,027 checkpoint applications across seven material families, site history, junctions, the modular kit and part reviews. These are applications of reusable checks, not a target count of unique assets. Use the same approved evidence where consumer, input, revision, dimensions and scope still fit. State why it transfers. Author only the missing part.

The 03.3 site_families list sets the participating assembly stocks. To add a site stock, bind it to a suitable consumer before the assembly, add it to site_families and rerun the topology check. The default bindings are fired brick to opening import B09 and seam fit K05, coated steel to doorway K04, molded polymer to V11, woven fabric to V12 and V13, concrete, rubber and glass to K05. Gate-03 requires brick, metal, concrete, rubber and polymer in site_families. The freight yard adds glass to site_families. Fabric is a pilot stock outside that list. The B09 import is an intermediate validation step. Approval for reuse comes later. The other five families remain available on demand.

To add a family to a consumer, edit a project copy and pass it with `--project`. For instance, add `"timber": ["K03"]` to bindings to stage a timber part before K03. Test the graph after editing. The depot pilot requires its brick branch. A standalone material target works independently. The all-family command additionally holds S06 for every unbound family.

## DOT operating procedure

1. Start a new state for one scope. Copy state-example.json to a new run folder as state.json. Keep the evidence for that run beneath the same folder. Do not mix state for unrelated target lists.
2. Record the actual input revision in versions for each task before issuing work. Include external file digests, project revision, target platform, renderer, plugin versions, worker capability and test fixture version in a revisioned manifest. Use its immutable identifier as the version string. A value of unversioned cannot be approved.
3. Run `python dot.py concrete --state run/state.json --next`. For each available lane reserve its source paths and evidence scope, name the reviewer and set a time and cost limit. Issue **one** packet. Hold work when access, a reference, a budget or a tool is missing. Replan after every merge.
4. A one_checkpoint packet contains the local objective, specific inherited checkpoint, evidence requirement and a pin. The original role is provenance from the earlier branch. The actor on the integrated row owns the lane. DOT must respect any human action required by the original procedure. Human judgment cannot be delegated to a field in a file.
5. Store the completed card in the work record. Use the optional helper below to check ordering and output a new state. Preserve the previous snapshot and update the authoritative copy through a single writer. Partial work never releases a dependency.
6. When the action is submit_evidence, get the blank receipt, provide the required files and run each local and inherited regression. A reviewer inspects the original artifact, the deliberately bad specimen, the candidate and its next consumer. A person must also approve every row marked human. Keep the signed decisions outside the planner.
7. Put the complete, independently reviewed receipt in receipts under the task ID. Re-run with `--json`. A held receipt has no effect on dependent approvals. Fix the owning input, rerun the smallest reproducer, then follow the affected branch to the consumer. Never refresh a pin merely to silence a failure.
8. Only the designated owner can publish an approved revision for its stated use. The script always returns published false, including when every local receipt is present.

Typical state before the first card, with a placeholder version to replace with a real revision identifier.

```json
{
  "versions": {"concrete.intake": "REPLACE_WITH_REAL_INPUT_MANIFEST_ID"},
  "work": {},
  "receipts": {}
}
```

Example command forms for a POSIX shell. Supply the pin from the current packet, and a real record location. Do not redirect over the input state. Compare the new snapshot and merge it only if the input snapshot is unchanged.

```sh
python dot.py concrete --state run/state.json --next
python checkpoint.py concrete run/state.json concrete.intake 01/A01 "$INPUT_PIN" "$RECORD_LOCATION" > run/next-state.json
python dot.py concrete --state run/next-state.json --next
python dot.py concrete --state run/next-state.json --draft concrete.intake > run/intake-draft.json
```

The helper supports `--na "reason"` for an inapplicable card with a specific record and review. It also accepts --project and --catalog. 03.2 through 03.5 require a positive test of absence for inapplicable effects. Their cards must be passed. Do not issue an exception for a failed check or an unavailable tool. A producer cannot waive every inherited card. The helper creates no approvals. The draft can be generated early for inspection. Pending entries must be resolved before it becomes a receipt.

### Review contract

- The actor mapping limits each batch to lanes A through F plus DOT. Lane A handles gameplay or placement, B networking or primitives, C world construction, D presentation and wear, E tooling and intake, F QA and review. A lane is not proof of identity. An external coordinator must enforce one active assignment per lane between polls and prevent simultaneous writes. The planner has no worker lease service.
- A receipt carries author, reviewer, revision, decision, scope, input_pin, accepted, human, files, checks and trials. The producer and reviewer must be different. An affirmative human flag requires an actual external decision. Do not use a model's self-assessment as acceptance.
- Each file record has a relative path and the SHA-256 digest of its actual bytes. File sets are exact and checked for existence, containment, hash and duplicate content within that submission. Use the suggested evidence/task-ID folder. Do not reference remote URLs in place of files. Store a reference manifest for evidence held elsewhere.
- Each checkpoint record needs result pass or not_applicable, record and an exception reason if applicable. Preserve the record or its signed index in a hashed handoff file. A work entry uses the same structure under work[task].checks and includes input_pin. Its keys must be the completed prefix of the ordered checkpoint list.
- Every task has a local trial. Additional rows inherited from regressions.json require their own trials. Fill in observed behavior, environment and rollback plus the three results. If the deliberately wrong case is missed, stop. A held result is never a pass.
- General pilot rows require four distinct evidence files named baseline, counterexample, candidate and receiving_test. Include the original task-specific evidence in the candidate or receiving packet. On an early planning job the receiving test may be a downstream worker demonstrating that they can use the brief.
- DOT validates structure and selected measured signals. It cannot establish source truth, verify authorship, see that an opaque file is an actual game capture, or prove a visual feature caused an observed shadow. A signed review and trusted build logs remain necessary. The temporary synthetic receipts inside tests have no production standing.

### Depth and rendering contracts

Use the files in plans ending in Template.json. Blank values and false approvals are deliberate. Renaming a file to a requested evidence label does not convert it. Use JSON for structured records, PNG for each neutral frame and NPZ for depth data. Extensions in the stored paths may differ from the labels.

- **basis** uses physical millimeters. Record a nonempty basis linking the stock and reference revision, family and intent from materials.json, positive grid pitch, filter sigma in mm at least one pitch, and an approved maximum sampling error percentage. Each named inspection zone defines a feature or quiet role, low and high bounds for broad, fine and relief spans, maximum tilt in degrees and P95 and peak depth errors in mm. A feature needs a positive broad lower bound. Selective work needs feature and quiet zones. Optical work needs a quiet zone and separate optical evidence.
- **form** supplies a 2D finite float array called depth, scalar pitch and matching boolean arrays keyed by zone. Use an NPZ archive with no other members. Use the same datum, positive direction out of the face, row order, physical extent, camera rig and masks through transfer and cook. Each mask needs 64 or more samples spanning two axes. Keep interior, edge and joint masks distinct. Use a separate diagnostic view for hidden geometry.
- **manifest** shares a rig ID, specimen, receiver, mm units and numeric exposure across neutral left, right and grazing views. The left and right horizontal key signs must oppose each other at matched viewing angles. Grazing is steeper and at least 60° from the surface normal in this fixture. Record the actual settings. Capture all three with applied geometry retained, color maps and bump disabled. Link the three image digests and the depth archive digest. The validator decodes distinct nonblank PNGs of equal pixel dimensions. Inspect their content independently.
- **transfer** requires an exchange file, corresponding reduced_depth, sample_sweep and corner evidence. Provide at least two integer resolutions and two distinct subtexel phases in [0,1). Every combination needs a recorded nonnegative absolute error percentage, zero mask leaks and zero unstable IDs. Record the reference quantity and normalization in the basis. Sweep results are reported by the external producer. Registered depth and transfer errors are recomputed locally.
- **cook** must bind a build and platform to the exact exchange digest, imported depth, motion evidence, performance evidence and gameplay proxy. Capture the real cooked data. Blender import cannot fill this gate.
- **repeat** needs an actual second context, a planted copy that was found, at least two windows, a stable override test and zero unexplained repeats. Keep the visual findings and the seed map separate until after the blind trial.
- **decision** includes the inspection, receiving route and rollback. Approval is narrow. A close-up front surface does not authorize an exposed corner or a distant LOD on a second platform.

To create the physical file, use arrays measured or decoded on the agreed grid. The mask name face must match a zone in the limits record.

```python
import numpy as np
np.savez_compressed("depth.npz", depth=height_mm.astype("float32"),
                    pitch=float(pitch_mm), face=face_mask.astype(bool))
```

### References and changes

The integrated catalog in reference/catalog.json includes the earlier questions, the primitive requests and six stock-specific questions per family. FORM needs a measurement or specification. CONTEXT needs two independent origins. RESPONSE needs calibrated evidence. LOBE requires calibrated angular data. STACK requires an identified section. CHANGE requires a matched event or explicit absence. See the forms under response/forms. The empty or incomplete records are intentional. The earlier ref01/templates.md gives the capture forms. Reference routes in pilot.json start with existing sources and desk research. Add field, survey or time to the relevant route list when acquiring new material. Replan before collecting or accepting.

Physical observations may not descend from a generated study or a rendered preview. A second crop of one photo is still one origin. A new brief revision requires fresh reviews. A changed source, withdrawn parent, missing permission, changed recipe or different evidence invalidates relevant cards or receipts and their descendants. Track external dependencies in versions. A changed planner or core audit invalidates the run's pins. The runner hashes selected bundled generators and current card definitions. It does not watch an external workspace.

The default example uses original generated signals. If using a supplier file, add Q09 and Q11 under extra_questions for B08 or the first affected job, record rights for the exact action and require them before derivation. For a documented moisture pattern add Q08 and R08 to brick.history. Add Q01 and Q02 at K01 when choosing that specific canopy and lintel. Select Q03 only for the sliding-door alternative. For a new claim add a new typed question and link its ID. A reference introduction or external link alone is insufficient.

### Turn a discovered defect into a permanent test

1. Freeze the smallest failure, the last accepted comparison and the real receiving result. Preserve the original input revision.
2. Assign ownership at the earliest incorrect cause. Distinguish reference ambiguity, wrong primitive, incorrect placement, bad bake, altered import and integration errors.
3. Add a unique rule in regressions.json. Include id, owner, fault, control, receiver, applicable stages and explicit tasks. A stage rule applies to future families using that stage. A named task rule only follows the listed work. Add the local challenge in pilot.json for new tasks.
4. Add the failing unit test for a measurable defect or a blind visual protocol with a negative control for a perceptual one. Verify that the old failure is caught and that a legitimate control survives. Repair the cause and rerun.
5. Replan. Confirm relevant pins changed, unrelated work is still valid and no disconnected tasks exist. Repeat review in the next context and an independent second use. Retain the old reject.

For example, a crack that floats across a moved jamb belongs to placement and HOST-01. A good source notch that vanishes in a mip belongs to transfer and BAKE-01. If added detail hides a player from only one approach, route it to READ-01 and the layout review even when the underlying surface is correct.

## Reproduce the studies

Use a working copy. The rendering script writes the sheets and packed scene in place. The study generators are demonstrations and do not issue receipts. The earlier negative control can only be staged through the explicit legacy flag. The current opening exporter averages subpixel coverage. The coverage-candidate folder and sampling report preserve the preceding experiment.

```sh
python tools/forge.py fresh-opening
python tools/area_sampling.py
python brick/skin.py brick/relief
python brick/diagnose.py brick/relief
python brick/transfer.py brick/relief brick/transfer
python studies/samples.py brick/relief
blender -b --factory-startup -t 8 --python-exit-code 1 -P studies/render.py -- 32 Surfaces Neutral Reverse
```

The masonry rebuild reads the frozen tools/example files for a stable comparison, independently of fresh-opening. See brick/README.md for the prior and revised render plates. The studies are single-valued surfaces. Timber end grain, steel returns, glove deformation, panel backs and gameplay collision require their own receiving geometry. The eight Blender samples cannot demonstrate all twelve family workflows.

The current generator intentionally clips some projected normals on the reduced brick. The worst decoded height discrepancy is at X 3 mm, Z 429 mm in the cutout. Inspect the matching edge and neighbor on a return before choosing a gameplay representation. Neither the model nor any of the resulting measurements are approved production tolerances.

## Response contract and planning sources

The new integration lives in response/bridge.py. Edit response/steps.txt for the common work or response/stock.txt for family-specific decisions. Regenerate the indexed exports and chapter with `python response/export.py`. The typed evidence forms are in response/forms and the full acceptance rules are in Material-Response-032.md. Reviewing every named operation in the chapter is useful before a production pilot. Send the worker only its current packet.

The first-class definitions in pilot.json plus the planner generate the expanded DAG. Use plans/Pilot-Integrated.json for the resolved dependencies. The older 82-task list alone cannot enforce either physical form or response. Keep project state and evidence outside the distribution.

## Assembly history

Edit history/steps.txt and history/families.txt for the 03.3 stage instructions. Use `python response/export.py` followed by `python history/export.py` to regenerate the authoritative common exports and the site register. The eight JOIN questions require matched section evidence. The eight SITE questions require matched physical evidence. Five additional site regressions guard crossings, episode order, edit isolation, playing visibility and repeated landmarks. Single-stock commands retain their existing behaviour. The project defaults remain unapproved.

## Physical assembly and next exercise

Use junction/steps.txt and junction/bridge.py to maintain the assembly branch. Run response/export.py, history/export.py and junction/export.py in that order to update the common and branch snapshots. Six assembly regressions cover aperture, feet, edge agreement, contact stacks, water and attachment ownership. See junction/forms for the new typed records. The offline checks do not grant release.

## Modular kit

The yard consumes the existing gate definition, produces a second variable passage and a fixed window, then checks two frontages. Edit kit/steps.txt for packet text. The kit graph checks its own typed controls and contributes to K05, site.h_play and S06. The current catalog adds eight KIT questions plus six glass questions. The seven additional regressions are explicit task bindings. See kit/CONTRACT.md for exact regeneration order and file contracts. Use plans/Kit-Integrated.json to inspect the branch. The seven-stock pilot uses real glass intake even though the original kit panes are opaque. The repaired dispatch window has a modeled room and an approximate reflected shed.

The next useful handoff is an engine representation test. Decide which relief survives as geometry, which transfers to maps, which parts instance, and which channels govern movement or traces. Actual engine movement, performance and 20-player tests remain open.
