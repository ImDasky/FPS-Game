#!/usr/bin/env python3
"""Hashes and stages exact G63 Linux export inputs without launching any executable."""
from __future__ import annotations
import argparse
import configparser
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import tempfile

HERE=Path(__file__).resolve().parent
WORKSPACE=HERE.parents[1]
G63="b65b2abf17d4e6cbc3056a312c79f9c9517b99328db8860f5448b4e0e9ef2459"
G44="4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0"
G63_ORACLE="e0184930126ea1bdfe6562d60d93204fe3cfc45c55460e322b9716188a77fed0"
G63_PROOF="0f05a1c8ae4496241df0349c62c9fd5499e5319750a1182461bae4b8726db745"
G63_RUNNER="203338263e7707da26813d30c9d59a8174faa9eeed86ce5628ba576b6f3e707a"
G46_WRAPPER="db891b4ded009ae890cd8e3e4aa8738314fea48157805eda70ba3f21e499df7a"
G32_G11="762ca0608404178835b9fd5710f9d4b0094435fef1918db5998564954d0ba819"
EDITOR="282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a"
ENGINE="4.8.stable.official.6b1d9928d"
ENGINE_COMMIT="6b1d9928daae3867beddb1110a99468b4b09cf34"
DRIVER_SHA="2d79ec3e5ad979369e8aae81c28906534c38ae822cab22cd5d1d2c6b285dd391"
NORMAL_RUN="verify/relay_native_driver.gd"
MAIN="res://receiving/relay_game.tscn"
MAP="scenes/relay_slice.tscn"
PROFILE="authority_prep/relay_compatibility.gd"
ADDED={PROFILE:"71135b872d5a45194cbf822050731ca92b3198c6d724fc1a521913c17f5eaf9d"}
MODIFIED={
    "authority_prep/relay_round_link.gd":"c1c8d76dff0419da1ad126f302bd677284ebee14af2983d47b632b08093ceb09",
    "receiving/relay_game.gd":"6fa1c98a23b639460acf4d5d5309e62cc6e88e8e6620480b8537849de35667d7",
}
TEMPLATES={
    "debug":("linux_debug.x86_64",76_843_784,"468475c29585905444a5d2e3bd46eddce28e047f0f1609f2f05a873d8e29616a"),
    "release":("linux_release.x86_64",75_827_976,"b82e14a8372e07ac58abf333459175bbe2c156e2c66258390dcc7adb4900a535"),
}
OLD_PCKS={
    "production/relay-linux.pck":"71332b70f8e0dc61b129c0b95b240c30a1bd4a5d0d0a9f599465619a5d50e54f",
    "diagnostic-test-only/relay-diagnostic-linux.pck":"c508d30d17453f9a02edb0cdc8b4b4ccf14e46ababe20cc9436c5be61c23867f",
}
STAGES=("production","diagnostic")


def check(ok,why):
    if not ok:
        raise ValueError(why)


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def pin(path,expected):
    check(path.is_file() and sha(path)==expected,f"missing or different pinned file: {path.name}")
    return path


def load(path,label):
    spec=importlib.util.spec_from_file_location(label,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inputs(args):
    g63=args.receiver.resolve()
    prior=args.g44.resolve()
    pin(g63/"launcher/verify/relay_native_driver.gd",DRIVER_SHA)
    pin(g63/"launcher/launch_relay.py",G63_RUNNER)
    candidate=json.loads(pin(g63/"launcher/source_manifest.json",G63).read_bytes())
    baseline=json.loads(pin(prior/"launcher/source_manifest.json",G44).read_bytes())
    proof=json.loads(pin(g63/"G63-compatibility-compact.json",G63_PROOF).read_bytes())
    check(candidate["task"]=="G63" and baseline["task"]=="G44" and candidate["default_scene"]==baseline["default_scene"]==MAIN and
          candidate["baseline_manifest_sha256"]==G44 and candidate["engine_test"]==baseline["engine_test"]=="Godot "+ENGINE and
          candidate["transport"]==baseline["transport"] and candidate["diagnostics"]==baseline["diagnostics"],
          "unexpected application/map/engine/transport or ordinary-input driver change")
    b={f["path"]:f["sha256"] for f in baseline["files"]}
    c={f["path"]:f["sha256"] for f in candidate["files"]}
    check(len(b)==len(baseline["files"])==18 and len(c)==len(candidate["files"])==19 and set(b)<=set(c) and
          {p:c[p] for p in set(c)-set(b)}==ADDED and {p:c[p] for p in b if c[p]!=b[p]}==MODIFIED,
          "G63 must have 16 byte-identical G44 inputs, two edits, one addition, and no removals")
    check(not any(p.startswith("verify/") or p in {"override.cfg","export_presets.cfg"} for p in c),
          "test material in normal source manifest")
    for p,h in b.items():pin(prior/"game"/p,h)
    for p,h in c.items():pin(g63/"game"/p,h)
    check(proof["G63_source_manifest_sha256"]==G63 and proof["base_G44_manifest_sha256"]==G44 and
          proof["normal_stage_contains_exact_19_manifest_files_and_no_driver"] and
          all(v["exit_codes"]==[0,0,0] and len(v["rounds"])==2 for v in proof["two_live_rounds_in_each_ready_order"].values()) and
          proof["native_mismatch_wave"]["exit_codes"]==[0,0,0,0] and
          proof["native_mismatch_wave"]["summary"]["no_pending_profile_left"],"exact source producer proof is incomplete")
    g46=load(pin(args.g46/"export_g44_linux.py",G46_WRAPPER),"g68_pinned_previous_linux_helpers")
    low=g46.common_tools(args)
    observation=load(pin(g63/"verify_g63.py",G63_ORACLE),"g68_pinned_g63_normal_client_oracle")
    runner,verified=observation.reviewed_tools()
    check(candidate==verified,"runtime verification and package staging source lists differ")
    return runner, candidate, observation, low, c


def inventory(args, low):
    check(platform.system()=="Linux" and platform.machine()=="x86_64", "G68 addresses only Linux x86_64")
    godot=pin(Path(args.godot).resolve(strict=True),EDITOR)
    check(low.elf_linux_x86_64(godot) and os.access(godot,os.X_OK), "editor file is not the known executable shape")
    check((args.g32/"templates/version.txt").read_text().strip()=="4.8.stable","wrong template inventory version")
    prior=json.loads(pin(args.g32/"G11-positive.json",G32_G11).read_bytes())
    check(prior["editor_executable_sha256"]==EDITOR and prior["engine_version"]==ENGINE and
          prior["preflight_passed"],"prior matching minimal native run is not verified")
    pair={};binary_record={}
    for mode,(name,size,key) in TEMPLATES.items():
        path=pin(args.g32/"templates"/name,key).resolve(strict=True)
        saved=prior["template_inventory"]["linux_x86_64"][mode]
        boot=prior["standalone"][mode]
        check(path.stat().st_size==size and low.elf_linux_x86_64(path) and os.access(path,os.X_OK) and
              (saved["filename"],saved["bytes"],saved["sha256"])==(name,size,key) and
              boot["booted"] and boot["launch_exit"]==0 and boot["boot"]["commit"]==ENGINE_COMMIT and
              boot["boot"]["template"] and not boot["boot"]["editor"] and boot["boot"]["release"]==(mode=="release") and
              boot["boot"]["debug"]==(mode=="debug"),"official template identity is not the pinned G32 pair")
        pair[mode]=path
        binary_record[mode]={"name":name,"bytes":size,"sha256":key,"ELF_linux_x86_64":True,
                             "not_executed_in_preflight":True}
    check(pair["release"]!=pair["debug"],"duplicate template path")
    baseline_root=args.g46/"approved-g44-linux"
    old_pck={name:{"sha256":key,"bytes":pin(baseline_root/name,key).stat().st_size} for name,key in OLD_PCKS.items()}
    old_elf={f"{name.removesuffix('.pck')}":{"sha256":TEMPLATES["release"][2],
          "bytes":pin(baseline_root/name.removesuffix(".pck"),TEMPLATES["release"][2]).stat().st_size} for name in OLD_PCKS}
    return pair, {"engine_editor_sha256":EDITOR,"templates":binary_record,"prior_G11_minimal_verified_report":G32_G11,
            "unchanged_prior_G46_PCK_inventory":old_pck,"unchanged_prior_G46_ELF_inventory":old_elf,
            "all_inventory_static":True}


def hash_tree(root):
    return {p.relative_to(root).as_posix():sha(p) for p in root.rglob("*") if p.is_file()}


def scope_presets(text,pair):
    data=configparser.ConfigParser(interpolation=None)
    data.read_string(text)
    check(json.loads(data["preset.0"]["exclude_filter"])=="verify/*,override.cfg,launcher/*,evidence/*" and
          json.loads(data["preset.1"]["exclude_filter"])=="override.cfg,launcher/*,evidence/*",
          "unsafe normal vs test exclusion")
    for idx in (0,1):
        p=data[f"preset.{idx}"];opt=data[f"preset.{idx}.options"]
        check(p["platform"]=='"Linux"' and p["encrypt_pck"]=="false" and p["encrypt_directory"]=="false" and
              opt["binary_format/embed_pck"]=="false" and opt["binary_format/architecture"]=='"x86_64"' and
              opt["ssh_remote_deploy/enabled"]=="false" and p["dedicated_server"]=="false",
              "preset changed scope or supported pack mode")
        for role in TEMPLATES:
            check(Path(json.loads(opt[f"custom_template/{role}"]))==pair[role],
                  "preset no longer refers exactly to verified private scratch binaries")
    check(data["preset.0"]["runnable"]=="true" and data["preset.1"]["runnable"]=="false",
          "diagnostic preset marked normal runnable")


def stage(args,dest,mode,runner,manifest,low,c,pair):
    check(mode in STAGES,"unknown staging scope")
    runner.stage(manifest,dest,project=args.receiver.resolve()/"game")
    original=hash_tree(dest)
    check(original==c and len(original)==19 and "[autoload]" not in (dest/"project.godot").read_text(),
          "stage not exact or normal already has a diagnostic")
    driver=None; autoload=None; changed={};removed=set();extra={}
    if mode=="diagnostic":
        driver=NORMAL_RUN;autoload="RelayNativeDriver";extra={driver:DRIVER_SHA}
    if driver:
        path=dest/driver;path.parent.mkdir()
        shutil.copyfile(args.receiver/"launcher"/driver,path)
        with (dest/"project.godot").open("a") as p:
            p.write(f'\n[autoload]\n{autoload}="*res://{driver}"\n')
        check(sha(path)==extra[driver] and (dest/"project.godot").read_text().count(autoload)==1,
              "diagnostic scope drift")
        changed["project.godot"]=sha(dest/"project.godot")
    presets=low.render_presets(pair)
    scope_presets(presets,pair)
    (dest/"export_presets.cfg").write_text(presets)
    extra["export_presets.cfg"]=sha(dest/"export_presets.cfg")
    actual=hash_tree(dest)
    expected={**{p:h for p,h in original.items() if p not in removed},**changed,**extra}
    check(actual==expected and ("verify" not in {d.name for d in dest.iterdir()} if mode=="production" else driver in actual) and
          "override.cfg" not in actual,"non-manifest file or unintended source change")
    expected_count=20 if mode=="production" else 21
    check(len(actual)==expected_count,"another file entered the export inputs")
    return {"input_files_sorted":sorted(actual),"file_count_including_preset":len(actual),
            "runtime_file_count_before_stage":len(original),
            "relative_to_pinned_receiver":{"added":{k:v for k,v in extra.items() if k!="export_presets.cfg"},"modified":changed,"removed":sorted(removed)},
            "preset":"Relay Linux x86_64" if mode=="production" else "Relay Linux x86_64 DIAGNOSTIC ONLY",
            "autoload":autoload,"not_run_or_exported":True}


def preflight(args):
    g,m,_oracle,low,c=inputs(args)
    pair,metadata=inventory(args,low)
    with tempfile.TemporaryDirectory(prefix="g68-linux-source-only-") as temp:
        phases={mode:stage(args,Path(temp)/mode,mode,g,m,low,c,pair) for mode in STAGES}
    production=phases["production"]
    check(production["relative_to_pinned_receiver"]=={"added":{},"modified":{},"removed":[]} and production["autoload"] is None,
          "driver-free normal isn't exactly the G63 runtime")
    return {"task":"G68","state":"SOURCE PREFLIGHT ONLY; runtime export and game launch not attempted",
            "base_source_manifest_sha256":G44,"exact_source_manifest_sha256":G63,
            "producer_source_proof_sha256":G63_PROOF,"added_runtime":ADDED,"modified_runtime":MODIFIED,
            "identical_runtime_file_count":16,"default_scene":MAIN,"default_map_scene":"res://"+MAP,
            "stages":phases, "inputs":metadata,
            "additional_pack_audit_source_sha256":sha(HERE/"audit_g63_pack.gd"),
            "pending":"Dot exact independent-source-review and G68 authorization; no build path in this preflight tool."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--receiver",type=Path,default=HERE.parent/"g63")
    p.add_argument("--g44",type=Path,default=WORKSPACE/"godot-player-live-seats")
    p.add_argument("--g46",type=Path,default=HERE.parent/"g46")
    p.add_argument("--g33",type=Path,default=HERE.parent/"g33")
    p.add_argument("--g32",type=Path,default=WORKSPACE/"godot-import/g32/.scratch-2c7P6M")
    p.add_argument("--godot",default=shutil.which("godot") or "godot")
    p.add_argument("--report",type=Path,required=True)
    cfg=p.parse_args()
    check(not cfg.report.exists(),"choose a new report; never replace prior evidence")
    result=preflight(cfg)
    with cfg.report.open("x") as file:
        json.dump(result,file,indent=2);file.write("\n")
    print(result["state"])


if __name__=="__main__":
    main()
