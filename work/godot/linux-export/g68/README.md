# G68: exact G63 Godot Linux package proof

Scope is exact G63 source manifest `b65b2abf17d4e6cbc3056a312c79f9c9517b99328db8860f5448b4e0e9ef2459`, built on G44 `4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0`. The 19 runtime inputs are pinned: 16 byte-identical G44 files, two edits, and one new compatibility profile. The configured root and authored Relay map are unchanged. No current or earlier launcher writes to another project, an install location, a branch, or a server.

`preflight_g63_linux.py` stages only disposable source directories and hashes the known editor, the already verified official G32 Linux templates and previous G46 packages without executing any of them. `evidence/G68-source-only-preflight.json` describes both exact scopes: normal stage = 19 runtime files + the export preset, no driver; diagnostic stage = same receiver + an opt-in, pinned ordinary input driver and autoload. The earlier source-only scope study was exploratory and did not export or run anything; the authorized preflight, manifest and builder now allow only these two exact package modes.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B godot-boot/g68/preflight_g63_linux.py \
  --godot /usr/local/bin/godot --report /tmp/g68-new-preflight.json
```

An actual build requires private exact-source approval and the already present G32 pair. It uses the official local editor/template files only, runs the two app modes with a same-basename adjacent PCK and the source set aside, and checks the native mounted resource inventory. Replaying this step takes an authorization for exact G63. It never publishes or overwrites another revision.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B godot-boot/g68/export_g63_linux.py \
  --approved-manifest b65b2abf17d4e6cbc3056a312c79f9c9517b99328db8860f5448b4e0e9ef2459 \
  --godot /usr/local/bin/godot --output godot-boot/g68/new-private-replay
```

Normal mode is a driver-free two-client intake and controlled idle stop. Diagnostic mode exercises both Ready orders and two complete rounds, showing each match/receipt before Ready plus the existing score/reset/old-command checks. The diagnostic archive must fail the normal-mode inventory expectation. The earlier stale-build and wrong-map/no-ghost checks are verified separately at source; no alternate-identity package is built or tested. The package proof is headless native loopback only, not a graphical, human, public-host or scaled multiplayer playtest. ELF/PCK, debug templates and private receipts are not branch deliverables.

## Verified result

- Normal PCK `18aafe4775aa5036d00e9b1536b2db2a82572a3c9da62ace63a6da4af3716c2f`, 101,176 bytes: the native default admitted two matched loopback builds/maps before Ready and created their actual team-specific bodies and owned eye cameras. No test driver or alternate map is present.
- Diagnostic PCK `9ec7a249b0cc7f88372f38bb4eb29b684347faa0babd1eea97aff4a0813cdb06`, 105,276 bytes: two completed rounds, both true Ready orders, two score and two reset receipts per round, clean lobby/compatibility teardown. All six diagnostic app processes exit zero over two waves; never more than three simultaneous. Checking this actual diagnostic file against the normal inventory rule failed as expected.
- Both Linux executables equal the approved official release ELF `b82e14a8372e07ac58abf333459175bbe2c156e2c66258390dcc7adb4900a535`. Prior G44 ELF/PCK bytes were pinned before and after. See `evidence/G68-packaged-compact.json` for precise outcomes, and the private output's raw report for source-independent native traces. Only the evidence text and reproducible test sources are handoff materials for a review branch.
