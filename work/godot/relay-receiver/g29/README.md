# G29 independent native two-round review

Scope: one manifest-locked Godot 4.8 source project, headless authority plus two distinct native Godot loopback clients. The first-person camera, remote presentation and HUD were inspected as actual engine state, not image pixels or human reactions. The inputs enter Godot's local input path via a private temporary driver; they are not OS keyboard/mouse/human samples. Both rounds used the same two ordinary peer connections, not separately staged scenarios. This review does not establish baseline or revised art quality, a public game, prediction, hosted network play, exports, capacity, or a third/indefinite rematch.

1. Copy the pinned G29 game and launcher into a clean private QA directory. Verify the manifest SHA-256 `5948187690bad6edab5280a611db0db474d0877019a4dd19836955570d340cd4`.
2. Run `python3 -B LAUNCHER/launch_relay.py --project GAME --mode verify --report /tmp/fresh-g29.json`.
3. Run `python3 -B round_audit.py --project GAME --manifest LAUNCHER/source_manifest.json --report /tmp/fresh-g29.json`.

Audit pins all source files and default process entry, checks physical trajectory and player identities/cameras, one qualified capture and both matching result+reset receipts per round, refresh of score and original starts, and empty end rosters. It separately verifies that an ordinary older held intent was filtered before round 2 movement and an ordinary prior result was filtered while round 2 awaited its own result. Offline corrupted evidence copies (not network actions) are required to fail: swap a round 2 camera owner, or substitute the old-round result for one real R2 receipt.

Independent raw reference `../evidence/g29-independent-default.json`; independent concise results `../evidence/g29-independent-audit.json`. Trial endpoint and capture ticks may vary with same-host input scheduling; the governing 60 native exclusive tick hold, monotonic frames, owner/slot mapping, exits and scoped footprints may not. The separate no-score G25 mechanical control stays bound to its earlier stable manifest and is not claimed as an in-game arm from this G29 revision.
