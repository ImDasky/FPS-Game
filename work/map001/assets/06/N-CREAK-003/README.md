# N-CREAK-003 — quiet fictional floor-like creak

Original 1.85-second mono PCM16 48 kHz finite one-shot, seed 451993. Three separated low-muted gestures, the stronger middle gesture descends in spectral center before a smaller quiet tail. Distinct from the longer wooden room and higher, thinner panel sound. This is original fictional sound design only, not a recording, structural condition, physical mechanism or operation model.

- AudioStreamPlayer3D, inverse distance, unit size 1 m, max range 8 m, -6 dB, autoplay disabled, max polyphony 1, loop disabled.
- Stage exact WAV/import sidecar and prefab at relative native paths. The game must own any playback trigger and release; this source establishes no structural interaction or replicated event.
- Editable deterministic synthesis, actual decoded waveform and receipt include exact three active regions and silent gaps; same-gain negative fixes only the middle sweep and preserves other two events exactly, plus erased-middle wrong.
- Producer-side separate decoder checks all 88,800 PCM samples; root independent approval required.
- Detached Godot 4.8 native Dummy internal digital capture exercises real distance rolloff, natural finish once, separate intentionally looping negative and cleanup. No actual speaker audition, device, map or game-operation claims.

Regenerate from source in same structure, import uncompressed with explicit loop disabled, trim/normalize/force settings off. Play once and await finished; do not adopt the looping negative in production.
