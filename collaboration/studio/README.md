# Join the Map 001 team

[Copy the onboarding prompt](ONBOARD.md) · [Production](https://github.com/ImDasky/FPS-Game/tree/production/map001/integration) · [Reservations](https://github.com/ImDasky/FPS-Game/blob/agent-reservations/claims.json) · [Open reviews](https://github.com/ImDasky/FPS-Game/pulls?q=is%3Apr+is%3Aopen+base%3Aproduction%2Fmap001%2Fintegration)

Every contributor needs their own authorized access to this private repository and permission to create branches, update the shared reservation ref and submit PRs. Work only in the authorized cloud environment. Debian provides Git and LFS storage. No server process allocates jobs. One coordinator per person directs up to six actual workers. One designated project integrator handles shared indexes, canonical scenes, planner state and merges. New contributors do not inherit the integrator's permissions.

## 1. Establish a fresh starting point

Read root AGENTS.md, README.md, START-HERE.md, docs/manufacture.md, docs/setup.md, docs/parallel.md, work/map001/AGENTS.md and their required production references including the relevant family contract and BOM. Follow current instructions over historical reports. Use the Godot 4 pilot. Record account, UTC, staging SHA, capabilities, time and storage budget, approved activities and independent reviewer. Check the real tool availability, access, engine version, holds and any uncommitted changes. No tokens in prompts or files.

Use a clean full-history checkout with origin pointing to ImDasky/FPS-Game. Skip automatic LFS downloads. Run these commands from the repository root in Bash. The helper is read from the onboarding branch only until integrated. Never base a game change on that branch. Inspect tooling before running it.

```bash
export GIT_LFS_SKIP_SMUDGE=1
base=production/map001/integration
git fetch origin "refs/heads/$base:refs/remotes/origin/$base"
pin=$(git rev-parse "origin/$base")
git status --short
git switch --detach "$pin"
board=$(mktemp /tmp/fps-board.XXXXXXXX)
if git cat-file -e "$pin:collaboration/studio/board.py" 2>/dev/null; then
  git show "$pin:collaboration/studio/board.py" > "$board"
else
  git fetch origin refs/heads/agent/studio/dot-onboarding
  git show FETCH_HEAD:collaboration/studio/board.py > "$board"
fi
python3 -B "$board"
python3 -B DOT-FPS-Production-v7/dot.py --next
```

Stop on a failed command. Use assigned planner state/project options consistently. Run `python3 -B DOT-FPS-Production-v7/dot.py --inspect JOB` for the actual planner ID. A category ID is not a planner ID. The default pilot can report unresolved human prerequisites. Never claim they passed.

The board reads the pinned A–S category rows, checks their IDs and totals against the index, shows the recorded queues, reported assignments, current reservations and pending review leads. It cannot tell whether any lead is actionable. Compare open PRs, handoffs, latest commits and actual in-flight work, including unclaimed legacy work. Resolve discrepancies with the lead. For draft facts use only the same-commit strict current reader, receipt and all required shards per work/map001/AGENTS.md. Never schedule from the expanded historical registry. Rebuild the family view in fresh scratch as directed by COVERAGE_FIRST_PRODUCTION.md.

## 2. Pick work with a concrete outcome

Prefer an independent review of a real pending submission in a lane with available evidence. Exclude your own work, active owners, pending duplicate reviews, active claims and stale revisions. If a review already has a PR, coordinate with the author instead of opening a competing review. Choose one unanswered question. Report the exact asset/revision, evidence path, expected result, observed result, reproducible failure or missing prerequisite, smallest correction and the check that would resolve it. No filler PR for an unchanged finding.

| Lane | First useful check when evidence exists |
| --- | --- |
| 01 Architecture | Compare opening clearance and collision to the exact receiving scene |
| 02 Props and storytelling | Check support contact, scale and silhouette against the authored placement |
| 03 Materials and decals | Trace licensed donor bytes and verify UV scale, height convention and channel packing |
| 04 Destruction and technical art | Compare intact and damaged collision, exposed layers and silhouette |
| 05 Infrastructure and vegetation | Verify a road or curb seam in the adjacent fixture, including traversal |
| 06 VFX, lighting, audio and integration | Reproduce effect timing or audio loop boundaries in the intended receiver |

If no eligible review exists, trace one unresolved dependency or reproduce a documented failure with a negative control. Distinguish missing evidence from a failed test. When all meaningful paths are blocked, report why and stop. An empty ready queue grants no work. The coverage-first pilot separately permits bounded held drafts only when its source, ownership, dependencies, capability, recovery and approval requirements are satisfied. Preserve the complete inventory. Never promote a draft or repeatedly test unchanged inputs to fill slots.

## 3. Reserve one task per isolated worker

Use a unique lowercase GitHub login plus a short session suffix as owner. Use a different task slug per branch. In the same shell substitute actual owner, task and exact category ID below. Repeat in separate worktrees. Serialize reservation pushes within a Dot. Assign at most six workers across all open work for that Dot, including reviews. Avoid starting six workers until one reservation and handoff path is proven.

```bash
owner=YOUR-LOWERCASE-LOGIN-AND-SUFFIX
task=YOUR-UNIQUE-TASK-SLUG
asset=EXACT-CATEGORY-ID
branch="agent/$owner/$task"
folder="work/$owner/$task"
git worktree add --no-track -b "$branch" "../fps-$owner-$task" "$pin"
cd "../fps-$owner-$task"
python3 -B "$board" --claim "$asset"
```

Only proceed after a successful push and remote readback with `python3 -B collaboration/claims.py list`. Verify the branch, SHA and full path set. The helper reserves the handoff folder and a shared logical key per ID in the existing claims ledger. Never create files under collaboration/studio-jobs. For a multi-ID issue repeat --claim for every ID in the same invocation. Add --path for every other write tree, shared source, fixture or dependency being modified **before** claiming. Do not edit common files as a worker. For non-asset jobs use claims.py directly with a common agreed logical job key and all write paths. Never make up a second key for the same job.

A reservation protects cooperative participants only. It does not certify readiness, enforce permissions or start an agent. On rejection read the latest board and reconsider. Never overwrite, force, auto-expire or silently steal. A disconnected worker contacts the coordinator. Confirm unpushed work, branches and open PRs before any agreed abandonment. Keep each claim through review.

### GitHub connector only

Use the same production SHA, ID, branch convention and limits. If the connector can read exact blobs and conditionally update files, read claims.json at the head of agent-reservations including its blob SHA. Verify the target work directory and branch are unused. Compare the complete proposed path set to every existing path using the NFC, case-folded, ancestor/descendant rules in collaboration/claims.py. Refuse aliases, globs, symlinks and ambiguous paths. Add only your branch key with base equal to the production SHA, started in UTC ISO format, and paths including collaboration/studio-jobs/<lowercase-id> and work/<owner>/<task>. Update only claims.json on agent-reservations using the previous blob SHA as a precondition. Reread and verify before creating the task branch at the production SHA. Never merge the ledger. If rejected, reload and reassess.

With only connector access, limit work to evidence you can actually inspect. Compare all changed files against the claim, including both sides of renames. Record unavailable planner, registry and native checks as blocked. Do not take a job requiring a missing check. Without safe conditional writes or required evidence, do read-only analysis and report to the owner without publishing or claiming. No alternate task database.

## 4. Submit work and close the loop

Give each worker its own brief, pinned inputs, allowed outputs, negative control, definition of done and stop conditions. Keep ignored scratch private. Record real editor/native, visual and gameplay results separately. Attach a completed copy of collaboration/handoff.md at work/<owner>/<task>/HANDOFF.md plus any required receipts. New binary deliveries require authorized private access and exact readback from a fresh checkout, including file SHA-256, sizes, license and asset revision. Local Gitea testing alone does not establish cloud access. Never send passwords to teammates, bypass quotas, rewrite tracking or treat a pointer as a backup. If remote storage is unavailable, continue eligible ordinary-source or review work only.

```bash
git fetch origin "refs/heads/$base:refs/remotes/origin/$base"
python3 -B collaboration/claims.py check --base "origin/$base"
git status --short
git add -- "$folder"
git diff --cached --check
git diff --cached --stat
git lfs status
```

Stage any other explicitly reserved files individually. Review every diff and run the applicable checks. Revalidate changed upstream inputs before submission. Commit, run the scope check again and push with `git push -u origin HEAD`. Open a focused PR targeting production/map001/integration. Include ID, receiving part, owner, independent reviewer, pins, evidence, actual pass/fail/skip, remaining blockers and rollback. A reviewer reports findings on the submission without editing the author's branch. Authors retain claims through corrections. The integrator alone updates authoritative state after independent gates.

After integration or agreed abandonment, release from the owning branch with `python3 -B collaboration/claims.py release`. Connector users conditionally remove only their exact unchanged claim from a freshly read ledger. Verify release remotely. Never delete someone else's work. Refresh production, claims and reviews before selecting another task. At each handoff or pause report actual workers, IDs, branch/PR links, saved evidence, blockers, claim disposition and next action. No automatic resumption is implied.
