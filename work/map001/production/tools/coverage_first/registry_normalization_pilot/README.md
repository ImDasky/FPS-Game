# Exact draft registry metadata normalization pilot

Read-only-input compatibility tool; not a new canonical asset registry or approval workflow. Keep the expanded draft-coverage-registry.json and existing readers intact until all consumers have been deliberately audited and migrated. Asset source bytes, scores, statuses, evidence paths, approval history and ordered record fields are not changed.

normalize_draft_registry.py packs an exact observed expanded UTF-8 JSON into stable content-addressed path/receipt buckets, one exact ordered shared receipt graph per family group (never infer a family from an empty shared list), and one metadata shard per asset. Receipt identity includes complete path/hash/size object: identical paths with distinct revision hashes never silently merge. Shared source intersections preserve order; uniform family fields are shared only when exactly equal. IDs are collision-checked. Unknown fields remain exact. No actual model, material, texture, audio or other asset body is copied.

Examples (new isolated destinations and verified expanded metadata snapshots):

    python3 normalize_draft_registry.py pack observed-expanded.json normalized --bucket-bits 6
    python3 normalize_draft_registry.py unpack normalized reconstructed-expanded.json
    python3 normalize_draft_registry.py benchmark prior-observed.json next-observed.json --bucket-bits 6
    python3 normalize_draft_registry.py make-patch prior-observed.json next-observed.json exact-patch.json
    python3 normalize_draft_registry.py apply-patch normalized exact-patch.json next-normalized exact-logical-write-plan.json

Pack/unpack/apply-patch refuse existing destinations. make-patch freezes previous expanded SHA and target SHA/Git blob/byte size, ordered header, record order, actual full new/updated rows only. apply-patch verifies exact base, preserves unchanged existing rows, rejects removal, stale base, duplicate IDs and target mismatch, then emits verified new metadata shards and a logical file-diff plan. It never changes a repository. Integrator must publish changed shard bodies with their manifest coherently using authorized workflow. Retired metadata paths are listed only, never automatically deleted. Use same bucket bits between updates.

The observed 54, 59 and 67 snapshots all round-trip as identical bytes. Actual 59-to-67 patch has eight appended rows; application to normalized prior disk state reconstructs actual 67 expanded blob exactly and agrees with fresh direct pack shard-for-shard. Counts are logical serialized/changed write payload bytes, not Git pack storage, runtime speed or estimated production time. Optional 67 metadata shards are a separate historical output, not a current 77 registry or expanded input duplicate. Regenerate on exact next live snapshot.

64 buckets balance substantially smaller historical changed payloads against file count; 256 reduces changed payload further at increased shard file count. Current manifest index references expanded file directly. Repo inspection is not exhaustive external/reporting/scheduler reader audit; do not reduce expanded compatibility updates until all consumers are migrated. Successful normalization is not approval.
