# Fell / recovered R2 optical proof

This is a **new matched evidence reconstruction** for the original, already saved M-STEAM-002 R1 and R2. It is not a newly integrated asset and does not claim the old uncommitted R2 movie was recovered. No runtime prefab, light, camera, opacity, motion, grate, scan or material was edited to improve its presentation.

Run in a detached copy populated with the original two Fell revisions, eight original D-GRATE-002/source files and the four byte-pinned CC0 Asphalt033 maps named in the existing source-receiver index. The diagnostic depends on Godot 4.8, Blender 4.3.2 CPU Cycles, NumPy/Pillow/SciPy and ffmpeg. The comparison video is silent.

1. Rebuild the two original opacity strips with R1/source/paint_veil.py and r2/source/paint_upper_mix.py (the first lives directly under the asset’s source/). Check the SHA-256s in both native-core freezes.
2. Run `python3 source/cold_fixture.py --grate-source <D-GRATE-002/source> --visual-export <STUDY>`.
3. Run `python3 r2/source/cold_morph.py --grate-source <D-GRATE-002/source> --study <STUDY>`.
4. Run `blender -b -t 2 --factory-startup --python-exit-code 4 -P source/render_grate_context.py -- <STUDY>/native-states.json <D-GRATE-002/source> <Asphalt033 maps directory> <STUDY>`.
5. Run `python3 r2/recovery-1227/compose_study.py --study <STUDY>` from the asset’s directory.

Source protection: the original 101-frame Godot pose dump is byte-exact versus the archived SHA. All three actual near morph surface arrays were available in this compute host. The R1 and R2 take times, transform matrices and opacity are identical; only the original R2 upper opacity distribution and animated shape were used. Both original camera projections, position, target, lens and dimensions were recovered exactly. The newly written EXR containers differ from the archived EXR file digest. After applying the original SDR conversion + WebP settings to each **effect-off** reconstructed plate, the resulting images are byte-identical to both original archived `eye-off.webp` and `rake-off.webp`. We do not assert the lost historic linear arrays or EXR file bytes have been backed up.

Read the panel at normal brightness: the Player-height view intentionally does not amplify the translucent effect. The grazing view shows clearer upper roll-off but thin vertical origins remain. This is an optical reference composited over actual source-rendered geometry in Blender; no native Godot framebuffer, GPU performance, volumetric fluid simulation or full art-pass claim. Do not mark integrated on this evidence.
