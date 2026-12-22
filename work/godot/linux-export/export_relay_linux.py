#!/usr/bin/env python3
"""Export the exact G29 receiver to Linux, only with the approved G32 template-pair receipt."""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import subprocess
import tempfile

from terminal_capture import launch_with_log

HOME = Path(__file__).resolve().parent
ENGINE = "4.8.stable.official.6b1d9928d"
EDITOR_SHA = "282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a"
REVIEWED_RECEIVERS = {
    "5948187690bad6edab5280a611db0db474d0877019a4dd19836955570d340cd4": "3b9a27f4 G29 before intermission fix",
    "4b52935481f0c4940003588152e1b01cc5c7faeb3d2a5d8c25d70fff48814b73": "G35 independently reviewed intermission fix",
}
RUNNER_SHA = "f0c87141c065419460d40e77fe63add342419fb1fa185028f97b4ac49bee666a"
PAIR_SIZE = {"debug": 76_843_784, "release": 75_827_976}
RELEASE_URL = "https://github.com/godotengine/godot-builds/releases/tag/4.8-stable"
PRESETS = {"production": "Relay Linux x86_64", "diagnostic": "Relay Linux x86_64 DIAGNOSTIC ONLY"}
NAMES = {"production": "relay-linux", "diagnostic": "relay-diagnostic-linux"}
HOST = "127.0.0.1"
DEFAULT_MAIN = "res://receiving/relay_game.tscn"


def require(condition, label):
    if not condition:
        raise ValueError(label)


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as inp:
        for block in iter(lambda: inp.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def elf_linux_x86_64(path):
    with path.open("rb") as f:
        head = f.read(20)
    return len(head) == 20 and head[:6] == b"\x7fELF\x02\x01" and int.from_bytes(head[18:20], "little") == 62


def load_g29(base):
    launcher_dir = base.resolve() / "launcher"
    launcher = launcher_dir / "launch_relay.py"
    manifest_path = launcher_dir / "source_manifest.json"
    receiver_digest = sha(manifest_path)
    require(sha(launcher) == RUNNER_SHA and receiver_digest in REVIEWED_RECEIVERS,
            "runner or receiver manifest differs from an explicitly reviewed exact pin")
    spec = importlib.util.spec_from_file_location("relay_g29", launcher)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, mod.load_manifest(), receiver_digest


def read_receipt(receipt_path):
    require(receipt_path is not None and receipt_path.is_file(), "blocked: G32 official matching template pair receipt is missing")
    receipt = json.loads(receipt_path.read_text())
    require(receipt.get("schema") == "g32-verified-linux-template-pair-v1" and receipt.get("verified_official_pair") is True,
            "blocked: no official G32 pair verification")
    require(receipt.get("root_approved_g33_export") is True and isinstance(receipt.get("approval_reference"), str) and receipt["approval_reference"].strip(),
            "blocked: root has not authorized G33 to export and run the verified official pair")
    require(receipt.get("engine_version") == ENGINE and receipt.get("upstream_release") == RELEASE_URL,
            "blocked: pair provenance/version differs from the exact project engine")
    pair = {}
    for role, expected_size in PAIR_SIZE.items():
        row = receipt.get("templates", {}).get(role, {})
        raw = row.get("path")
        value = row.get("sha256")
        require(isinstance(raw, str) and Path(raw).is_absolute() and isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value),
                f"blocked: missing absolute trusted {role} template path or SHA-256")
        path = Path(raw).resolve(strict=True)
        require(row.get("size") == expected_size and path.stat().st_size == expected_size and elf_linux_x86_64(path),
                f"blocked: wrong {role} file shape")
        require(sha(path) == value, f"blocked: {role} template changed after G32")
        pair[role] = path
    require(pair["debug"] != pair["release"], "blocked: debug and release must be distinct official members")
    return receipt, pair


def render_presets(pair):
    cfg = (HOME / "preset/export_presets.cfg.in").read_text()
    for role in ("debug", "release"):
        path = str(pair[role]) if pair else ""
        cfg = cfg.replace(f"@{role.upper()}@", json.dumps(path))
    require("@" not in cfg, "unused preset template token")
    return cfg


def staging(g29, dest, mod, manifest, diagnostic=False, pair=None):
    mod.stage(manifest, dest, project=g29.resolve() / "game")
    source_cfg = dest / "project.godot"
    initial = sorted(str(f.relative_to(dest)) for f in dest.rglob("*") if f.is_file())
    require(len(initial) == 16 and not list(dest.rglob("override.cfg")) and "[autoload]" not in source_cfg.read_text(),
            "production staging imported a test setting or extra source")
    if diagnostic:
        driver = g29.resolve() / "launcher/verify/relay_native_driver.gd"
        require(sha(driver) == manifest["diagnostics"]["sha256"], "G29 test-only driver differs")
        qa = dest / "verify/relay_native_driver.gd"
        qa.parent.mkdir()
        shutil.copyfile(driver, qa)
        with source_cfg.open("a") as cfg:
            cfg.write('\n[autoload]\nRelayNativeDriver="*res://verify/relay_native_driver.gd"\n')
    (dest / "export_presets.cfg").write_text(render_presets(pair))
    return sorted(str(f.relative_to(dest)) for f in dest.rglob("*") if f.is_file())


def isolated_env(parent_dir, tag):
    base = parent_dir / tag
    base.mkdir()
    d = dict(os.environ)
    for key in ("HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
        folder = base / key
        folder.mkdir()
        d[key] = str(folder)
    for key in ("RELAY_READY_FLAG","RELAY_QA_COMMAND","G21_MODE","G08_START_FLAG","G21_CAPTURE_DIR",
                "GODOT_EDITOR_SETTINGS","GODOT_USER_PATH","GODOT_EXPORT_TEMPLATE_DIR"):
        d.pop(key, None)
    d["GODOT_SILENCE_ROOT_WARNING"] = "1"
    return d


def exec_logged(argv, env, seconds=60):
    return subprocess.run(argv, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=seconds)


def version_of(exe, env):
    out = exec_logged([str(exe), "--version"], env, 15)
    require(out.returncode == 0 and ENGINE in out.stdout.split(), "version differs from exact editor/template commit")
    return ENGINE


def export_now(editor, source, output, mode, env):
    output.mkdir()
    exe = output / NAMES[mode]
    argv = [str(editor),"--headless","--path",str(source),"--export-release",PRESETS[mode],str(exe)]
    result = exec_logged(argv, env, 120)
    require(result.returncode == 0 and "ERROR:" not in result.stdout and "Permission denied" not in result.stdout,
            f"{mode} export failed:\n"+result.stdout[-16000:])
    pack = exe.with_suffix(".pck")
    require(exe.is_file() and elf_linux_x86_64(exe) and os.access(exe, os.X_OK), f"{mode} did not create a normal executable")
    require(pack.is_file() and pack.stat().st_size > 0, f"{mode} did not create paired PCK")
    require({x.name for x in output.iterdir()} == {exe.name, pack.name}, f"{mode} left unexpected binaries or files")
    return exe, pack, result.stdout[-16000:]


def audit_own_pack(editor, audit_project, pack, mode, env, negative=False):
    run = exec_logged([str(editor),"--headless","--path",str(audit_project),"--script","res://audit_own_pack.gd","--",str(pack),mode], env, 25)
    data = [json.loads(ln[len("G33_AUDIT "):]) for ln in run.stdout.splitlines() if ln.startswith("G33_AUDIT ")]
    require(len(data) == 1 and "SCRIPT ERROR:" not in run.stdout, "native PCK auditor failed:\n"+run.stdout[-6000:])
    require(data[0]["code"] == run.returncode == (1 if negative else 0), "invalid native export readback or diagnostic false negative")
    if negative:
        require(data[0].get("driver_present") and data[0].get("autoload_keys") == ["autoload/RelayNativeDriver"],
                "control pack was not actually the diagnostic receiver")
    return data[0]


def actual_pack_processes(g29, exe, pack, tmp, diagnostic):
    """Use executable/PCK directly—no source --path, application scene override, or editor executable."""
    require(pack==exe.with_suffix(".pck"),"official release expects adjacent same-basename PCK without CLI path overrides")
    env_common = isolated_env(tmp, "pack-runtime")
    flag = tmp / "all-loopback"
    env_common["RELAY_READY_FLAG"] = str(flag)
    ps, logs, audit, cmds, readers = [], [], [], [], []
    with contextlib.ExitStack() as stack:
        sockets = [stack.enter_context(socket.socket(socket.AF_INET, socket.SOCK_DGRAM)) for _ in range(3)]
        for s in sockets: s.bind((HOST,0))
        ports = [s.getsockname()[1] for s in sockets]
        try:
            for i,role in enumerate(("authority","client","client")):
                sockets[i].close()
                log=tmp/f"installed_role{i}.log"; logs.append(log)
                cmd=[str(exe), "--headless", "--", f"--role={role}", f"--port={ports[0]}"]
                if i:cmd.append(f"--bind-port={ports[i]}")
                env=env_common.copy()
                if diagnostic and i:env["RELAY_QA_COMMAND"]=str(tmp/f"command{i}.json")
                child,reader=launch_with_log(cmd,log,cwd=exe.parent,env=env)
                ps.append(child);cmds.append(cmd);readers.append(reader)
                g29.wait_for(ps,logs,lambda r:g29.many(r[i],"ready" if i==0 else "connected"),f"actual package {role} ready")
                require(f"Godot Engine v{ENGINE}" in log.read_text(errors="replace"),"template launch did not report exact engine hash")
                seen=g29.kernel_udp(child.pid)
                require(seen==[[HOST,ports[i]]],f"actual export socket mismatch: {seen}")
                audit.append({"role":role,"pid":child.pid,"bindings":seen})
            flag.touch()
            if diagnostic:
                summary = g29.verification(ps,logs,tmp)
                require(all(p.returncode==0 for p in ps),"diagnostic package exited nonzero")
                for reader in readers:reader.join(2)
            else:
                # Observe the real idle normal app. No test hooks or state writes.
                g29.wait_for(ps,logs,lambda r:all(g29.many(x,"view_bound") and g29.many(x,"client_poses") for x in r[1:]),
                             "Production same-host roster and camera ownership")
                host,*clients=[g29.events(log) for log in logs]
                ids=sorted(g29.single(c,"connected")["id"] for c in clients)
                require(len(set(ids))==2 and [r["id"] for r in g29.many(host,"spawn")]==ids,"production package did not establish two authority-owned bodies")
                for c in clients:
                    identity=g29.single(c,"connected")["id"]
                    view=g29.single(c,"view_bound")
                    require(view["local_id"]==identity and view["remote_id"] in ids and view["remote_id"]!=identity and
                            all(q["camera_matches_root"] for q in g29.many(c,"client_poses")),"normal packaged camera binding is wrong")
                require(not g29.many(host,"award"), "production no-input launch granted a score")
                summary={"booted_active_with_two_clients":True,"ids":ids,"no_scripted_driver":True,
                         "test_stops_processes_after_readback":True,"human_display_verified":False}
            rows = [g29.events(q) for q in logs]
            require(all(g29.single(r,"bound")["main"]==g29.single(r,"bound")["configured_main"]==DEFAULT_MAIN for r in rows),
                    "a packaged runtime used the wrong configured main scene")
            raw = [x.read_text(errors="replace") for x in logs]
            require(not any("ERROR:" in x for x in raw),"packaged engine emitted errors before controlled stop")
            if not diagnostic:
                require(not any("G25QA " in x for x in raw),"normal package executed a test driver")
            main = [{"name":p.name,"sha256":sha(p),"bytes":p.stat().st_size} for p in (exe,pack)]
            report = {"mode":"diagnostic-release-template" if diagnostic else "production-release-bootstrap",
                      "from_executable_and_adjacent_same_basename_pack_only":True,"stdout_readback":"private terminal; no runtime settings override","commands":[[Path(c[0]).name]+[Path(k).name if k==str(pack) else k for k in c[1:]] for c in cmds],
                      "artifacts":main,"udp":audit,"summary":summary,
                      "clean_application_exits":[p.returncode for p in ps] if diagnostic else None,"events":rows}
            if diagnostic:report["test_native_inputs"]=[g29.diagnostic(x) for x in logs[1:]]
            return report
        finally:
            for p in ps:
                if p.poll() is None:p.terminate()
            for p in ps:
                try:p.wait(timeout=3)
                except subprocess.TimeoutExpired:p.kill();p.wait()
            for reader in readers:reader.join(2)


def preflight(cfg):
    mod, manifest, receiver_digest = load_g29(cfg.receiver)
    with tempfile.TemporaryDirectory(prefix="relay-g33-preflight-") as name:
        tmp=Path(name)
        prod=staging(cfg.receiver,tmp/"clean-runtime",mod,manifest)
        diag=staging(cfg.receiver,tmp/"test-only",mod,manifest,diagnostic=True)
        require(set(diag)-set(prod)=={"verify/relay_native_driver.gd"}, "unexpected diagnostic file difference")
        runtime_cfg=(tmp/"clean-runtime/project.godot").read_text()
        diag_cfg=(tmp/"test-only/project.godot").read_text()
        require(diag_cfg.startswith(runtime_cfg) and diag_cfg.count("RelayNativeDriver")==1 and "RelayNativeDriver" not in runtime_cfg,
                "diagnostic impure staging")
        return {"task":"G33","state":"source/preset staging only","receiver_manifest":receiver_digest,
                "production_stage":prod,"diagnostic_stage":diag,"gameplay_file_hashes":{r["path"]:r["sha256"] for r in manifest["files"]},
                "export_attempted":False,"package_created":False,"positive_gate":"G32 verified official release/debug and separate explicit export/run approval"}


def build(cfg):
    receipt,pair=read_receipt(cfg.receipt)
    require(platform.system()=="Linux" and platform.machine()=="x86_64","G33 supports only Linux x86_64")
    mod, manifest, receiver_digest=load_g29(cfg.receiver)
    require(receipt.get("approved_receiver_manifest_sha256")==receiver_digest,
            "blocked: template receipt does not approve executing this reviewed receiver revision")
    editor=Path(cfg.godot).resolve(strict=True)
    require(sha(editor)==EDITOR_SHA,"wrong exact local official Godot editor for pinned G29")
    require(cfg.output is not None and not cfg.output.exists(),"explicit new output directory required")
    with tempfile.TemporaryDirectory(prefix="relay-g33-build-") as name:
        tmp=Path(name)
        env=isolated_env(tmp,"editor-home")
        version_of(editor,env)
        for member in pair.values():version_of(member,env)
        audit_dir=tmp/"audit-project";audit_dir.mkdir()
        (audit_dir/"project.godot").write_text('config_version=5\n\n[application]\nconfig/name="Relay own-pack audit"\n')
        shutil.copyfile(HOME/"audit_own_pack.gd",audit_dir/"audit_own_pack.gd")
        report={"task":"G33","engine":ENGINE,"editor_sha256":EDITOR_SHA,"receiver_manifest_sha256":receiver_digest,
                "reviewed_source_pin":REVIEWED_RECEIVERS[receiver_digest],
                "approval_reference":receipt["approval_reference"],"template_sha256":{k:sha(v) for k,v in pair.items()},
                "packs":{},"source_scope":"existing G29 source proof, not a substitute for either packaged test",
                "remaining":["production graphics and human controls not assessed","diagnostic export is not production delivery",
                             "no other platform, public connectivity, or 20-player claim"]}
        masks={}
        product={}
        for mode in ("production","diagnostic"):
            staging(cfg.receiver,tmp/f"{mode}-source",mod,manifest,diagnostic=(mode=="diagnostic"),pair=pair)
            exe,pack,export_log=export_now(editor,tmp/f"{mode}-source",tmp/f"{mode}-output",mode,env)
            require(sha(exe)==receipt["templates"]["release"]["sha256"],"nonembedded executable differs from official release template")
            value=audit_own_pack(editor,audit_dir,pack,mode,env)
            run_dir=tmp/f"{mode}-runtime";run_dir.mkdir()
            native=actual_pack_processes(mod,exe,pack,run_dir,diagnostic=(mode=="diagnostic"))
            report["packs"][mode]={"native_pck_inventory":value,"native_packaged_processes":native,"release_export_log":export_log}
            masks[mode]=pack;product[mode]=exe
        report["diagnostic_pack_rejected_as_production"]=audit_own_pack(editor,audit_dir,masks["diagnostic"],"production",env,negative=True)
        cfg.output.mkdir(parents=True,exist_ok=False)
        for mode in ("production","diagnostic"):
            folder=cfg.output/("production" if mode=="production" else "diagnostic-test-only")
            folder.mkdir()
            for path in product[mode],masks[mode]:shutil.copy2(path,folder/path.name)
        for helper in ("play_packaged.py","terminal_capture.py"):
            shutil.copy2(HOME/helper,cfg.output/helper)
        (cfg.output/"G33-packaged-evidence.json").write_text(json.dumps(report,indent=2)+"\n")
        return {"task":"G33","state":"Linux release and diagnostic packs emitted, audited and run separately",
                "receiver_manifest_sha256":receiver_digest,"reviewed_source_pin":REVIEWED_RECEIVERS[receiver_digest],
                "production_bootstrap":report["packs"]["production"]["native_packaged_processes"]["summary"],
                "diagnostic_gameplay":report["packs"]["diagnostic"]["native_packaged_processes"]["summary"],
                "report":str(cfg.output/"G33-packaged-evidence.json")}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--receiver",type=Path,default=HOME.parent/"g29")
    p.add_argument("--godot",default=shutil.which("godot") or "godot")
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight",action="store_true",help="no template execution or export")
    mode.add_argument("--build",action="store_true",help="requires explicit verified and approved G32 receipt")
    p.add_argument("--receipt",type=Path);p.add_argument("--output",type=Path);p.add_argument("--report",type=Path)
    cfg=p.parse_args()
    try:
        result=preflight(cfg) if cfg.preflight else build(cfg)
    except (ValueError, OSError, subprocess.SubprocessError, RuntimeError) as exc:
        p.exit(2, f"{exc}\n")
    json_result=json.dumps(result,indent=2)+"\n"
    if cfg.report:cfg.report.write_text(json_result)
    else:print(json_result,end="")
