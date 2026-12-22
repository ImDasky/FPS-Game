#!/usr/bin/env python3
"""Probe Linux x86_64 Godot editor, exact templates, and boot from a standalone export."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile


PRESET = "G11 Linux x86_64"
FLAVORS = ("release", "debug")
FIXTURE = ("project.godot", "export_presets.cfg", "boot.tscn", "boot.gd", "calibration.svg", "probe_payload.txt")


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def template_name(flavor):
    return f"linux_{flavor}.x86_64"


def is_x86_64_elf(path):
    if not path.is_file():
        return False
    with path.open("rb") as f:
        h = f.read(20)
    # ELF64, little endian, EM_X86_64.
    return len(h) == 20 and h[:6] == b"\x7fELF\x02\x01" and h[18:20] == b"\x3e\x00"


def inventory(directory, version):
    stamp = directory / "version.txt"
    ver = None
    if stamp.is_file():
        with stamp.open("r", encoding="utf-8") as f:
            ver = f.read(200).strip()
    result = {"version_folder": version, "folder_exists": directory.is_dir(), "version_txt": ver, "linux_x86_64": {}}
    for flavor in FLAVORS:
        filename = template_name(flavor)
        p = directory / filename
        status = "absent"
        if p.is_file():
            status = "present" if is_x86_64_elf(p) else "not_linux_x86_64_elf"
            if status == "present" and ver is not None and ver != version:
                status = "version_mismatch"
        result["linux_x86_64"][flavor] = {
            "filename": filename,
            "status": status,
            "bytes": p.stat().st_size if p.is_file() else None,
            "sha256": sha256(p) if p.is_file() else None,
        }
    return result


def make_env(directory):
    env = dict(os.environ, LC_ALL="C", GODOT_SILENCE_ROOT_WARNING="1")
    for key in ("CACHE", "CONFIG", "DATA"):
        p = directory / key.lower()
        p.mkdir(parents=True, exist_ok=False)
        env[f"XDG_{key}_HOME"] = str(p)
    return env


def run(args, env, cwd, timeout=120):
    return subprocess.run([str(a) for a in args], text=True, errors="replace", capture_output=True,
                          cwd=cwd, env=env, timeout=timeout)


def diagnostic_lines(proc, temporary):
    return [
        line.replace(str(temporary), "${SCRATCH}")
        for line in (proc.stdout+"\n"+proc.stderr).splitlines()
        if any(s in line.lower() for s in ("error", "export template", "/linux_debug.x86_64", "/linux_release.x86_64"))
    ][:20]


def parse_boot(proc):
    tokens = [line[len("G11_BOOT="):] for line in proc.stdout.splitlines() if line.startswith("G11_BOOT=")]
    if proc.returncode or len(tokens) != 1 or "ERROR:" in proc.stderr:
        return None
    x = json.loads(tokens[0])
    if x.get("payload") != "fps-godot-export-probe-v1" or x.get("texture_px") != [8, 4] or not x.get("commit"):
        return None
    return x


def export(godot, project, env, scratch, label, flavor):
    out = scratch / label / flavor
    out.mkdir(parents=True, exist_ok=False)
    binary = out / "G11Pilot.x86_64"
    proc = run([godot, "--headless", "--path", project, f"--export-{flavor}", PRESET, binary], env, cwd=project)
    files = sorted(p.name for p in out.iterdir())
    result = {"exit": proc.returncode, "files": files, "diagnostics": diagnostic_lines(proc, scratch)}
    return binary, result


def missing_template_confirmed(result, flavor):
    lines = result["diagnostics"]
    return (result["exit"] != 0 and not result["files"] and any(
        "No export template found" in line and ("/"+template_name(flavor)) in " ".join(lines[i:i+2])
        for i, line in enumerate(lines)
    ))


def probe(godot, templates):
    if platform.system() != "Linux" or platform.machine() not in ("x86_64", "amd64"):
        raise SystemExit("This probe targets Linux x86_64, not this host.")
    if any((godot.parent / x).exists() for x in ("._sc_", "_sc_")):
        raise SystemExit("Refusing to use self-contained editor with shared write paths; use an editor without self-contained mode.")
    with tempfile.TemporaryDirectory(prefix="fps-g11-export-") as d:
        scratch = Path(d)
        control = make_env(scratch / "empty")
        version_run = run([godot, "--headless", "--version"], control, cwd=scratch)
        version = version_run.stdout.strip()
        m = re.fullmatch(r"(4\.\d+(?:\.\d+)?\.[a-z]+\d*)(?:\.[\w-]+)+", version)
        if version_run.returncode or not m:
            raise SystemExit(f"Could not identify exact Godot 4 editor version: {version!r}")
        template_version = m[1]
        if templates is None:
            default_data = Path(os.environ.get("XDG_DATA_HOME") or Path.home()/".local/share")
            templates = default_data / "godot" / "export_templates" / template_version
        installed = inventory(templates, template_version)
        project = scratch / "probe_src"
        project.mkdir()
        fixtures = Path(__file__).resolve().parent / "fixture"
        for filename in FIXTURE:
            shutil.copyfile(fixtures / filename, project / filename)
        pre = run([godot, "--headless", "--path", project, "--editor", "--import"], control, cwd=project)
        if pre.returncode or "ERROR:" in pre.stderr:
            raise SystemExit(f"Editor import failed: {pre.stderr.strip()}")
        src_run = run([godot, "--headless", "--path", project], control, cwd=project)
        src = parse_boot(src_run)
        if src is None or src.get("template") or not src.get("editor"):
            raise SystemExit(f"Source smoke failed or ran via an unexpected executable: {src_run.stdout} {src_run.stderr}")
        negatives = {}
        for flavor in FLAVORS:
            _, result = export(godot, project, control, scratch, "empty_templates", flavor)
            result["missing_template_confirmed"] = missing_template_confirmed(result, flavor)
            negatives[flavor] = result
        report = {
            "scope": "Minimal synthetic Linux x86_64 export capability only. No playable Relay, network match, rendered client, or platform certification.",
            "platform": platform.system()+" "+platform.machine(),
            "engine_version": version,
            "editor_executable_sha256": sha256(godot),
            "fixture_sha256": {name: sha256(fixtures / name) for name in FIXTURE},
            "template_inventory": installed,
            "source_editor_boot": src,
            "no_templates_negative": negatives,
            "preflight_passed": all(x["missing_template_confirmed"] for x in negatives.values()),
            "standalone": {},
        }
        staged_env = make_env(scratch / "installed")
        staged = Path(staged_env["XDG_DATA_HOME"]) / "godot" / "export_templates" / template_version
        staged.mkdir(parents=True)
        pending = {}
        for flavor in FLAVORS:
            item = installed["linux_x86_64"][flavor]
            if item["status"] != "present":
                report["standalone"][flavor] = {"status": "blocked", "reason": item["status"], "booted": False}
                continue
            name = template_name(flavor)
            shutil.copyfile(templates / name, staged / name)
            if sha256(staged / name) != item["sha256"]:
                raise SystemExit(f"Template changed while staging: {name}")
        for flavor in FLAVORS:
            if flavor in report["standalone"]:
                continue
            binary, result = export(godot, project, staged_env, scratch, "staged_templates", flavor)
            safe = (result["exit"] == 0 and not result["diagnostics"] and
                    result["files"] == [binary.name] and is_x86_64_elf(binary) and os.access(binary, os.X_OK))
            if safe:
                pending[flavor] = (binary, result)
            else:
                report["standalone"][flavor] = {"status": "failed_export", "result": result, "booted": False}
        # Launch binary with no sibling source tree/PCK and without --path/--main-pack.
        project.rename(scratch / ".source_removed")
        for flavor, (binary, result) in pending.items():
            proc = run([binary, "--headless"], staged_env, cwd=binary.parent)
            boot = parse_boot(proc)
            good = bool(boot and boot["template"] and not boot["editor"] and boot["commit"] == src["commit"]
                        and boot["version"] == src["version"] and boot["debug"] == (flavor == "debug")
                        and boot["release"] == (flavor == "release"))
            report["standalone"][flavor] = {
                "status": "verified" if good else "failed_launch",
                "booted": good,
                "boot": boot,
                "export": result,
                "artifact_bytes": binary.stat().st_size,
                "artifact_sha256": sha256(binary),
                "launch_exit": proc.returncode,
                "diagnostics": diagnostic_lines(proc, scratch),
            }
        return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path)
    p.add_argument("--godot", default="godot", help="Path or executable on PATH.")
    p.add_argument("--templates", type=Path, help="Trusted unpacked exact-version Linux template directory (no installation).")
    p.add_argument("--require-standalone", action="store_true", help="Exit nonzero unless release and debug standalone launches pass.")
    args = p.parse_args()
    if args.report.exists():
        p.error("Use a fresh output report path.")
    exe = shutil.which(args.godot)
    if not exe:
        p.error("Godot editor not found.")
    report = probe(Path(exe).resolve(), args.templates)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write("\n")
    stand = {k: v["status"] for k, v in report["standalone"].items()}
    print(f"{args.report}: preflight={report['preflight_passed']}, standalone={stand}")
    if not report["preflight_passed"] or any(x.startswith("failed_") for x in stand.values()):
        return 1
    if args.require_standalone and stand != {"release": "verified", "debug": "verified"}:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
