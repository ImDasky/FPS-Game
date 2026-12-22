"""Run in two separate, authorized Unreal Editor Python commandlets. See README."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys

import unreal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from relay_f02_guard import axis_map, judge_pair, need, package_prefix

BASE = "be942a2dde57232413cd92770fc3d3f1032d11c0"
FIXTURES = {
    "positive": ("SM_F02_Positive", 2269367, "f5dde013a653317bedf300f4ad409ffa8096c68995e77b294e280e0f793d9ba4"),
    "negative": ("SM_F02_WrongUnits", 2350618, "f86848a4e95dca315512b8f363bd6247940a5188721d60c50dd654024a17080f"),
}
# These profiles verify the default OBJ router's observed metadata; neither forces a factory.
PROFILES = {"legacy": "FbxStaticMeshImportData", "interchange": "InterchangeAssetImportData"}
MARKER = "FPS-Game F02 disposable project"
TASK_FLAGS = dict(automated=True, async_=False, replace_existing=False,
                  replace_existing_settings=False, save=False)
COMPANIONS = (".uasset", ".uexp", ".ubulk", ".m.ubulk", ".uptnl")

def utc():
    return datetime.now(timezone.utc).isoformat()

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def unlinked(path):
    # On Windows resolve() also follows junctions; never let a scoped child alias elsewhere.
    need(not path.is_symlink() and path.resolve() == path, "Scoped path is aliased.")
    return path

def file_pin(path):
    need(unlinked(path).is_file() and path.stat().st_size > 0, f"Missing or empty {path.name}")
    return {"bytes": path.stat().st_size, "sha256": sha(path)}

def write_report(path, report):
    payload = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    with unlinked(path).open("x", encoding="utf8", newline="\n") as f:
        f.write(payload)

def checked_project():
    requested = Path(os.environ["RELAY_F02_PROJECT"])
    need(requested.is_absolute() and requested.name == "RelayF02Probe.uproject",
         "Use an explicit absolute path to a disposable RelayF02Probe.uproject.")
    path_api = unreal.Paths
    actual = Path(path_api.convert_relative_path_to_full(path_api.get_project_file_path()))
    project = unlinked(requested.resolve(strict=True))
    need(not requested.is_symlink() and project == actual.resolve(strict=True) and
         project.name == "RelayF02Probe.uproject", "Opened project does not match the explicit disposable project.")
    need(not json.loads(project.read_text(encoding="utf-8-sig")).get("Modules"),
         "This editor-only probe needs a blank, content-only project.")
    root = project.parent
    marker = unlinked(root / ".relay-f02-disposable")
    need(marker.is_file() and marker.stat().st_size <= 80 and marker.read_text(encoding="ascii").strip() == MARKER,
         "Missing disposable project marker.")
    content = unlinked(root / "Content")
    need(Path(path_api.convert_relative_path_to_full(path_api.project_content_dir())).resolve() == content,
         "Unexpected /Game content mount.")
    return project

def object_path(prefix, role):
    stem = FIXTURES[role][0]
    return f"{prefix}/{stem}.{stem}"

def pinned_sources():
    raw = Path(os.environ["RELAY_F02_INPUT_DIR"])
    need(raw.is_absolute(), "Supply the absolute path to the frozen OBJ pair.")
    folder = raw.resolve(strict=True)
    result = {}
    for role, (stem, size, digest) in FIXTURES.items():
        name = folder / (stem + ".obj")
        need(file_pin(name) == {"bytes": size, "sha256": digest}, "Input is not the frozen OBJ: " + name.name)
        result[role] = name
    return result

def native_files(folder):
    allowed = {stem + ext for stem, _, _ in FIXTURES.values() for ext in COMPANIONS}
    primaries = {stem + ".uasset" for stem, _, _ in FIXTURES.values()}
    need(unlinked(folder).is_dir(), "Missing native package folder.")
    found = {entry.name: entry for entry in folder.iterdir()}
    need(primaries <= found.keys() <= allowed, "Missing or unexpected receiver files.")
    return {name: file_pin(path) for name,path in sorted(found.items())}

def mesh_metadata(mesh, expected_path, profile, expected_basename):
    need(isinstance(mesh, unreal.StaticMesh) and mesh.get_path_name() == expected_path,
         "Missing StaticMesh at its allowed object path.")
    data = mesh.get_editor_property("asset_import_data")
    need(data is not None, "Asset has no import provenance.")
    class_name = data.get_class().get_name()
    need(class_name == PROFILES[profile],
         f"Default OBJ router returned {class_name}, not the predeclared {PROFILES[profile]}.")
    filename = data.script_get_first_filename() if profile == "interchange" else data.get_first_filename()
    need(unreal.Paths.get_clean_filename(filename) == expected_basename,
         "Stored import source does not match the frozen fixture name.")
    return {"class": "StaticMesh", "object_path": expected_path, "import_data_class": class_name,
            "source_basename": expected_basename}

def vector3(v):
    return [float(v.x), float(v.y), float(v.z)]

def native_measurement(mesh):
    need(mesh.get_num_lods() >= 1, "No StaticMesh LOD0 is available in this commandlet.")
    box = mesh.get_bounding_box()  # Local FBox including configured extensions.
    need(bool(box.is_valid), "StaticMesh returned an invalid local FBox.")
    return {"min_cm": vector3(box.min), "max_cm": vector3(box.max),
            "negative_extension_cm": vector3(mesh.get_editor_property("negative_bounds_extension")),
            "positive_extension_cm": vector3(mesh.get_editor_property("positive_bounds_extension")),
            "lod0_vertices": mesh.get_num_vertices(0), "lod0_triangles": mesh.get_num_triangles(0)}

def phase_import(assets, prefix, packages, reports, frozen):
    inputs = pinned_sources()
    need(not packages.exists() and not reports.exists(), "Run already exists; choose a fresh run ID.")
    need(not any(assets.does_asset_exist(object_path(prefix, role)) for role in inputs),
         "Refusing to import over an existing object.")
    reports.mkdir(parents=True, exist_ok=False)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    pending = {}
    for role, source in inputs.items():
        task = unreal.AssetImportTask()
        for key,value in dict(TASK_FLAGS, filename=str(source),destination_path=prefix).items():
            setattr(task, key, value)
        # File/object names are pinned; Interchange may ignore destination_name.
        # No factory/FbxImportUI override or forced fallback.
        tools.import_asset_tasks([task])
        objects = list(task.get_objects())
        need(len(objects) == 1, f"{role}: import did not return exactly one unsaved object.")
        mesh = objects[0]
        pending[role] = (mesh, mesh_metadata(mesh, object_path(prefix,role), frozen["profile"],source.name))
    need(pinned_sources() == inputs, "Input changed during import.")
    need(not packages.exists() or not any(unlinked(packages).iterdir()),
         "OBJ router wrote files before the explicit scoped saves.")
    for mesh, _ in pending.values():
        need(assets.save_loaded_asset(mesh, False), "Unreal package save failed.")
    files = native_files(packages)
    write_report(reports / "import.json", {"status": "IMPORTED_AND_SAVED_NOT_YET_READ_BACK",
        "run": frozen, "pid": os.getpid(), "time_utc": utc(), "task_flags": TASK_FLAGS,
        "objects": {role: meta for role, (_,meta) in pending.items()}, "native_files": files})
    unreal.log("RELAY_F02_IMPORT_SAVED " + frozen["run_id"])

def phase_readback(assets, prefix, packages, reports, frozen):
    record = unlinked(reports / "import.json")
    raw = record.read_bytes()
    old = json.loads(raw)
    need(old["status"] == "IMPORTED_AND_SAVED_NOT_YET_READ_BACK" and old["run"] == frozen and
         old["pid"] != os.getpid(), "Use the same pinned run in a fresh Unreal process.")
    target = unlinked(reports / "readback.json")
    need(not target.exists(), "Readback already exists; no overwrite.")
    before = native_files(packages)
    need(before == old["native_files"], "Saved package bytes differ from the import run.")
    measured = {}
    for role, (stem,_,_) in FIXTURES.items():
        path = object_path(prefix,role)
        mesh = assets.load_asset(path)  # Package-only: no original OBJ read, reimport, or save.
        metadata = mesh_metadata(mesh, path, frozen["profile"],stem+".obj")
        need(metadata == old["objects"][role], "Reopened source identity differs.")
        measured[role] = {**metadata, **native_measurement(mesh)}
    result = judge_pair(measured["positive"], measured["negative"], frozen["axes"])
    need(native_files(packages) == before, "Readback unexpectedly changed native package bytes.")
    write_report(target, {"status": "PASS_UE_IMPORT_PROBE_ONLY" if result["passed"] else "FAIL_UE_SCALE_PROBE",
        "run": frozen, "pid": os.getpid(), "time_utc": utc(), "import_json_sha256": hashlib.sha256(raw).hexdigest(),
        "native_files": before, "measurements": measured, "guard": result,
        "not_tested": ["GPU capture", "cook", "client/server build", "gameplay", "Relay art approval"]})
    need(result["passed"], "Scale witness did not meet the contract; see readback.json.")
    unreal.log("RELAY_F02_PASS_READBACK " + frozen["run_id"])

def main():
    stage = os.environ["RELAY_F02_STAGE"]
    need(stage in ("import", "readback"), "Set RELAY_F02_STAGE=import or readback.")
    profile = os.environ["RELAY_F02_EXPECT_PROFILE"]
    need(profile in PROFILES, "Predeclare the expected default router profile: legacy or interchange.")
    axes = list(axis_map([int(v) for v in os.environ["RELAY_F02_AXIS_MAP"].split(",")]))
    run_id = os.environ["RELAY_F02_RUN_ID"]
    prefix = package_prefix(run_id)
    project = checked_project()
    packages = unlinked(project.parent / "Content" / "RelayF02" / run_id)
    reports = unlinked(project.parent / "Saved" / "RelayF02Evidence" / run_id)
    version = unreal.SystemLibrary.get_engine_version()
    need(bool(version), "Missing Unreal version.")
    frozen = {"base": BASE, "run_id": run_id, "package_prefix": prefix, "profile": profile,
              "axes": axes, "engine_build": version, "uproject_sha256": sha(project),
              "probe_sha256": sha(HERE / "relay_f02_editor.py"),"guard_sha256": sha(HERE / "relay_f02_guard.py"),
              "fixture_sha256": {role: row[2] for role,row in FIXTURES.items()}}
    assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    need(assets is not None, "No EditorAssetSubsystem in this process.")
    action = phase_import if stage == "import" else phase_readback
    action(assets,prefix,packages,reports,frozen)

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        unreal.log_error(f"RELAY_F02_HOLD: {exc}")
        raise
