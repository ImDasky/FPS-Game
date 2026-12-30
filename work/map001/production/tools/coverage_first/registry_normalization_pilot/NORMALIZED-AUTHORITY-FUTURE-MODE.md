# Future normalized-only authority if the actual expanded connector path becomes unavailable

Current 115 registry remains **dual-snapshot**: exact expanded physical Git body is still readable, normalized known-root reader is independently pinned. Do not switch authority or infer a connector limit just because the file approaches a nominal size. Prefer keeping current expanded compatibility bytes if the authorized writer can still publish them and the known root normalized reader avoids fetching the large file.

If an actual expanded write/transport limit blocks continued metadata publication, or the root explicitly opts into normalized authority after checking active known consumers, use the separate v2 proposal workflow. The root must explicitly elect this mode and state the actual limit/tradeoff. It is **not** an automatic fallback. No deletion or rewrite of last verified physical expanded compatibility body; no claim unknown external readers have migrated.

## Clear metadata semantics

- `current_expanded_projection`: exact current complete JSON bytes reconstructed from normalized shards. Has a reproducible Git blob identity, SHA-256 and size, but **physical Git file current = false**. Do not claim that blob/path is now an actual current physical Git file.
- `historical_expanded_compatibility`: actual retained historical physical expanded file path, last verified current commit, exact Git blob/SHA/bytes/count/as_of. Its pointer remains for historical compatibility, explicitly **HISTORICAL_NOT_CURRENT**. Any unknown legacy reader that only opens that path is not current; tell affected known consumers and offer byte-exact isolated projected legacy output.
- `registry_authority = normalized-only`, `registry_legacy_pointer_only = true`, projected expanded Git identity, receipt path+blob, and exact historical compatibility object in the small current index. Authority and actual current count/status fields must update coherently with the receipt and changed normalized shards.
- Version 2 receipt uses a separate explicit schema. Existing v1 dual-reader should reject it, not silently use old compatibility or infer current state. Current reader validates actual same-commit root index and receipt Git API identities, exact current manifest and all active shards, and confirms actual historical compatibility file Git blob still present at that commit. It emits full exact projected legacy JSON or report summary; never fetches the huge historical raw body after its last exact verification merely to obtain current state.

## Root-only generation, publication, recovery

1. Start from actual independently fetched and confirmed previous coherent normalized remote receipt, current index, and full active normalized set, with exact verified publication commit. The last physical expanded compatibility Git blob must still exist and be confirmed; for the initial switch it equals the prior dual current projection. Subsequent v2 updates retain that same historical identity. No source loss is implied.
2. Verify the newest actual asset/source receipts and category states in the existing project as usual; actual evidence source commit is separate from virtual metadata projection. Reconstruct previous current full JSON locally via the known verified root normalized reader; deterministically apply actual authorized record updates. Make exact patch+target normalized shards. Keep all actual source/body hashes and acceptance flags unchanged except genuine authorized state changes.
3. Prepare local target index input from actual category/draft summary. Propose separate v2 receipt and final current index with explicit election. No circular identity: receipt records the local proposed index input identity, not a claimed actual future published index. Final index includes final receipt Git blob after receipt generation.

    python3 verified_normalized_authority.py propose <prior-verified-normalized-dir> <prior-verified-receipt> <actual-prior-receipt-Git-blob> <prior-current-index> <actual-prior-index-Git-blob> <actual-root-verified-prior-publication-commit> <actual-historical-compatibility-Git-blob> <target-normalized-dir> <target-exact-projected-json> <target-index-input> <actual-new-evidence-source-commit> <new-proposal-dir> --explicit-root-election

Record the actual previous remote readback and exact source evidence commit separately; this helper never checks Git/network itself and cannot confer authority. It proves exact transition and target projection only.

4. Verify the proposed v2 receipt and index locally. Build exact changed-only root handoff containing new/changed shards, v2 receipt and current index together, not the historical expanded body. Root verifies actual prior remote still matches and publishes coherently. Preserve old expanded raw file byte-for-byte; do not delete retired metadata files automatically.

    python3 verified_normalized_authority.py prepare-handoff <target-normalized-dir> <proposed-receipt> <proposed-receipt-blob> <proposed-current-index> <proposed-current-index-blob> <actual-historical-compatibility-Git-blob> <prior-verified-normalized-dir> <actual-root-verified-prior-publication-commit> <new-changed-only-root-handoff.json>

5. After root publication, pin exact new Git commit, fetch actual receipt and current index independently, actual historical expanded path **metadata Git blob** and actual normalized manifest; use `fetch-plan` to identify all active normalized shards, fetch same commit. Run strict v2 reader before using current report. Where legacy current bytes are needed, materialize locally in a NEW isolated path, not over historical canonical file.

    python3 verified_normalized_authority.py fetch-plan <actual-receipt> <actual-receipt-Git-blob> <actual-manifest>
    python3 verified_normalized_authority.py read <actual-receipt> <actual-receipt-Git-blob> <all-actual-active-shards-dir> <actual-current-index> <actual-index-Git-blob> <actual-retained-historical-expanded-Git-blob> --summary

Source bodies, approval state, category manifests, branch protection and user reporting rules remain as before. This is metadata authority only and does not prove any asset complete, integrated, rendered or agent live. If unknown external readers require current physical expanded, they must explicitly opt into projected output or the root must continue a supported full expanded publication path. Never hide that distinction.

The included trial is explicitly **synthetic authority switch** using actual verified 106 remote prior body and actual pinned 115 target metadata. It does not switch the present 115 dual snapshot. Actual v2 publication/readback requires a separate root decision and real future connector evidence/authorized source update.
