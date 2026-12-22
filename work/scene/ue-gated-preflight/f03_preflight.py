"""Read-only gate diagnostics for a future authorized FPS Game F03 run. No Unreal invocation."""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path, PurePosixPath

SCHEMA = "fps-game/f03-static/v1"
KINDS = {"Client", "Server"}
CACHE_KEYS = {"project_binaries", "project_intermediate", "project_saved", "project_ddc",
              "shared_ddc", "author_plugin_cache", "project_target_outputs"}
ARTIFACT_KEYS = {"binary", "native_target_receipt", "build_log"}
PIN_KEYS = {"engine_build", "compiler", "linker", "platform_sdk", "plugin_manifest"}
SHA_RE = re.compile(r"[0-9a-f]{64}\Z")
GIT_RE = re.compile(r"[0-9a-f]{40}\Z")
ID_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,79}\Z")
RUN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{5,79}\Z")


class Check:
    def __init__(self):
        self.issues = []

    def need(self, ok, code, subject=None):
        if not ok:
            problem = {"code": code}
            if subject is not None:
                problem["subject"] = subject
            self.issues.append(problem)
        return bool(ok)

    def result(self, mode, **details):
        return dict(
            schema=SCHEMA, mode=mode,
            status="blocked" if self.issues else "static_checks_only",
            planner_acceptance=False, planner_state_written=False, engine_executed=False,
            cannot_attest=[
                "F02 authorization/acceptance or licensing",
                "fidelity of externally authored clean-run, platform and target declarations",
                "engine extraction of native receipt semantics, compilation, or target execution",
                "N01 readiness, N02 roster, gameplay or transfer",
            ],
            issues=self.issues, **details,
        )


def unique_keys(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("duplicate JSON key")
        out[k] = v
    return out


def bad_constant(value):
    raise ValueError("non-finite literal")


def load_json(path):
    if not path.is_file() or not path.stat().st_size or path.stat().st_size > 2**20:
        raise ValueError("missing, empty or oversized JSON")
    d = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys,
                   parse_constant=bad_constant)
    if not isinstance(d, dict):
        raise ValueError("expected a JSON object")
    return d


def read_json(path, c, name):
    try:
        return load_json(path)
    except (OSError, ValueError, RecursionError):
        c.need(False, "INPUT_JSON_INVALID", name)
        return {}


def text_value(v):
    return isinstance(v, str) and bool(v.strip()) and len(v) <= 256


def matches(pattern, v):
    return isinstance(v, str) and bool(pattern.fullmatch(v))


def integer(v):
    return type(v) is int  # JSON true and false are not times or file lengths.


def local_artifact(root, raw):
    # Limit file reads even for malicious or mistaken manifests. No drive letters,
    # link following, dot segments, aliases with backslash, alternate streams or reads from PATH.
    if not text_value(raw) or any(ord(x) < 32 or x in ":\\\x7f" for x in raw):
        raise ValueError("invalid relative path")
    rel = PurePosixPath(raw)
    if rel.is_absolute() or any(x in ("", ".", "..") for x in raw.split("/")):
        raise ValueError("invalid relative path")
    f = root
    for part in rel.parts:
        f /= part
        if f.is_symlink():
            raise ValueError("linked artifact")
    if not f.is_file() or not f.resolve(strict=True).is_relative_to(root):
        raise ValueError("absent or outside root")
    return f


def stage_guard(d, root_raw, c):
    """Check reproducible manifest facts; the signed planner governs authorization."""
    if not c.need(isinstance(d, dict), "MANIFEST_NOT_OBJECT"):
        return {}
    try:
        root = root_raw.resolve(strict=True)
        if root_raw.is_symlink() or not root.is_dir():
            raise ValueError("invalid evidence root")
    except (OSError, ValueError, RuntimeError):
        root = None
        c.need(False, "OUTPUT_DIRECTORY_MISSING")

    start, end = d.get("started_ns"), d.get("finished_ns")
    window = integer(start) and integer(end) and 0 < start < end
    c.need(window, "RUN_WINDOW_INVALID")
    c.need(d.get("process_exit_code") == 0 and integer(d.get("process_exit_code")),
           "BUILD_EXIT_NOT_ZERO")
    caches = d.get("before_run_cache_check")
    c.need(isinstance(caches, dict) and set(caches) == CACHE_KEYS
           and all(caches[k] is False for k in CACHE_KEYS), "CACHE_BASELINE_UNCLEAN_OR_UNKNOWN")
    c.need(d.get("initial_output_entries") == [], "OUTPUT_STAGING_NOT_EMPTY_OR_UNRECORDED")
    return (root, start, end, window)


def check_manifest(plan, run, root_raw):
    c = Check()
    c.need(plan.get("schema") == SCHEMA and run.get("schema") == SCHEMA, "SCHEMA_MISMATCH")
    c.need(plan.get("purpose") == "f03-clean-empty-client-and-server"
           and run.get("purpose") == plan.get("purpose"), "PURPOSE_MISMATCH")
    for doc in (plan, run):
        c.need(doc.get("planner_acceptance") is False, "ACCEPTANCE_CLAIM_FORBIDDEN")
    c.need(matches(GIT_RE, plan.get("checkout")) and run.get("checkout") == plan.get("checkout"),
           "CHECKOUT_MISSING_OR_WRONG")
    c.need(matches(RUN_RE, plan.get("run_id")) and run.get("run_id") == plan.get("run_id"),
           "RUN_ID_MISSING_OR_WRONG")
    pins = plan.get("pins")
    c.need(isinstance(pins, dict) and set(pins) == PIN_KEYS and all(text_value(x) for x in pins.values())
           and run.get("pins") == pins, "TOOLCHAIN_PIN_MISSING_OR_WRONG")
    exp, found = plan.get("expected_targets"), run.get("targets")
    if not c.need(isinstance(exp, dict) and set(exp) == KINDS, "PLAN_MUST_NAME_CLIENT_AND_SERVER"):
        exp = {}
    if not c.need(isinstance(found, dict) and set(found) == KINDS, "CLIENT_AND_SERVER_REQUIRED"):
        found = {}
    root, start, end, window = stage_guard(run, root_raw, c)
    seen_paths, seen_files, binary_hashes, target_names = set(), set(), set(), set()
    checked_files = 0
    for k in sorted(KINDS):
        e, a = exp.get(k), found.get(k)
        if not c.need(isinstance(e, dict), "TARGET_PLAN_MISSING", k):
            continue
        target_name = e.get("target_name")
        val = {x: e.get(x) for x in ("target_name", "platform", "arch", "configuration", "target_type")}
        c.need(matches(ID_RE, target_name) and text_value(e.get("platform"))
               and text_value(e.get("arch")) and e.get("configuration") == "Development"
               and e.get("target_type") == k, "TARGET_PLAN_INVALID", k)
        if matches(ID_RE, target_name):
            c.need(target_name.casefold() not in target_names, "TARGET_NAMES_DUPLICATE", k)
            target_names.add(target_name.casefold())
        if not c.need(isinstance(a, dict), "TARGET_EVIDENCE_MISSING", k):
            continue
        c.need({x: a.get(x) for x in val} == val, "WRONG_TARGET_CONFIGURATION_OR_PLATFORM", k)
        c.need(a.get("process_exit_code") == 0 and integer(a.get("process_exit_code")),
               "TARGET_EXIT_NOT_ZERO", k)
        records = a.get("artifacts")
        if not c.need(isinstance(records, dict) and set(records) == ARTIFACT_KEYS,
                      "TARGET_ARTIFACTS_MISSING", k):
            continue
        for kind in sorted(ARTIFACT_KEYS):
            rec = records[kind]
            tag = f"{k}:{kind}"
            if not c.need(isinstance(rec, dict), "ARTIFACT_RECORD_INVALID", tag):
                continue
            raw, size, digest = rec.get("path"), rec.get("size"), rec.get("sha256")
            if not c.need(text_value(raw) and integer(size) and size > 0 and matches(SHA_RE, digest),
                          "ARTIFACT_IDENTITY_INVALID", tag):
                continue
            if not c.need(raw.casefold() not in seen_paths, "ARTIFACT_PATH_REUSED", tag):
                continue
            seen_paths.add(raw.casefold())
            if root is None:
                continue
            try:
                f = local_artifact(root, raw)
                before = f.stat()
                st_id = (before.st_dev, before.st_ino)
                if not c.need(st_id not in seen_files, "ARTIFACT_FILE_REUSED", tag):
                    continue
                seen_files.add(st_id)
                if not c.need(before.st_size == size, "ARTIFACT_LENGTH_MISMATCH", tag):
                    continue
                if not c.need(window and start <= before.st_mtime_ns <= end,
                              "ARTIFACT_STALE_OR_CLOCK_MISMATCH", tag):
                    continue
                with f.open("rb") as handle:
                    actual = hashlib.file_digest(handle, "sha256").hexdigest()
                after = f.stat()
                if not c.need((before.st_dev, before.st_ino, before.st_mtime_ns, before.st_size)
                              == (after.st_dev, after.st_ino, after.st_mtime_ns, after.st_size),
                              "ARTIFACT_CHANGED_DURING_CHECK", tag):
                    continue
                if not c.need(actual == digest, "ARTIFACT_DIGEST_MISMATCH", tag):
                    continue
                if kind == "binary":
                    c.need(actual not in binary_hashes, "CLIENT_SERVER_BINARY_BYTES_IDENTICAL", tag)
                    binary_hashes.add(actual)
                checked_files += 1
            except (OSError, ValueError, RuntimeError):
                c.need(False, "ARTIFACT_UNREADABLE_OR_OUTSIDE_STAGING", tag)
    return c.result("manifest", target_artifact_files_checked=checked_files)


def module_from_descriptor(doc, c):
    version = doc.get("FileVersion")
    c.need(integer(version) and version > 0, "PROJECT_FILE_VERSION_INVALID")
    mods = doc.get("Modules")
    ok = (isinstance(mods, list) and len(mods) == 1 and isinstance(mods[0], dict)
          and mods[0].get("Type") == "Runtime" and matches(ID_RE, mods[0].get("Name")))
    if not c.need(ok, "ONE_RUNTIME_MODULE_REQUIRED"):
        return None
    # Project preflight is a narrowly scoped blank fixture, not a future shipped game.
    ext = doc.get("Plugins", [])
    c.need(isinstance(ext, list) and all(isinstance(x, dict) and x.get("Enabled") is False for x in ext),
           "EXPLICIT_NONEMPTY_PLUGIN_ENABLEMENT_NOT_ALLOWED")
    return mods[0]["Name"]


def executable_file(p):
    try:
        return p.is_file() and p.stat().st_size > 0
    except OSError:
        return False


def probe(project=None, build_tool=None, output_root=None):
    c = Check()
    candidates = [shutil.which(n) for n in ("UnrealBuildTool", "RunUBT", "RunUBT.sh", "RunUBT.bat")]
    discovered = any(x is not None and executable_file(Path(x)) for x in candidates)
    c.need(executable_file(build_tool) if build_tool is not None else discovered,
           "BUILD_TOOL_NOT_FOUND_IN_CHECKED_LOCATIONS")
    c.need(project is not None and project.suffix.lower() == ".uproject" and executable_file(project),
           "PROJECT_DESCRIPTOR_MISSING")
    if not any(item["code"] == "PROJECT_DESCRIPTOR_MISSING" for item in c.issues):
        desc = read_json(project, c, "project_descriptor")
        module = module_from_descriptor(desc, c)
        if module:
            s = project.parent / "Source"
            c.need(executable_file(s / module / (module + ".Build.cs")), "RUNTIME_MODULE_RULE_MISSING")
            # Counts conventional declared paths only; does not try to interpret C# expressions.
            for name in sorted(KINDS):
                f = s / (project.stem + name + ".Target.cs")
                c.need(executable_file(f), "CONVENTIONAL_TARGET_RULE_MISSING", name)
    outputs = output_root is not None and output_root.is_dir()
    c.need(outputs, "OUTPUT_DIRECTORY_MISSING")
    if outputs:
        try:
            c.need(next(output_root.iterdir(), None) is not None, "OUTPUT_DIRECTORY_EMPTY")
        except OSError:
            c.need(False, "OUTPUT_DIRECTORY_UNREADABLE")
    return c.result("runner_availability", build_tool_path_supplied=build_tool is not None,
                    path_tool_candidate_present=discovered, project_path_supplied=project is not None,
                    output_path_supplied=output_root is not None)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    q = sub.add_parser("probe")
    q.add_argument("--project", type=Path)
    q.add_argument("--build-tool", type=Path, help="Optional exact local path; files are never run")
    q.add_argument("--output-root", type=Path)
    q = sub.add_parser("check")
    q.add_argument("--plan", type=Path, required=True)
    q.add_argument("--run", type=Path, required=True)
    q.add_argument("--artifact-root", type=Path, required=True)
    a = p.parse_args()
    if a.mode == "probe":
        result = probe(project=a.project, build_tool=a.build_tool, output_root=a.output_root)
    else:
        c = Check()
        plan, run = read_json(a.plan, c, "independent_plan"), read_json(a.run, c, "observed_run")
        result = c.result("manifest", target_artifact_files_checked=0) if c.issues else (
            check_manifest(plan, run, a.artifact_root))
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "static_checks_only" else 2


if __name__ == "__main__":
    sys.exit(main())
