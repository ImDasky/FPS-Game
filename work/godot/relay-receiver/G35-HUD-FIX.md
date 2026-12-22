# G35: cancel the intermission promise when the other player leaves

Parent source: `3b9a27f4f9b4b3e38192068cae563b99deee40b8`, 16-file G29
manifest `5948187690bad6edab5280a611db0db474d0877019a4dd19836955570d340cd4`.
G34's real normal departure already prevented round 2 and retired both
bodies, but the surviving client kept saying “Next round starts shortly.”

## Narrow runtime change

Only `game/receiving/relay_game.gd` changes. On an ordinary participant
departure, the host clears the same intermission timer as before. If it
was a scored, pending intermission and the departing ID was on the restart
roster, the host sends one reliable notice to the still-connected seat.
The client applies it only from the authority, only for its current ended
round, and only with the matching already-received terminal score. It uses
the same formatter for the real score and outcome and changes just the
attached text: “Next round canceled because the other player left.”
Old/next generation notices, active rounds and final-round teardown do not
run that path. No remote, package, score, roster, timer or map changes.

## Evidence on Godot 4.8 native loopback

- `evidence/G35-intermission-departure.json`: same G34 reproducible
  normal exit by the scorer during the first intermission. The surviving
  actual Godot Label reported `Round 1 | Team 1 | Score 0 : 1`, retained
  `Team 2 captured Relay.`, and replaced the “starts shortly” suffix with
  the cancellation. Both ends recorded the same ended-round ID, and the
  surviving Label still showed that cancellation 3.16 s after departure
  (longer than the 1.8 s timer). No round 2 open or spawn; terminal roster
  empty. All 3 processes exit 0.
- `evidence/G35-normal-two-rounds.json`: the unmodified G29 launcher
  replays the standard flow from the same patched manifest. Both clients
  stayed connected and saw independent Round 1 Team 2 and Round 2 Team 1
  captures, two score and checkpoint receipts each, original delayed
  input/result fences, empty terminal rosters, and clean exits. There was
  no cancellation notice in that normal path.

Only the host script's runtime bytes differ from the original 16-file pin.
The original launcher, native input driver, and HUD observer were not
edited. `g34/intermission_departure.py` is a test-only copy of G34 with the
new manifest hash and explicit authority/client notice and HUD checks.
This is headless Godot Label text readback, not display screenshots or
human verification. Existing package outputs on the old pin remain valid
only for that revision; no packaging work was started here.

```sh
python3 g34/intermission_departure.py --project game --launcher launcher --report evidence/new-departure.json
python3 launcher/launch_relay.py --project game --mode verify --report evidence/new-normal.json
```

