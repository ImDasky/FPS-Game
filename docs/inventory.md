# Where the project lives

Use this as a lineage map. Later experiments inherit selected pieces from earlier ones. Each stage keeps its own evidence and scope. Open HTML locally after downloading the corresponding LFS assets.

| Location | Contents and role |
|---|---|
| [Continuity](../Continuity/Files.md) | [Parent conversation](../Continuity/Production-parent.md), [production branch](../Continuity/Production-branch.md), restore scripts, logs, 54-item original index and [checksums](../Continuity/catalog.json). Treat source accounts and historic local links as private context. |
| [History](../History) | Early context, [original deliveries](../History/Originals), [compressed versions](../History/Archives), window and detail workshops and [both yard layouts](../History/Layouts). Preserve original bytes. |
| [v7 archive](../DOT-FPS-Production-v7.zip) and [extracted planner](../DOT-FPS-Production-v7/README.md) | Planner, jobs, fixtures, tests, references, material branches, brick generator, assembly and remediation. Use dot.py for current dependencies. Examples and older graphs are historical. |
| [Freight repair](../Freight-Repaired-A.blend) | Measured parent for [20-family remediation](../DOT-FPS-Production-v7/remediation/README.md). Keep its evidence bound to this exact scene. |
| [Forecourt](../Forecourt/Review.html) | Contact and water experiment. The isolated yard uses a surrogate reflection stage. Inspect the depot for final placement. |
| [Refinement / Mill](../Refinement/README.md) | Revised freight depot with [part accounting](../Refinement/Parts.csv), aisle and yard evidence. |
| [Workshop / Forge](../Workshop/README.md) | [60-part industrial library](../Workshop/Industrial-Library.zip), [manifest](../Workshop/Modules.csv), [ledger](../Workshop/Ledger.csv), extractor assemblies, glazing, surfaces, and ten industrial studies. |
| [Range](../Range/README.md) | [150-collection library](../Range/Range-Library.zip), [catalog](../Range/Modules.csv), [ten scenes](../Range/Environments.blend), sources, failed attempts, inspection records and close views. |
| [Range contact](../Range/contact) | [Relay receiving scene](../Range/contact/Relay.blend), independent material masters, controls, [probe report](../Range/contact/proof.json) and reproduction code. These later prototypes are separate from the 150 collections. |
| [Collaboration tools](../collaboration) | Shared path reservations, isolated two-clone test, snapshot verification, brick rehearsal and per-job handoff. |

## Snapshot boundaries

The [import manifest](baseline.jsonl) lists all 1,836 paths in the original import commit, including the repository setup files. Each line carries relative path, Git blob ID, LFS flag, byte length and SHA-256 of the actual file. The initial checkout content totals 10,384,838,548 bytes before Git storage and subsequent documentation. The 138 LFS paths include duplicate originals intentionally kept for restore compatibility. The manifest excludes later documentation and itself. Original archives remain present even when their contents are extracted.

Local Python environments, downloaded Blender application and installer, temporary rehearsal output, bytecode and OS caches are excluded. The Blender distribution [checksum list](../.tools/blender-4.3.2.sha256) and [Python requirements](../DOT-FPS-Production-v7/requirements.txt) are included. Earlier saved logs can contain machine-specific paths. Treat them as evidence and resolve inputs relative to the new checkout.

For a new task, pin a commit and identify the exact scene and owning branch. A named file in an earlier ZIP may not have the same contents as a later file of the same name.
