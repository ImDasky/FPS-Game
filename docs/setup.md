# Restore and verify

Start from the [checkout instructions](../README.md). Use Git LFS and a GitHub account with repository access. Plan for the working copy, local LFS object store, ordinary Git database and room for render outputs. Keep more than twice the original 10.38 GB free for a complete clone. Multiple worktrees can share one local Git object store. Fetch only the inputs you need when possible. GitHub LFS storage and downloads are metered separately from normal Git operations.

## Tools

- Git and Git LFS. Run `git lfs install` before working with assets. A file beginning with the Git LFS pointer header still needs hydration.
- Python 3.12. The local rerun used NumPy 2.5.5, SciPy 1.18.1 and Pillow 13.0.0. Original v7 development versions are in the [v7 README](../DOT-FPS-Production-v7/README.md). Keep environment differences in review notes.
- Blender 4.3.2 for matching scene readback. Get the appropriate installer from [Blender's release directory](https://download.blender.org/release/Blender4.3/) and verify against the [included digests](../.tools/blender-4.3.2.sha256). The original Mac path was .tools/Blender.app/Contents/MacOS/Blender. Substitute the installed executable on other systems. Blender scripts use its embedded Python.
- Node.js for the offline viewer checks. These scripts use built-in modules. The tests check state and asset links. Inspect the actual light and geometry yourself.

## Choose a working set

Run from the checkout root. The empty exclude pattern avoids inheriting an unrelated exclusion during full hydration.

```sh
git lfs install --local
git lfs ls-files
git lfs pull --include="DOT-FPS-Production-v7/**"
git lfs pull --include="Range/**,Workshop/Forge-Library.blend,DOT-FPS-Production-v7/examples/**"
# Full restoration
git lfs pull --include="*" --exclude=""
git lfs fsck
python3 collaboration/snapshot.py
```

The snapshot command compares imported paths with the current commit and working bytes. Use `--tree-only` to skip reading LFS payloads and local changes. A later intentional change to an imported path is reported as a difference. Restore the import in a separate worktree for comparison instead of overwriting work. Do not rewrite the manifest to hide differences.

## Verification sequence

```sh
.venv/bin/python -B DOT-FPS-Production-v7/dot.py --next
.venv/bin/python -B DOT-FPS-Production-v7/verify.py
python3 collaboration/test_claims.py
node DOT-FPS-Production-v7/remediation/check.cjs
node Refinement/check_view.cjs
node Workshop/check.cjs
node Range/check.cjs
```

Full historical verification runs `.venv/bin/python -B Continuity/audit.py` in a **disposable fully hydrated checkout**. This script regenerates two indexes. Compare the result with the original. For Blender proof use the individual [Range](../Range/README.md), [Forge](../Workshop/README.md), [Mill](../Refinement/README.md) and [remediation](../DOT-FPS-Production-v7/remediation/README.md) procedures. Avoid rebuilding into the reference checkout. Isolate outputs per agent.

The clean local restore test reproduced every imported byte and all 54 historical deliverables. Without Git LFS configured, the Git tree check alone succeeded while the full check caught 138 unhydrated paths. If Git reports that it skipped checkout, run `git lfs install --local` in this clone and repeat the pull. If a file appears tiny, run `git lfs pull --include="relative/path"`, check the remote and compare its checksum. A missing LFS object, unavailable reference or unrun engine test must be recorded as unresolved. Never repair an import by substituting a similar asset or accepting a screenshot as mesh evidence.

## Adding game files later

Run `git check-attr filter -- path/to/asset` before staging. The import tracks Blender, ZIP, GLB, NumPy and height data plus selected large images, reports and viewers. Use `git lfs track "*.uasset" "*.umap"` in the new game directory before adding Unreal packages, and add appropriate filters for new large binaries such as FBX, EXR and layered artwork. Commit the generated attributes with the assets. Ignore rebuildable engine intermediates and machine-specific settings. Keep the hand-authored configuration, source, licensed dependencies and reproducible settings in the project. Check repository storage before publishing a large variant family.
