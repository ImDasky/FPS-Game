# FPS Game

An original infantry shooter for **up to 20 players**. This repository contains the DOT production planner, working generators, original assets, experiments, rejected controls and review evidence. The original PC / UE5 proposal has been superseded on this review branch by a Godot 4 pilot. The source prototype is not a packaged game. See [Dot’s active queue](work/dot/relay-entrance-035/GODOT-QUEUE.md) for verified scope and open gates.

![Current close-range cover trial](Range/contact/plates/relay-Outer.png)

**Current decision — HOLD at 03.5.** Compare the relay entrance at first-person distance with the brick control before multiplying variants. The 150 Range collections and 60 Forge collections are draft resources for ten different setting studies. They do not establish ten finished maps or visual approval. [Read the latest handoff](START-HERE.md).

| I want to… | Start here |
|---|---|
| Work as an AI agent | [Repository instructions](AGENTS.md) and [parallel workflow](docs/parallel.md) |
| Build something to the brick standard | [Manufacturing guide and rehearsal](docs/manufacture.md) |
| Find an asset or original conversation | [Project map](docs/inventory.md) and [54 original deliverables](Continuity/Files.md) |
| Check the current planner | [v7 guide](DOT-FPS-Production-v7/README.md), [live planner](DOT-FPS-Production-v7/dot.py) and [pilot contract](DOT-FPS-Production-v7/pilot.json) |
| Inspect the latest experiment | [Relay review](Range/Review.html), [measurements](Range/contact/proof.json) and [known limits](Range/README.md) |
| Recover or verify the project | [Installation and verification](docs/setup.md) |

## First checkout

Install Git, Git LFS and Python 3.12. Use a GitHub account with repository access. These examples use a POSIX shell.

```sh
git lfs install
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/ImDasky/FPS-Game.git
cd FPS-Game
python3 -m venv .venv
.venv/bin/python -m pip install -r DOT-FPS-Production-v7/requirements.txt
.venv/bin/python -B DOT-FPS-Production-v7/dot.py --next
```

For the current review alone, run `git lfs pull --include="Range/**,DOT-FPS-Production-v7/examples/**"`. For the entire project run `git lfs pull`. Full restoration transfers multiple gigabytes. Open `Range/Review.html` locally with its relative folders intact. GitHub's source preview does not run that viewer. Use Blender 4.3.2 for scene evidence.

The repository includes private project transcripts and historic local paths. Keep it private. Never share access credentials with another agent. Repository access, permission to publish and the right to reuse a reference are separate decisions.
