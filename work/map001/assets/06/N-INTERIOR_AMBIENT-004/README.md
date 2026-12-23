# N-INTERIOR_AMBIENT-004 — tiled passage ambient bed

Original deterministic fictional game audio, 30 seconds, stereo PCM16 48 kHz, nonpositional. Intended for a quiet tiled interior passage as a local ambient layer, not a real room/acoustics model. No recordings, voices, real equipment, or third-party audio. Source seed 807153; six circular filtered fields, center-weighted low-mid, subdued independent sides and an original upper-layer artistic 111-sample circular R offset under gentle periodic modulation. This differs from the prior lobby, stairwell and service corridor by the frequency-dependent correlation and low dynamic variation; not a measured acoustic impulse response.

- Authored `AudioStreamPlayer`, -3 dB, autoplay disabled, no 3D attenuation; exact forward-loop end 1,440,000 frames exclusive.
- Use a local ambience owner/bus; begin only deliberately, stop/release on owner exit. This resource alone does not select a gameplay zone, replicate, or establish a mix policy.
- Stage the exact two production files (scene, WAV) and WAV import sidecar at their relative native resource paths. These are a detached Godot 4.8 GL Compatibility project with separate verifier, not a shipped map installation.
- `evidence/audio-samples.json`: decoded signal measurements, actual zero-offset wrong-source control, seam and stereo negative controls. `raw-reconstruction.json`: producer-side separately reconstructed every exact PCM sample and wrong hash; root independent approval required.
- `evidence/waveform.png`: actual decoded waveform (not a screenshot).
- `evidence/native.log`: actual Godot Dummy internal digital capture, exact PCM preservation, native loop, nonpositional stereo and gain control. Native digital evidence does not prove real device audition, acoustics, perceived realism, map placement or full-game/AAA quality.

Regenerate the WAV with the deterministic source script, retaining a private evidence directory. Re-import with no compression, no normalization/trim or forced format/rate; exact explicit loop. The native verifier uses actual clock/captured audio over an entire loop. Graphical/device/game acceptance are separate gates.
