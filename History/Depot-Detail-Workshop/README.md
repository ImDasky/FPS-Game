# Freight A · close-range study

1. Open Depot-Detail-Study.png to see the three matched pairs. Open Depot-Detail-Lab.html in a local browser for six views and neutral overrides.
2. Inspect Freight-Detail-A.blend in Blender 4.3.2. The full scene and textures are packed. Switch cameras with the Outliner. The study covers the isolator, meter cabinet, cast posts and dispatch window assembly on layout A.
3. Read DOT-Visual-Review.md for scope, limitations, the next square metre and rebuild instructions. The original v6 file is needed only to rebuild from its starting state.
4. Use Python 3.11 or later to run `python -B review.py` and `python -B test_review.py`. Test the viewer logic with `node test_lab.cjs`. For the first open study use `python -B review.py --job ground`. Inspect plates/ground-baseline.png and footprint.json.
5. Check files with `sha256sum -c SHA256SUMS` from this folder on Linux. Keep this snapshot intact and work in a copy.

The Blender study, uncompressed source maps and images are for look development. The companion generates local review jobs and has no release authority. The ground, entry and additional route fixtures remain pending.
