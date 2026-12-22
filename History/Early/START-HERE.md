# DOT • 20-player FPS | Continue from 03.2

**Checkpoint saved 20 December 2026, Pacific time.** The latest integrated release is v3. The user paused after **03.2 · Material response and surface composition** to save the project. The central goal is to design and demonstrate a production system that can build an original, high-fidelity multiplayer shooter in small, independently verifiable steps.

## If the message is “Continue”

Pick up the **production-system design** at the proposed **03.3 · Material variation, environmental history and spatial composition**. Begin with the smallest causal example in [the next brief](Context/NEXT-03.3.md). Research real studio methods, then extend the existing system in a working copy. The user values visible comparisons, runnable checks and granular dependencies. They already saw the brick revision and liked its physical depth. Keep that improvement. Do not restart with a generic FPS plan.

Read these in order. The first two links are short enough to use even if the session has limited context.

1. [Project memory](Context/PROJECT-MEMORY.md) covers intent, decisions, the flat-brick failure, evidence and unresolved work.
2. [Next brief](Context/NEXT-03.3.md) separates the proposed next step from completed work. [User messages](Context/USER-MESSAGES.md) preserves the project requests and feedback in order.
3. [Current manual](Project/README.md) and [03.2 chapter](Project/Material-Response-032.md) define v3. Consult [physical form](Project/Physical-Surfaces-031.md) for 03.1. Use [CONTINUE.json](CONTINUE.json) for machine-readable state.
4. Review [the latest study](Viewers/Response-Study-032.png), [the rejected shape](Project/examples/old-clay.png) and [the revised shape](Project/examples/relief-clay.png). For interactive comparisons open the three HTML files in Viewers locally.

**Two different stopping points matter.** The research and prototype track is through 03.2. The live production plan is still unstarted, with 206 tasks, zero approvals and 36 unresolved reference questions. Its first ready tasks are F01 and F02. No active DOT workers, Unreal build, multiplayer test or signed gameplay approvals are captured here. A request to continue the design means 03.3. A request to execute the pilot starts with the live queue.

## What is in the ZIP

| Location | Purpose |
|---|---|
| Project/ | Complete extracted v3 package, ready to inspect without restoring anything |
| Context/ | Portable session record, feedback, rationale, next work and boundaries |
| Viewers/ | Three standalone HTML studies plus a static 03.2 board |
| Evidence/ | Checks rerun when making this handoff, including actual outputs |
| [History/INDEX.md](History/INDEX.md) | All 26 original deliverables and how to recover any of them by name |
| restore.py, SHA256SUMS | Offline integrity check and optional exact restoration |

## Optional checks after extraction

Use Python 3.11 or later. Run in a clean extraction. No script is needed to read the handoff or open a viewer.

```sh
python restore.py
cd Project
python -B dot.py
python -B verify.py
```

The first command verifies the archive and the original files without writing. The project tests use the dependencies listed in Project/requirements.txt. See [verification details](Evidence/README.md). Keep this snapshot unchanged and work in a separate copy of Project. Earlier files can depend on its unmodified contents for exact restoration.

This is an explicit project record, including the available requests and a technical summary of previous work. A new chat can use it to reconstruct context. It contains no model state, private reasoning, credentials or live sessions. It cannot guarantee identical recall. If a client misses the starting point, use “Open START-HERE.md in the attached ZIP and continue the design from there.”
