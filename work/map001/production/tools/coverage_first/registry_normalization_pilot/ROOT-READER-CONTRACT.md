# Known root/scheduler reader migration — explicit, pinned, lossless

**Historical v1 dual-snapshot instructions:** the original dual-reader examples below and their evidence remain valid for historical v1 snapshots only. For the root-elected current normalized-only v2 mode use [read_current_draft_registry.py](read_current_draft_registry.py), [explicit normalized authority contract](NORMALIZED-AUTHORITY-FUTURE-MODE.md) and actual same-commit root receipt/index/active-shard verification. The retained expanded physical file is historical, not current. Current category/acceptance authority is unchanged. No unknown external-reader migration or implicit fallback.

Keep the authoritative existing expanded registry and its current `manifest/index.json` pointer until intentional migration. The compiler and original asset registry validator read category manifests/original registry independently; **do not alter them** for this metadata-only optimization. The root's draft-report counters and full record readers can opt into this exact compatibility contract. Neither new candidate coverage nor metadata success constitutes asset acceptance.

A root-created **coherent snapshot receipt** at `work/map001/production/manifest/draft-coverage-normalized-receipt.json` is small enough to fetch after a large expanded registry exceeds connector body limits. It separately pins the expanded body identity (Git blob, SHA-256, exact byte length), original source snapshot commit and index identity, exact normalized manifest identity, active shard file/byte count and actual report fields. The receipt MUST be created from the true current expanded registry and corresponding original index, with full exact shard roundtrip. Root owns publication. The normalized manifest is never accepted on its own self-asserted identity.

1. Pin the exact current Git repository commit the root intends to read. Fetch the receipt (ordinary text), and take its **actual Git API blob SHA**. Fetch named normalized `manifest.json` at the **same pinned commit**. Save both unchanged in an isolated working directory.
2. Generate a safe active shard fetch plan. Use exact path strings returned, never discover extra/retired files from an untrusted directory list. Fetch all active shards from same pinned commit (ordinary small text, parallel bounded groups); preserve each raw body and ensure Git identity readback if available. Do not mix branch HEADs.

    python3 verified_registry_snapshot.py fetch-plan observed-receipt.json <actual-receipt-Git-blob> fetched-manifest.json

3. Validate and read. During migration use dual strict verification **while current expanded access is available**; keep independent pinned current index check. Exact legacy raw JSON is returned; existing individual readers can consume a new isolated materialization or parsed output. Root reports may use `--summary` (same verified status fields), but do not interpret statuses as agent liveness or approval.

    python3 verified_registry_snapshot.py read observed-receipt.json <actual-receipt-Git-blob> fetched-normalized --reader-mode verify-both --expanded observed-expanded.json --index observed-index.json --expected-index-blob <actual-pinned-index-Git-blob> --new-legacy-output new-isolated-expanded.json

4. Only explicitly migrated, documented root readers may use normalized-only reading. They still use independently pinned receipt, manifest, all active shard files and full exact expanded source identity. No silent stale fallback, no auto retirement, no reduction of final gate. Root may preserve the expanded compatibility body in the repository even if a specific reader fetches the normalized snapshot.

    python3 verified_registry_snapshot.py read observed-receipt.json <actual-receipt-Git-blob> fetched-normalized --reader-mode normalized --summary

5. For a future verified update, start from the last **actually published and exact-readback** coherent normalized snapshot, reconstruct full prior expanded bytes in local scratch if needed, apply authorized new/updated record metadata, and recompute true target exactly. Use `normalize_draft_registry.py make-patch` and `apply-patch` to create NEW directories and exact changed/new file plan. Generate the new snapshot receipt against exact target+index; publish changed/new shard files, new manifest and new receipt coherently, plus category/status and expanded compatibility records as required by root. First publication without existing verified normalized snapshot requires **all active files**. Retired metadata paths are listed only; no automatic deletion. Never mix source snapshots, overwrite originals locally, change asset statuses/approvals from this tool, or drop expanded compatibility merely because projected readers now work. While expanded is rewritten each batch, normalize-only incremental byte savings are potential, not realized net write savings.

The type/path/receipt guards and full direct deterministic repack intentionally reject corrupted, mixed, stale, omitted or noncanonical active shard data. Known root migration scope is explicit; other external readers are not automatically migrated. Existing expanded source, archive, asset data and repository branch workflow stay unchanged pending root-approved migration.

## First publication and next actual incremental publication

The exact 106 draft source checkpoint has independently pinned expanded/index data, complete lossless normalized snapshot, receipt and actual reader proof. There was no previous coherent normalized publication; do not treat the historical 102 normalized snapshot as a published base. For the initial 106 source, build a full root-only ordinary handoff:

    python3 prepare_normalized_publication_handoff.py latest106-shards64 latest106-snapshot-receipt.json <actual-receipt-blob> new-full-handoff.json --mode full

The handoff covers every active shard and exact receipt body, no expanded duplicate. Root must verify required corresponding expanded Git blob is still current and publish the coherent metadata set before reporting it as available. Verify every active file body and run an actual remote-pinned projection after publication.

For a subsequent real update, reconstruct from the actual published and verified 106 normalized base (not from a hypothetical local directory unless exact remote receipt/shard readback confirms it), generate true current expanded projection and index, use actual source update patch/direct pack, produce a new verified receipt, and use:

    python3 prepare_normalized_publication_handoff.py next-shards64 next-snapshot-receipt.json <next-receipt-blob> next-changed-only-handoff.json --mode changed-only --prior prior-verified-shards64 --prior-receipt prior-verified-receipt.json --prior-receipt-blob <actual-prior-receipt-blob> --prior-verified-commit <exact-root-verified-prior-publication-commit>

The helper only creates the root publication JSON; it does not verify Git or perform uploads. Root alone certifies actual prior remote readback. It fails closed if prior inputs or exact receipt are missing, prints retired metadata paths without deleting anything, and includes new receipt with changed/new shard paths. Continue exact expanded compatibility updates where available and required; known readers explicitly using normalized mode no longer depend on fetching the huge expanded body. Other readers remain on the canonical pointer until deliberately migrated.

### Authoritative current-index pin guard after the first full remote readback

Actual 106 remote readback proved the current expanded API Git blob, exact normalized receipt and index, before this optional stronger field existed. For subsequent root-only source updates, add `draft_coverage.expanded_registry_git_blob` containing the exact current expanded projection Git blob to the small authoritative index, in the same snapshot publication; preserve its existing expanded pointer. Optionally set `normalized_registry_receipt` to the fixed canonical receipt path and/or `normalized_snapshot_receipt_git_blob` to the actual final receipt blob. The snapshot receipt's **source index** remains the original independently pinned source input (before adding final receipt pointer fields); don't recreate it recursively to match the final index. The final same-commit index is separately pinned by the reader API.

Migrate the root report command only after actual remote readback:

    python3 verified_registry_snapshot.py read observed-receipt.json <actual-receipt-Git-blob> fetched-normalized --reader-mode normalized --index observed-current-index.json --expected-index-blob <actual-current-index-Git-blob> --require-current-index-snapshot-pin --summary

With this flag even a same-count/same-timestamp status-only change that makes the expanded target identity differ is rejected. In all modes supplied optional current index pins are checked. Historical reader/proof inputs before the authoritative field was introduced remain readable without the strict flag, but production root reporting should always read the same-commit current index and use strict mode once field is installed. Local preparatory normalized verification (before root publication) does not imply the current remote index is coherent.
