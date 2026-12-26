# O-FLICKER-003 · Sorel service-white drift

An original opt-in native lighting cue for an already-bound local practical. The Godot AreaLight and both LOD lens tints ease from warm white toward a quieter near-neutral white for 14 seconds, rest for 3, and restore over 15. It does not dim, flash, replay, change exposure, or emulate electrical equipment. Original light and emissive energy remain constant. Its linear-sRGB property values are authored to hold relative luminance, not to certify real photometry, display comfort, or native framebuffer luminance.

## Using the native asset

1. Add `production/PF_URB_Local_ServiceWhite_003.tscn` as a child of the original practical you own.
2. Pass the one source light and one to four original emissive mesh instances under that same practical to `begin(practical, light, lenses)`. Bind the source to an intended receiver first; this controller neither chooses nor writes a render layer. For the original R2 shelf, pass its BiasedShelfWash, Near/04_OpalPrism and Far/04_OpalPrism. It does not change any transforms.
3. Use `set_reduced_effects(true)` or `finish()` for an immediate return to the original static state. A cue is not started automatically. Another O-FLICKER-002/O-FLICKER-003 owner is rejected, foreign material/color edits are preserved, and the effect stops processing after the one finite event.

Zero original sound, global settings, collision, gameplay or networking dependencies. Production comprises the four files in `production/`; authoring controls are the editable native .tres. The pinned existing shelf, previous one-shot and Rook mug are inspection-only inputs, not newly counted deliverables.

`python source/cold_fixture.py --repo /path/to/FPS-Game` stages the exact source fixture at two nested resource paths. The headless test runs 1,980 fixed-delta frames with real native process/update and clean restoration, plus negative controls. The mug is a tagged receiving mesh, not evidence that the lamp has been installed in a shipping café. Graphical lighting, time-varying readability, on-device screen results and target performance still require real hardware. No whole-art grade or integration claim.
