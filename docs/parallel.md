# Concurrent work without competing edits

DOT coordinates up to six specialists when authorised and proven available. The v7 planner decides dependency readiness. The reservation script covers filesystem ownership across clones. GitHub supplies shared history, branches and reviews. Each collaborator needs their own authorised GitHub access. A private repo does not automatically invite people or launch workers.

## One coordinator, separate checkouts

The coordinator names an owner, task, reviewer, budget, rollback commit, input pins and exact editable paths before dispatch. Use unique lowercase branch names. Reserve a single assembly owner for shared scenes, manifests, viewer indexes and planner state. Other agents can consume those files read-only and deliver separate source modules with tests.

From the primary checkout, for an authorised example task, run the following. Replace both example names consistently. Use a different sibling path for each worker. A separate clone also works.

```sh
git fetch origin main
GIT_LFS_SKIP_SMUDGE=1 git worktree add --no-track -b agent/iris/relay-jamb ../fps-iris-jamb origin/main
cd ../fps-iris-jamb
python3 collaboration/claims.py list
python3 collaboration/claims.py claim work/iris/relay-jamb
git lfs pull --include="Range/contact/**,DOT-FPS-Production-v7/examples/**"
mkdir -p work/iris/relay-jamb
cp collaboration/handoff.md work/iris/relay-jamb/HANDOFF.md
```

Use a Python environment per worktree or a shared read-only environment. Git worktrees share LFS object storage. Run each renderer from its own worktree with its own output directory and logs. Some historic scripts always write relative to their source. Copy that source and required neighbours to a private experiment directory before running them. Verify packed inputs. Check write paths in the script first.

### How reservations work

The first successful claim creates the separate metadata branch `agent-reservations` on origin. It contains only claims.json. Never merge that branch into main. List, claim, check and release all read the live remote. Claim and release write one commit there without switching branches. A normal fast-forward push rejects concurrent competing changes. After rejection list again and review the conflict before retrying. No force pushes. A whole folder blocks its descendants and ancestors. Path matching ignores case. Use literal paths, no globs, symlinks or renamed aliases.

These are cooperative reservations. They do not enforce filesystem access, lock an editor or prevent someone bypassing the tool. They persist until release. If the network is unavailable, use isolated scratch space and defer shared edits. If an owner disappears, the coordinator checks their branch, open reviews and unpushed work with them before arranging a release from their branch. Do not silently steal a stale claim. No repository administrator is required for normal use.

### Example division of one future pass

| Agent | Exclusive example path | Deliverable |
|---|---|---|
| Reference | work/atlas/jamb-source | Scale, permission, paired angles and withheld view |
| Form | work/iris/relay-jamb | Jamb profile, neutral views and flat failure |
| Materials | work/fin/paint-response | Coating loss on an already pinned test strip |
| World | work/rue/route | Plain second placement, approach and obstruction |
| QA | work/sol/contact-test | Independent detector and known bad fixture |
| Integration | work/kit/relay-fit | Receiving scene and dependency report after inputs are reviewed |

The columns show compatible ownership. A worker waiting on an unaccepted parent can prepare a test fixture, but cannot accept or propagate that parent. Use the actual planner queue to decide which jobs are ready.

## Submit and release

Update the handoff and run the relevant tests before committing. The scope check includes untracked, staged, working and committed changes against the merge base. It cannot inspect ignored or external files.

```sh
git fetch origin main
python3 collaboration/claims.py check
git add -- work/iris/relay-jamb
git diff --cached --stat
git lfs status
git commit -m "Review relay jamb form with paired controls"
git push -u origin HEAD
```

Open a pull request when authorised. Include the handoff, test results, asset paths, target review and rollback. Hold the claim through review. The integrator compares input hashes and reruns boundary tests after any upstream change. If a binary conflicts, rebuild from the accepted source and settings. Do not choose one side blindly or line-merge a Blender file. The integrator merges only reviewed branches. Merging code never grants a DOT art or game release decision.

After integration or agreed abandonment, while still on the owning branch, run `python3 collaboration/claims.py release`. Check `git status` and `git worktree list` before retiring a worktree. No shared notes file needs simultaneous editing.
