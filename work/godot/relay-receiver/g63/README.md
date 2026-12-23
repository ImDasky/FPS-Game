# G63: receiving Relay checks build and map before Ready

This is an isolated candidate for the existing Godot Relay root, not a second game.
Base is the exact G44 source manifest `4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0`.
G63 manifest `b65b2abf17d4e6cbc3056a312c79f9c9517b99328db8860f5448b4e0e9ef2459` stages 19 files:
16 untouched G44 files, two composition/transport edits, and one new compatibility profile.

| Runtime path | Change | SHA-256 |
| --- | --- | --- |
| `res://authority_prep/relay_compatibility.gd` | G57's two ordinary comparisons, now against the declared Relay build and actual loaded authority map path | `71135b872d5a45194cbf822050731ca92b3198c6d724fc1a521913c17f5eaf9d` |
| `res://authority_prep/relay_round_link.gd` | Match/decision/receipt before round invitation and native Ready; release incompatible transport without granting a seat | `c1c8d76dff0419da1ad126f302bd677284ebee14af2983d47b632b08093ceb09` |
| `res://receiving/relay_game.gd` | Mount against the scene's real map path, show/retain rejection, preserve an empty listening host after initial mismatch, keep accepted seat cleanup | `6fa1c98a23b639460acf4d5d5309e62cc6e88e8e6620480b8537849de35667d7` |

Exact sequence: native connection -> client offers declared build and loaded map path -> authority checks and replies -> client displays and acknowledges the same decision -> accepted peer gets a round invitation -> ordinary Ready -> G44 lobby allocation. Per-connection compatibility survives each of the two normal rounds and is removed on departure. A mismatch is acknowledged and its connection is closed without opening a round, sending Ready, assigning a seat or creating an actor. Unchecked/rejected peers are not round/roster recipients. A rejected peer's departure cannot cancel an accepted pair's intermission. Program metadata is not account identity, authentication, proof of binary integrity, or a compatibility guarantee for a pre-G63 wire protocol.

The unchanged main scene is `res://receiving/relay_game.tscn`; the unchanged map scene is `res://scenes/relay_slice.tscn`. Authority still only binds 127.0.0.1 (two players, no external host option). Objective, motion, reset, avatars, materials, authored markers, layout, and project settings are unchanged. The previous G46 binary/PCK stay as they were; this candidate is source-only.

## Replay

From the scratch workspace on the pinned Godot Linux editor build `4.8.stable.official.6b1d9928d`, use a new report path:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B godot-boot/g63/verify_g63.py \
  --godot /usr/local/bin/godot --report /tmp/g63-replay.json
```

To stage driver-free runtime sources into an empty review directory:

```sh
python3 -B godot-boot/g63/launcher/launch_relay.py --project godot-boot/g63/game --stage /tmp/g63-runtime
```

The mismatch wave uses exact authority bytes. Clients use the same normal scene/control path: one private staged variant advertises ordinary declared build `relay-local-v0`; a different variant loads a byte-identical copy of the map under an alternate resource path. Neither variant adds an override to the actual game. A test-only readback autoload checks the native Godot Label after release, then closes the normal client on a local command flag. The stale build is observed on an empty authority; the wrong map is observed after one compatible client has sent real Ready. The existing seat must remain unchanged, with no body. The first and second positive runs exercise both native Ready orders and the two full scripted captures/receipts/reset cycles, ending with empty rosters. Tests run sequentially with at most three Godot processes at once and audit actual kernel sockets.

The positive driver GDScript remains byte-identical to G44; the copied Python runner moves only the test W-release cue from -2.78 m to -2.57 m to brake at the near edge of the unchanged goal. The original native driver passed one trial (`G63-initial-unchanged-G44-launcher.json`), but another original-cue trial stopped 1.107 mm past the goal and correctly never awarded (`G63-initial-driver-timeout.json`). No geometry, scorer, movement, timeout, or success criteria were relaxed. Offline oracle controls use copies of logs, not extra network traffic.

Raw replay: `G63-native-receiving-compatibility.json`. Review extract: `G63-compatibility-compact.json`. These are headless native outcomes and Label property checks, not screenshots, human play, a packaged candidate, 20-player capacity, or formal project acceptance. No shared source, previous package, branch, remote or base changes were made.
