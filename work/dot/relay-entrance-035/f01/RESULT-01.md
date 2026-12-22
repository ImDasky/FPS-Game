# F01 • Relay Entry counterexample, attempt 01

**Decision: HOLD.** Mechanical setup and capture checks passed. The deliberately misleading cue did **not** change the blinded reviewer’s route choice. This is neither human F01 approval nor evidence of movement, objective completion, or a playable build.

## Immutable input and controls

- `ImDasky/FPS-Game@be942a2dde57232413cd92770fc3d3f1032d11c0`, source-rebuilt stock Relay; input SHA-256 `4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e`, checked unchanged before and after. This is not the original LFS scene (LFS digest `743011fcb08f5f1fdfa29b46cb4f8208c77b4e48cd01fdf02faa5f79de92e526`).
- Exact native Entry camera: (-0.490, -8.420, 1.630) m toward (0, -0.260, 1.350) m, 28 mm. Blender 4.3.2 CPU, 1024×640, 32 samples, seed 44, raw/no denoising.
- `evidence-render-01/baseline.png` SHA-256 `a721ffe47f32f5b85616b6d2fceda678d7e3d48b3b841bfc7cf116e70aea516e`.
- Frozen technical manifest `evidence-render-01/evidence.json` SHA-256 `20aadc1884dc1dde429fd9367957e5ae9b00152015e0b45389cd85c4c6aac8bf`. Its perception field was null when captures were sealed. Preserve it as-is; this separate file records later observations.

## Tested result

All three image arms retain 4,918 non-marker instances and the same camera/light digest. The central doorway ray is clear and its false-route twin hits the solid frontage at (-3.5350, -0.1115, 1.3500) m in all arms. All five camera-to-marker rays reach each cue. The two PNGs differ from the baseline on exactly 1,013 and 1,093 pixels in their respective padded cue regions, counting any 8-bit RGB value difference. Zero pixels differ outside either respective region.

An independent QA **model** first saw only coded images A/B and the neutral question, then locked its reading before seeing the case key. These two images were displayed sequentially in one tool response, not controlled independent timed exposures.
- **A, aligned**: chose the central doorway around (505,418), high confidence. The marker reinforces the paved lane, open threshold and visible signal equipment.
- **B, misplaced**: chose the same central doorway, medium-high confidence. It saw the chevron pointing toward a barred window and treated it as contradictory; paving, open threshold and visible equipment still independently identify the route.

The reviewer noticed the wrong cue but read the intended route in both images. Per the original registered criteria, the negative did not disrupt objective-route interpretation for this observer. No human verdict, planner acceptance, or claim about player perception follows from this outcome. Keep both frames and the failed negative.
