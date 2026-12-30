# Opt-in legacy reader projection, 67-to-77 pilot

**Historical v1 dual-snapshot instructions:** the original dual-reader examples below and their evidence remain valid for historical v1 snapshots only. For the root-elected current normalized-only v2 mode use [read_current_draft_registry.py](read_current_draft_registry.py), [explicit normalized authority contract](NORMALIZED-AUTHORITY-FUTURE-MODE.md) and actual same-commit root receipt/index/active-shard verification. The retained expanded physical file is historical, not current. Current category/acceptance authority is unchanged. No unknown external-reader migration or implicit fallback.

Do not change the authoritative expanded registry pointer, branch workflow, asset source, acceptance state or reporting cadence. Current index refers to expanded JSON directly; repository/external readers have not been exhaustively migrated. A caller explicitly opts into one mode.

- `expanded`: exact current canonical body, independently pinned expected Git blob.
- `verify-both`: read current expanded AND normalized directory, require both reconstruct precisely that independently pinned body. Use this while migrating individual readers. Missing, stale, malformed or corrupted data fails; no fallback.
- `normalized`: only for a deliberately migrated consumer with a separately trusted expanded snapshot identity. The expected Git blob must come from a trusted pinned snapshot, not the normalized manifest's own claim. Preserve unknown fields/order; no approvals inferred.
- `--legacy-output`: write byte-exact output to a NEW isolated destination for unchanged legacy JSON readers, refusing existing destination. Alternatively pipe validated exact bytes. Never materialize onto production canonical paths.

Example:

    python3 verified_registry_projection.py --mode verify-both --expected-git-blob <independent-current-expanded-blob> --expanded observed-expanded.json --normalized current-shards --legacy-output new-isolated-expanded.json

Python consumers may import `read_registry` or `read_registry_bytes` with the same explicit inputs. `report_consumer_view` is a small test/example for actual draft count/status fields and index comparison; it is not the production scheduler, certification, or source validation.

Actual 77 pinned snapshot projection and 67-to-77 patch results are in the companion receipt. A normalized-only write reduction does not accrue while expanded compatibility is simultaneously fully rewritten. First publication must contain every normalized shard, since no accepted previous normalized publication is assumed. Update only changed/new shards after verified coherent prior normalized snapshot; no automatic retired-file deletion. Preserve authoritative expanded until every actual consumer is explicitly audited, migrated and checked on fresh reports. Avoid concurrent writers by the root-authorized atomic snapshot workflow.
