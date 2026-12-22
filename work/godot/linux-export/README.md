# G33 · Linux x86_64 export for the one Relay receiver

This export lane keeps the **exact** G29 default source receiver (16 hash-locked files; manifest `5948187690bad6edab5280a611db0db474d0877019a4dd19836955570d340cd4`). It does not change the Godot game, draw a new screen, download assets, install templates, or add another engine/platform.

## Source-only preflight

```sh
python3 export_relay_linux.py --receiver ../g29 --preflight --report /tmp/relay-g33-preflight.json
```

This mode does **not** export or execute templates. It proves deterministic 16-file clean source staging, checks the reviewed G29 launcher and all source SHA-256s, and shows the difference between the normal artifact input and the diagnostic-only input. The normal project has no test driver, export credential, readback test fixture, `override.cfg` or test autoload.

## Positive gate and output

Wait for the root-authorized G32 receipt recording the verified matching official Linux debug/release members of Godot **4.8.stable.official.6b1d9928d** and explicit permission to export and run them here. The example `G32-receipt-schema.json` is **denied by design**; do not fill flags in without the actual verification and authorization. The wrapper independently checks the exact approved editor/member bytes, architecture, sizes and version, then uses custom-template paths only in clean temporary presets. Never writes an installer or global templates.

```sh
python3 export_relay_linux.py --receiver ../g29 --build \
  --receipt /path/to/actual-approved-receipt.json --output /tmp/unused-relay-linux-output
```

- `production/relay-linux` plus `production/relay-linux.pck`: the normal release-template program. There is no test autoload. One executable runs all roles; authority starts with `--headless`, not from the editor. Keep the same-basename PCK beside its ELF: the official release template correctly refuses CLI path overrides such as `--main-pack`.
- `diagnostic-test-only/relay-diagnostic-linux` plus its PCK: **not for play delivery**. A separate export of the same default scene and same normal Godot movement/scoring/collision script bytes with one input orchestration autoload. The verifier pushes ordinary native input events, does not set authoritative game state.
- `play_packaged.py`: starts the production ELF and exact PCK as one loopback-only headless authority plus two graphical windows. Supports only a private Linux graphical session. Mouse click look, WASD, Esc releases mouse. A real display and human controls may remain unverified on a headless development runner.
- `G33-packaged-evidence.json`: exact ELF/PCK bytes, three process/network bindings per run, real production default-map bootstrap when available, and separate release-template diagnostic two-round proof.

The native auditor mounts only the own, freshly exported unencrypted PCK files in a clean project. It checks Godot's actual resource remaps and `project.binary` setting keys, without executing the contained game or autoload during inspection. The diagnostic pack is used as a positive control to prove it would be rejected under production rules. Successful **source** and **bootstrap** checks never imply production graphical play, raw gameplay scoring, or a second round. Only a real run of the diagnostic export may support the two-round packaged-input result. The normal headless proof is limited to starting the export, socket/roster/camera ownership, and seeing the idle default scene before a controlled shutdown. No package is delivered or published automatically.

Based on [Godot 4.8 Linux export settings](https://docs.godotengine.org/en/4.8/classes/class_editorexportplatformlinuxbsd.html), the [Godot command-line export guide](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html), and [Godot’s headless server guide](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_dedicated_servers.html). A normal Linux Godot export can run headless; there is intentionally no separate stripped server export.

## Verified authorized run

The first release launch caught the official path-override restriction without changing the pinned game. The final run used an adjacent same-basename PCK. The release executable buffers ordinary stdout to files, so the observers use a private local terminal to record startup with no project setting override.

- **Normal package / exact pre-G35 G29, branch pin `3b9a27f4`:** all three actual release processes booted the exported default scene. Two owners and their cameras received grounded poses from the headless authority; no scripted driver started. Native audit: zero autoloads; no diagnostic script or override. Normal bootstrap does not claim gameplay, visible pixels, clear app exits, or human play.
- **Scripted test package, same game content:** real Linux release processes completed two full local rounds, Team 2 at tick 281 and Team 1 at tick 568; four exact score and four reset receipts; the two held-round controls were rejected, and all processes exited 0. The test pack was rejected by the production inventory guard. This separate result does not make the driver part of production.
- **Still outside the evidence:** G35 cancellation message fix, rendered packaged views, hands-on play, public/WAN connection, matchmaking, combat and capacity. No bytes were published or pushed.

Raw evidence: `approved-3b9a27f4-linux/G33-packaged-evidence.json`, SHA-256 `b739c69a90d33317f3cd6f47c9e857e09c8726031a8c2938baf2a88bf6c1fe34`.

## G35 exact-pin rerun

The independently reviewed cancellation-message receiver is separately locked at manifest `4b52935481f0c4940003588152e1b01cc5c7faeb3d2a5d8c25d70fff48814b73`. Select its assembled receiver with `--receiver` and supply a separate receipt containing that exact `approved_receiver_manifest_sha256`. An otherwise valid receipt for the earlier pin was refused before export. All G29 artifacts and proof remain intact.

The exact G35 normal archive passed the same real packaged three-process bootstrap and the zero-test-autoload audit. A separate G35 diagnostic release PCK passed both normal local rounds and all acknowledgments/old-round controls. The G35 **departure** path was verified independently in source, not repeated from the exported program in this lane. See `evidence/G33-G35-packaged-compact.json` for hashes, socket bindings, guards and results. The optional binaries stay private scratch and are not needed to commit these instructions/evidence.

Independent G36 replay used the same approved G35 package bytes (no new export) in clean private staging. It confirmed actual executable identity and adjacent PCK (a bare ELF did not start the game), driver-free normal bootstrap, and a separate complete native scripted two-round diagnostic. See [the independent audit](evidence/g36-independent-audit.json). Graphical/human, packaged intermission departure, WAN and scale proof remain open.

G37 also replayed a normal client departure between rounds in the exact same G35 diagnostic package, without changing its bytes or adding any test component. The compiled HUD setter reported cancellation, no second round appeared, score and terminal roster remained correct, and all three roles exited cleanly. This patched-package scenario is evidence from the diagnostic release only; actual HUD pixels are not verified. [Receipt](evidence/G37-packaged-departure.json).
