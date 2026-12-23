#!/usr/bin/env python3
"""Private, explicitly approved exact G63 normal and diagnostic Linux-x86_64 replay only."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import shutil
import tempfile

import preflight_g63_linux as prep

PREFLIGHT_CODE="7bcba498d57c2647037b017b4f076264406a65679ebdbad8495b034501cdc2e4"
PREFLIGHT_DATA="22c5a0a7320953c3d8282ecc518b626e64e0fa14b5248ec43a61809b9bb0bf35"
AUDIT_PIN="343f8bd2e7ef3e2a50b53c5e686de886b1ac68dbe3f3f8a7447c7d246211527a"
HERE=Path(__file__).resolve().parent
MAIN="res://receiving/relay_game.tscn"
MAP="res://scenes/relay_slice.tscn"
BUILD="relay-local-v1"


def normal_compatibility(arm, oracle):
    host,*clients=arm["raw_events"]
    boot=oracle.one(host,"ready")
    prep.check((boot["map"],boot["build"])==(MAP,BUILD), "normal executable booted a different map/build")
    peers=[]
    for client in clients:
        conn=oracle.one(client,"connected")
        id=conn["id"]
        decision=oracle.one(host,"compatibility_decided",id)
        receipt=oracle.one(host,"compatibility_receipt",id)
        shown=oracle.one(client,"compatibility_visible",id)
        round_open=oracle.one(client,"round_open")
        readied=oracle.one(client,"client_ready_sent",id)
        grant=oracle.one(host,"lobby_admitted",id)
        seat=oracle.one(host,"seat_ready",id)
        spawn=oracle.one(host,"spawn",id)
        camera=oracle.one(client,"view_bound")
        prep.check((conn["map"],conn["build"]) == (decision["map"],decision["build"]) == (MAP,BUILD)
             and decision["decision"] == receipt["decision"] == shown["decision"] ==
                 {"compatible":True,"reason":"compatible","message":"Build and map match."}
             and decision["actor_count"] == receipt["actor_count"] == seat["actor_count"] == 0,
             "normal game did not check/report a matching pair before a native body")
        prep.check(client.index(conn)<client.index(shown)<client.index(round_open)<client.index(readied)<client.index(camera) and
             host.index(decision)<host.index(receipt)<host.index(grant)<host.index(seat)<host.index(spawn) and
             grant["team"]==spawn["team"]==camera["local_team"] and camera["local_id"]==id and
             not oracle.list_events(client,"compatibility_closed"),
             "normal game didn't enforce compatibility first, then correct actor/owned camera")
        peers.append({"peer":id,"admitted_team":grant["team"],"actor_feet":spawn["pose"],
                      "first_host_compatibility_index":host.index(receipt),"host_admission_index":host.index(grant),
                      "camera_owns_matching_peer":True})
    prep.check(arm["results"]["native_two_clients_joined_default"] and arm["results"]["no_test_autoload"] and
         arm["clean_app_exit_codes"] is None and not oracle.list_events(host,"award"),
         "normal package is meant to prove two-client intake/assignment only")
    return {"real_package_matching_pair_accepted":True,"compatibility_before_ready_and_native_body":True,
         "uses_actual_map":MAP,"declared_build":BUILD,"native_seats":peers,
         "controlled_idle_bootstrap_stop":True,"not_full_playthrough":True}


def diagnostic_review(arm, oracle, order):
    # Map the audited package process rows to the frozen source evidence oracle;
    # manifest and driver are pinned by staging and native PCK inventory first.
    holder={
        "records":arm["raw_events"],
        "summary":arm["results"],
        "manifest_sha256":prep.G63,
        "test_driver_sha256":prep.DRIVER_SHA,
        "engine":oracle.one(arm["raw_events"][0],"bound")["engine"],
        "exit_codes":arm["clean_app_exit_codes"],
        "actual_binds":[{"pid":p["pid"],"bindings":p["actual_udp_bindings"]} for p in arm["native_processes"]],
    }
    return oracle.observe_positive(holder,order)


def archive_positive(cfg,runner,manifest,oracle,tools,c,pair,inventory):
    g46=prep.load(prep.pin(cfg.g46/"export_g44_linux.py",prep.G46_WRAPPER),"g68_readonly_existing_native_receiving_helper")
    editor=prep.pin(Path(cfg.godot).resolve(strict=True),prep.EDITOR)
    preflight=prep.pin(HERE/"evidence/G68-source-only-preflight.json",PREFLIGHT_DATA)
    baseline=json.loads(preflight.read_bytes())
    prep.check(baseline["exact_source_manifest_sha256"]==prep.G63 and
        set(baseline["stages"])=={"production","diagnostic"} and baseline["inputs"]==inventory and
        cfg.approved_manifest==prep.G63 and not cfg.output.exists(),
        "candidate scope authorization, read-only binary inventory or new output destination changed")
    result={"task":"G68","exact_g63_source_manifest_sha256":prep.G63,"prior_g44_source_manifest_sha256":prep.G44,
            "engine":prep.ENGINE,"editor_sha256":prep.EDITOR,"source_preflight_sha256":PREFLIGHT_DATA,
            "source_producer_proof_sha256":prep.G63_PROOF,"pack_auditor_sha256":AUDIT_PIN,
            "template_inventory":inventory["templates"],"runtime_exports":{},
            "limits":["Linux x86_64 native headless and IPv4 loopback; no GUI, screenshots, human playtest, public endpoint or 20-player match.",
              "Normal production package verifies two compatible players, their actual team/spawn/camera, then a controlled idle stop.",
              "Only the separate exact diagnostic package verifies both full rounds under both native Ready orders.",
              "Stale-build and wrong-map rejection were verified on exact G63 source. No mismatch variants were exported or exercised against packages.",
              "No publication, installer, default change, graph acceptance or remote writes. Prior G44 ELF/PCK are untouched."]}
    with tempfile.TemporaryDirectory(prefix="g68-exact-reviewed-native-export-") as space:
        tmp=Path(space)
        env=tools.isolated_env(tmp,"native-engine")
        tools.version_of(editor,env)
        for binpath in pair.values():tools.version_of(binpath,env)
        audit=tmp/"mount-check";audit.mkdir()
        (audit/"project.godot").write_text('config_version=5\n\n[application]\nconfig/name="G68 exact own Godot package audit"\n')
        shutil.copyfile(prep.pin(HERE/"audit_g63_pack.gd",AUDIT_PIN),audit/"audit_own_pack.gd")
        products={}
        for mode in ("production","diagnostic"):
            staged=tmp/f"{mode}-input"
            meta=prep.stage(cfg,staged,mode,runner,manifest,tools,c,pair)
            prep.check(meta==baseline["stages"][mode],"actual export inputs no longer match the static stage")
            exe,pck,summary=tools.export_now(editor,staged,tmp/f"{mode}-output",mode,env)
            release=prep.TEMPLATES["release"][2]
            prep.check(prep.sha(exe)==release and exe.stat().st_size==prep.TEMPLATES["release"][1] and
                pck==exe.with_suffix(".pck"), "not the exact scoped release ELF or adjacent PCK")
            readback=tools.audit_own_pack(editor,audit,pck,mode,env)
            prep.check(readback["compatibility_profile_present"] and readback["original_map_present"] and
                not readback["variant_map_present"] and not readback["compatibility_readback_present"] and
                readback["autoload_keys"]==(["autoload/RelayNativeDriver"] if mode=="diagnostic" else []),
                "unexpected native package config or compatibility/runtime dependencies")
            shutil.rmtree(staged)
            arms={}
            for order in ([None] if mode=="production" else ["lower-first","higher-first"]):
                label=order or "matching-driver-free-intake"
                run=tmp/f"{mode}-{label}";run.mkdir()
                arm=g46.native_processes(runner,tools,exe,pck,run,order)
                prep.check(arm["executed_real_linux_program_and_adjacent_pack_not_source"] and
                    all(len(p["actual_udp_bindings"])==1 and p["actual_udp_bindings"][0][0]=="127.0.0.1"
                        for p in arm["native_processes"]),
                    "role didn't run actual ELF/PCK on just localhost")
                arms[label]={"package_compatibility":diagnostic_review(arm,oracle,order) if order else normal_compatibility(arm,oracle),
                             "native":arm}
            products[mode]=(exe,pck)
            result["runtime_exports"][mode]={"native_pack_audit":readback,"export_log":summary,"arms":arms,
                "artifacts":[{"name":f.name,"bytes":f.stat().st_size,"sha256":prep.sha(f)} for f in (exe,pck)]}
        result["packaged_scope_negative_no_extra_export"]=tools.audit_own_pack(editor,audit,products["diagnostic"][1],"production",env,negative=True)
        _unused,after=prep.inventory(cfg,tools)
        prep.check(inventory==after,"approved local engine bytes or prior G44 artifact inventory changed")
        result["prior_G46_packages_reverified"]=after["unchanged_prior_G46_PCK_inventory"]
        cfg.output.mkdir(parents=True,exist_ok=False)
        for mode,files in products.items():
            folder=cfg.output/("production" if mode=="production" else "diagnostic-test-only")
            folder.mkdir()
            for source in files:shutil.copy2(source,folder/source.name)
        raw=cfg.output/"G68-native-packaged-readback.json"
        raw.write_text(json.dumps(result,indent=2)+"\n")
        return {"raw_evidence_sha256":prep.sha(raw),"artifacts":{mode:rows["artifacts"] for mode,rows in result["runtime_exports"].items()},
                "audited_normal_and_diagnostic":True,"diagnostic_as_normal_rejected":True,"no_mismatch_variant_exports":True,
                "production_verified":result["runtime_exports"]["production"]["arms"]["matching-driver-free-intake"]["package_compatibility"],
                "diagnostic_verified":{label:arm["package_compatibility"] for label,arm in result["runtime_exports"]["diagnostic"]["arms"].items()}}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--approved-manifest",required=True)
    p.add_argument("--receiver",type=Path,default=HERE.parent/"g63")
    p.add_argument("--g44",type=Path,default=prep.WORKSPACE/"godot-player-live-seats")
    p.add_argument("--g46",type=Path,default=HERE.parent/"g46")
    p.add_argument("--g33",type=Path,default=HERE.parent/"g33")
    p.add_argument("--g32",type=Path,default=prep.WORKSPACE/"godot-import/g32/.scratch-2c7P6M")
    p.add_argument("--godot",default=shutil.which("godot") or "godot")
    p.add_argument("--output",type=Path,required=True)
    cfg=p.parse_args()
    prep.check(cfg.approved_manifest==prep.G63,"not authorized for a different exact source pin")
    prep.check(cfg.output.resolve().parent==HERE and not cfg.output.exists(),"only a new isolated G68 output is permitted")
    prep.pin(HERE/"preflight_g63_linux.py",PREFLIGHT_CODE)
    prep.pin(HERE/"audit_g63_pack.gd",AUDIT_PIN)
    g,m,oracle,low,c=prep.inputs(cfg)
    pair,inventory=prep.inventory(cfg,low)
    summary=archive_positive(cfg,g,m,oracle,low,c,pair,inventory)
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    main()
