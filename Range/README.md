# DOT · 03.5 / Relay 05

[Review with matched controls](Review.html) · [Receiving scene](contact/Relay.blend) · [Measurements](contact/proof.json) · [Ten draft settings](Environments.blend) · [Source collections](Range-Library.zip) · [Installation](INSTALL.md)

**Decision — HOLD.** The main issue is still quality within reach of a moving player. Start at the concrete joint in the review. Turn off colour and reverse the light. Then walk the comparison out to the screen, the relay door and the view back from the room. The ten earlier settings remain a design inventory. The new faces are installed only at the relay. The original [brick](../DOT-FPS-Production-v7/examples/relief-main.png), [Forge](../Workshop/Review.html), source scenes and planner state are preserved.

## Working brief for the player

Original modern infantry FPS, maximum 20 players. Use Battlefield 6 and Call of Duty as quality references for physical detail, legibility at speed and recognisable routes. All new art is synthetic and original. The pilot assumes PC, UE5 C++, a dedicated server, up to ten players on each team, one rifle, respawns and one objective. Vehicle play and systemic destruction are outside the current pilot assumptions.

An attacker has to recognise the relay door, cross an exposed apron and use a low screen while a defender reads that move from inside. Reject a version if a cover edge blocks the intended route, both stances see the same line past the screen, or surface noise makes it hard to recognise the door and a player silhouette. The third condition needs people moving through the scene. These Blender captures cannot settle it.

## Return to the production sequence

The [live v7 graph](../DOT-FPS-Production-v7/dot.py) governs dispatch. DOT still reports F01 and F02 for the pilot and concrete.intake at 01/A01 for concrete. This is exploratory evidence. No signatures, reference intake, independent reviews or accepted receipts have been supplied. Keep the six available specialist lanes separate from the review decision. Fit each job to one owner, reserve only its paths and record the input revision, exclusions, reviewer, budget, planted failure, stop condition, result and rollback. A changed input reopens dependent checks. Use the [v7 policy](../DOT-FPS-Production-v7/pilot.json) for the actual fields.

| Step | Evidence in this branch | Remaining condition |
|---|---|---|
| 01 · Reference | The consumer is the Relay 05 screen, rear lining and apron edge. Same view as the existing brick. Dimensions are authored assumptions. | Acquire rights-cleared real reference with scale, paired light angles, known finishes and a held-out area. Calibrate before accepting any stock. |
| 02 · Primitives | [Section generator](contact/form.py) separates form ties, plank ends, nail seats, surface loss and wheel ribs. | Verify each against real dimensions, then inspect one local change and unchanged neighbours. |
| 03 · Tools | Fixed seeds and per-family data under contact/data. Source height in mm, roughness, pigment and residual bump stay separate. | Test alternate seeds, stable identities, edit isolation and edge cases. |
| 03.1 · Form | 1,200 × 900 mm masters at 1 mm spacing. Reuse v7 cameras and light, neutral left and right, raking and flat failure. [Concrete](contact/plates/cast-patch.blend) · [Wood](contact/plates/plank-patch.blend) · [Soil](contact/plates/rut-patch.blend) | Inspect the full seam and silhouette. Equal sampling density does not prove equal quality. |
| 03.2 · Response | Same maps on relief and flat geometry, then a grazing view. The comparison uses 10 denoised Cycles samples for new work. Original brick captures retain their original sampling. | Check calibrated roughness, changing reflection and lower-resolution filtering. |
| 03.3 · History | Paint retreats at the pour joint. Runoff follows the ties. Plank wear follows the fibres. Track shoulders retain loose gravel. | The timber colour remains strong, the tread spacing repeats and the original soil still meets a distinct gravel shoulder. Test wider variations and cross-part weathering. |
| 03.4 · Fit | Front and rear faces are held by a steel frame, top return, bearing shoes and anchors. The track receives a lowered bed and sampled stems. | Verify edge seals, anchor seating and back faces in section. Check vegetation contact in motion. |
| 03.5 · Encounter | Reopened geometry, side swap, deliberate obstruction and sightline checks. | Different full layout, human silhouette and movement review, blind approach from both sides, ownership and rollback trial. |
| Transfer and play | No engine result. | Preserve appearance through export and cooked readback, test collision, transitions, multiplayer, latency and frame budgets before release. |

### Part record and failures

The [150-part register](Modules.csv) records site, role, extent and instance count. Each of the ten settings has six aligned site groups, five rock and planting groups and four independent straight bays. The [asset metadata](records/assets.json) and [reopened study report](records/inspection.json) preserve their membership. The 40 alternative bays are separate prototypes. The 60 Forge assets retain their prior accounting.

Relay keeps the structure, controls, apron and most vegetation of study 05. Only the receiving terrain and adjacent planting were adjusted. Contact adds two prototype collections, a local light and inspection cameras. Other sites stay in Environments.blend. No parent content is overwritten. The original ten scenes are the rollback source.

- The first concrete trial had too many large voids. Compare the [first cast](contact/plates/reject-main.png) with the [revision](contact/plates/cast-main.png). Nominal board impressions repeat every 148 mm. Twelve tie centres are spaced 280 mm horizontally with three rows at 169, 476 and 774 mm. Outer recess radius is about 21 mm. These are design values.
- The [first boards](contact/first/plank-main.png) exaggerated fibres. The [revised boards](contact/plates/plank-main.png) reduce that relief and retain the split and nails. Plank pitch is 145 mm.
- Loose stone buried the [first track](contact/first/rut-main.png). The [new track](contact/plates/rut-main.png) compresses the bed. The [first fit](contact/first/ground-square.png) exposed a square edge. The [new fit](contact/plates/relay-Ground.png) extends the run and lowers the receiving bed. Grass uses folded, curved blades, sheaths and seeded heads. The wider shrubs and tree crowns still need equivalent close inspection.

### Measured scope

For each master the reopened scene retained 1,080,000 quads. The largest sampled vertex-depth error was below 0.001 mm. These are heavy, single-sided relief masters used on supported faces. The 5th to 95th percentile spans of 8.41, 10.58 and 32.57 mm describe different physical signals. Matching those numbers to each other would have no artistic meaning.

In each placement seven X stations from −0.6 to +0.6 m and six heights sample from Y −9 to +3.1 m in both directions. Both X ±1.47 m placements leave all 84 lines clear. Moving the screen to X 0 blocks 56. The 1.02 m line toward the door intersects the near-side face, and the 1.63 m line clears. The opposite low line stays clear. Eye heights are provisional. Camera framing and level test rays are separate. These tests do not establish capsule clearance, visibility of opponents, physical protection, ballistic penetration or match balance.

Ten site checks sampled 420 approach lines, 350 threshold heights and 8,050 rock and vegetation origins. A jamb hit provides a positive obstruction control per site. The checks stop at 40% of room depth and say nothing about a complete route. At player scale the distant relief, repeated side glazing, shared racks, equipment shapes and foliage remain visible limitations. A new setting needs a distinct objective route and tested alternate approaches before its visual identity can count toward the ten-map goal.

## Reproduction

Use the project Blender 4.3.2 and Python environment from the workspace root. The following rebuilds generated outputs. Use a copy for experiments. The review also reads the original v7 brick captures.

```sh
B=.tools/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Range/build.py
"$B" -b Range/Environments.blend --python-exit-code 1 -P Range/verify.py
"$B" -b --factory-startup --python-exit-code 1 -P Range/catalog.py
"$B" -b Range/Range-Library.blend --python-exit-code 1 -P Range/verify.py
"$B" -b Range/Environments.blend --python-exit-code 1 -P Range/shoot.py -- final 960 10 all Approach Inside
"$B" -b Range/Environments.blend --python-exit-code 1 -P Range/shoot.py -- final 800 8 all Detail Verge
.venv/bin/python Range/contact/form.py
"$B" -b --factory-startup --python-exit-code 1 -P Range/contact/lab.py --
"$B" -b Range/Environments.blend --python-exit-code 1 -P Range/contact/crossing.py
"$B" -b Range/contact/Relay.blend --python-exit-code 1 -P Range/contact/probe.py
"$B" -b Range/contact/Relay.blend --python-exit-code 1 -P Range/contact/angles.py --
.venv/bin/python Range/review.py
node Range/check.cjs
```

The comparison retains earlier failures in contact/first and the reject files in contact/plates. Preserve those when rebuilding. The checksums in records/SHA256SUMS identify the reviewed files. A rerender may change sampling noise and file hashes.
