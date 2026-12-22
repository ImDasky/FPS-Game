# Reference acquisition and classification · offline kit 1.0

Start with **FPS-Reference-01.md**. The guide includes a studio evidence table, field checklist, worked case and all 83 checkpoints. The kit is an operating design and a small read-only planner. No access to DOT, Unreal Engine or online services is required. It does not configure a DOT account, issue jobs, grant permission, retrieve third-party files or approve work.

## Files

- `hierarchy.json` contains the branch, role assignments, inputs, required outputs and route rules. It can be supplied as context to an orchestrator capable of reading JSON. There is no assumption of a native import interface.
- `depot.json` contains the separate research register with eight sources, eleven questions, twelve observations and nine example consumer relationships. All observations start pending. The same ID in a different register has a different scope.
- `check.py` prints proposed next checkpoints and separately audits an evidence register. Python 3.9 or later, standard library only.
- `test_check.py` tests the planner and coverage rules in memory, with simulated receipts. It never modifies the sample.
- `example-audit.json` is the checker output for the initial desk case, including the resolved predecessor graph.
- `templates.md` contains the run, capture, observation, approval and release forms.

## Run from this extracted directory

```sh
python3 check.py
python3 check.py --find lintel
python3 check.py --hold S02
python3 check.py --routes survey,desk,time --json
python3 test_check.py
```

Choose routes from reuse, desk, field, survey and time. For the first run expect 59 desk checkpoints, A01 eligible, six questions in REVIEW, five in GAP and zero SUPPORTED. Holding S02 moves Q02 to GAP. Search returns inventory matches regardless of current suitability. It does not grant use. All CLI switches operate on the specified local files only.

## Using the planner

Copy the folder for each pilot. Keep a separate state document for each run, brief revision and route selection. A new run begins with `{"accepted":{}}`. An illustrative receipt is shown below. Replace it with an actual retrievable record. Workers submit evidence. Only the coordinator updates accepted receipts after review.

```json
{"accepted":{"A01":{"artifact":"brief/consumer-record.md","reviewer":"lead-01","revision":"1"}}}
```

Run `python3 check.py --routes desk --state run.json --catalog depot.json --json` with your saved state. For H checkpoints include `"human":true` in the receipt. The scheduler rejects skipped prerequisites. Before assigning a task, check availability, permissions and write conflicts and supply the named inputs from the current revision. Do not treat all ready tasks as simultaneous jobs. Limit actual concurrency to the available workers, with at most six plus DOT. If a route changes, start a new run or revalidate previous joins. A closed research task can legitimately return a gap.

## Using the evidence register

Copy the example register. Keep only relevant rows and give every brief its own ID. Bump the brief revision whenever the acceptance policy changes. For each saved observation include the exact source revision, region, claim, basis, limitation and reviewer status. Each observation supports one question. Multiple uses of one source have separate observations. A candidate needs an eligible kind, action permitted in the record, sufficient distinct origins and no disputed observation to clear the initial review threshold. Follow the field forms before admitting new sources.

A reviewer records `author`, a different `reviewer`, `review_record`, `reviewed_brief_revision` and `review` of accepted, pending, rejected or disputed. These are attestations, not authenticated signatures. A version change or source hold removes dependent observations from consideration. Use parent source IDs in `parents` and a dictionary in `parent_revisions` keyed by those IDs. A composite with multiple roots must be split into separate primary evidence claims. Assign the same `origin_group` to mirrored records. Select the independence unit to fit the question.

The `actions` list is an internal restriction. The example uses `cite_link` only. For other uses the checker requires a file ID, digest and rights record and intersects parent actions. The checker examines supplied metadata. It does not inspect external files, verify legal permissions, calculate file digests, establish numerical accuracy, authenticate reviewers, infer independence, prove artists' judgments or determine readiness to ship. It cannot detect false or improperly edited attestations. Restrict register writes and track real sign-off in the project’s authoritative system. Before release, the coordinator must check both the checkpoint receipts and the separate observation audit, then make the human-reviewed release decision. A process exit code of zero means the report ran, including when evidence gaps remain.
