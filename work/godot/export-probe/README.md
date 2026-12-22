# G11: standalone Godot Linux export capability

**Source boot passed; standalone export is blocked on the current runner.** Installed editor: Linux x86_64 Godot `4.8.stable.official.6b1d9928d`. Its active `$XDG_DATA_HOME/godot/export_templates/4.8.stable` directory is absent (Linux default data home: `~/.local/share`); the exact `linux_release.x86_64` and `linux_debug.x86_64` templates are both absent. No matching local portable templates were found in the Godot install or project workspace. Nothing was downloaded or installed.

In an isolated fresh project/cache, Godot imported the fixture SVG and booted the source scene, which read that 8×4 texture and its exact packaged-text sentinel. Two real exporter invocations, `--export-release` and `--export-debug`, in a deliberately empty template location each exited 1 with the expected missing-template diagnostic and **no output files**. [Machine result](evidence/linux-x86_64.json) records source boot, version, template inventory and both negatives. A headless source boot is not a standalone executable. This does not prove a playable Relay build, exported dedicated server, rendered client, networking, or performance.

## Re-run / unblock

```sh
python3 -B work/godot/export-probe/probe.py /tmp/g11-new-report.json --require-standalone
```

- Exit **0** in strict mode means both standalone debug and release boots passed. **2** means the preflight ran but standalone is blocked on template availability/validation. **1** means a check or an actual export/launch failed. Without `--require-standalone`, a verified negative and source boot may return 0; inspect the two separate `standalone` statuses.
- Use an authorized runner with trusted templates from the **same Godot release/build** as the editor. For an existing unpacked template directory, add `--templates /absolute/exact-version/templates`; the probe stages only the two x86_64 binaries in temporary storage. It runs the intended executable, so do not provide untrusted template binaries.
- With templates present, the harness requires an executable ELF with its own embedded data, sets the source project aside, and boots it from the export directory without the editor, a loose PCK, or a project path. The fixture must confirm matching engine revision, debug/release and template feature flags, imported texture and text dependency. **That positive path is prepared but has not run here.**
- Next: independently verify this standalone runner check, then export and launch the actual project client and dedicated server on the same runner. Only a real shipped-shaped two-process gameplay smoke is eligible for that pilot milestone.

Tool requirements: Python 3.11+ and Godot 4 Linux x86_64 editor. [Godot command-line export docs](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html#exporting), [Linux template names](https://docs.godotengine.org/en/stable/engine_details/development/compiling/compiling_for_linuxbsd.html), [runtime feature tags](https://docs.godotengine.org/en/stable/tutorials/export/feature_tags.html).
