#!/usr/bin/env python3
"""Exact G44 source preparation and optional independently authorized Godot Linux package checks."""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import socket
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
G44="4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0"
G35="4b52935481f0c4940003588152e1b01cc5c7faeb3d2a5d8c25d70fff48814b73"
LAUNCHER="04ca01096707c922920fd248aff9d6e3446fce2bf3fb3d62b684727a33f382f4"
INPUT="2d79ec3e5ad979369e8aae81c28906534c38ae822cab22cd5d1d2c6b285dd391"
G33_PINNED={
    "export_relay_linux.py":"e0789f4ab27c23b02c17e2a5a86621171be272ba03334834413fdb9b3f006d00",
    "terminal_capture.py":"23b80b304d5d411e8698371092ea5fd3a5e67f59f9d4e7f6c6c00cb1ae647e4f",
    "play_packaged.py":"b998502d56a54b266aa84d8e1bdbbb90733810f8377f41da0192e298adeaa9c8",
    "preset/export_presets.cfg.in":"9935c02d1ec410db4fadec95724c23742d7676a8a3d11ae63d1b43956a7e56ac",
}
REVIEW={
    "live":"1f5ade01b2ca5dbffd2a14fc5f721ec661cd02739c209f67801e6073da10c8ab",
    "controls":"60243242b691282f22e995b2c8c4aca8c70371127558b097f7958d095802b4ab",
}
NEW={
    "lobby/admission_ledger.gd":"24021458144ff07423349c6819b4d225f333b6fd9478c5d146b898a163bea1ba",
    "authority_prep/relay_seat_handoff.gd":"fcc98a24a3a0d9d6465d067f6e8f36cf6d4531cf5cb67384eecda04116718397",
}
CHANGED={
    "authority_prep/relay_round_link.gd":"b60275140f6eed56eb46c861fd08ac5e16b958eb097ad7d4adf00113594aca36",
    "receiving/relay_game.gd":"d53fd14a95040a3d3acb4db13911506b6170e7063e9a6ec2999bc08afdf1e830",
}
ENGINE="4.8.stable.official.6b1d9928d"
MAIN="res://receiving/relay_game.tscn"
HOST="127.0.0.1"


def require(ok,label):
    if not ok:raise ValueError(label)


def digest(path):
    with Path(path).open("rb") as stream:return hashlib.file_digest(stream,"sha256").hexdigest()


def pinned_file(path,sha):
    require(path.is_file() and digest(path)==sha,f"missing or changed reviewed file: {path.name}")
    return path


def load_script(label,path):
    spec=importlib.util.spec_from_file_location(label,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source_inputs(cfg):
    receiver=cfg.receiver.resolve();old=cfg.baseline.resolve()
    g33=cfg.g33.resolve()
    for name,key in G33_PINNED.items():pinned_file(g33/name,key)
    current=pinned_file(receiver/"launcher/source_manifest.json",G44)
    earlier=pinned_file(old/"launcher/source_manifest.json",G35)
    run_script=pinned_file(receiver/"launcher/launch_relay.py",LAUNCHER)
    driver=pinned_file(receiver/"launcher/verify/relay_native_driver.gd",INPUT)
    l44=json.loads(current.read_text());l35=json.loads(earlier.read_text())
    require(l44["task"]=="G44" and l44["baseline_manifest_sha256"]==G35 and l44["default_scene"]==l35["default_scene"]==MAIN and
            l44["engine_test"]==l35["engine_test"]==("Godot "+ENGINE) and l44["transport"]==l35["transport"],"map, engine, base, or transport changed")
    require(l44["diagnostics"]==l35["diagnostics"] and l44["diagnostics"]["sha256"]==INPUT,"G44 changed diagnostic overlay identity")
    cand={x["path"]:x["sha256"] for x in l44["files"]}
    base={x["path"]:x["sha256"] for x in l35["files"]}
    require(len(base)==16 and len(cand)==18 and len(l44["files"])==18,"expected exact 16/18 locked source entries")
    require(not set(base)-set(cand),"removed baseline source")
    require({p:cand[p] for p in set(cand)-set(base)}==NEW and
            {p:cand[p] for p in base if cand[p]!=base[p]}==CHANGED,"unexpected source list delta")
    for p,h in base.items():pinned_file(old/"game"/p,h)
    for p,h in cand.items():pinned_file(receiver/"game"/p,h)
    helper=load_script("g44_exact_source_runner",run_script)
    require(helper.load_manifest()==l44,"launcher disagreed with exact source list")
    return helper,l44,driver,diff_summary(base,cand)


def diff_summary(base,candidate):
    return {"baseline_hash":G35,"candidate_hash":G44,"baseline_count":len(base),"candidate_count":len(candidate),
            "added":NEW,"modified":CHANGED,"removed":[],
            "byte_identical_runtime_files":sorted(p for p in base if candidate.get(p)==base[p]),
            "native_input_driver_unchanged":INPUT,"source_runner":LAUNCHER}


def common_tools(cfg):
    root=cfg.g33.resolve()
    for name,dig in G33_PINNED.items():pinned_file(root/name,dig)
    # Reuse verified low-level Godot exporter, native PCK mounting/runner and
    # console readback. Do not monkeypatch or call G33's old 16-file build guard.
    previous=sys.path.copy()
    try:
        sys.path.insert(0,str(root))
        return load_script("g33_exact_pack_primitives",root/"export_relay_linux.py")
    finally:
        sys.path[:]=previous


def stage_exact(cfg,dst,h,m,driver,tools=None,pair=None,diagnostic=False):
    h.stage(m,dst,project=cfg.receiver.resolve()/"game")
    source_cfg=dst/"project.godot"
    file_names=sorted(str(x.relative_to(dst)) for x in dst.rglob("*") if x.is_file())
    require(file_names==sorted(x["path"] for x in m["files"]) and len(file_names)==18,
            "normal stage contains non-manifest material")
    require("[autoload]" not in source_cfg.read_text() and not (dst/"override.cfg").exists(),
            "normal stage has a test autoload")
    if diagnostic:
        q=dst/"verify/relay_native_driver.gd";q.parent.mkdir()
        shutil.copyfile(driver,q)
        require(digest(q)==INPUT,"diagnostic driver drifted")
        with source_cfg.open("a") as f:f.write('\n[autoload]\nRelayNativeDriver="*res://verify/relay_native_driver.gd"\n')
    if tools is not None:
        (dst/"export_presets.cfg").write_text(tools.render_presets(pair))
    return sorted(str(x.relative_to(dst)) for x in dst.rglob("*") if x.is_file())


def review_guard(cfg,receipt):
    require(receipt.get("g46_explicitly_authorized_after_g45") is True and receipt.get("approved_receiver_manifest_sha256")==G44 and
            receipt.get("source_review_sha256")==REVIEW,"blocked: missing exact G44 post-G45 export authorization")
    require(cfg.review_live is not None and cfg.review_controls is not None,"blocked: independent proof paths missing")
    live=json.loads(pinned_file(cfg.review_live,REVIEW["live"]).read_text())
    controls=json.loads(pinned_file(cfg.review_controls,REVIEW["controls"]).read_text())
    require(live["manifest"]==G44 and live["production_delta"]["candidate_count"]==18 and
            live["lower_ready"]["teams_by_sorted_identity"]==[1,2] and live["higher_ready"]["teams_by_sorted_identity"]==[2,1] and
            all(k["lobby_teardown"] and k["actual_ready_guard_both_rounds"] and len(k["full_rounds"])==2
                for k in (live["lower_ready"],live["higher_ready"])),"independent source inversion evidence incomplete")
    require(controls["collision_control"]["both_clients_zero_score_and_no_reset"] and controls["intermission"]["no_round_two_after_ordinary_leave"],
            "independent G45 controls were not verified")


def preflight(cfg,h,m,driver,diff):
    # No Godot process in preflight, no engine/template executed, no package written.
    tools=common_tools(cfg)
    with tempfile.TemporaryDirectory(prefix="g46-source-preflight-") as name:
        temp=Path(name)
        a=stage_exact(cfg,temp/"normal-source",h,m,driver,tools)
        b=stage_exact(cfg,temp/"diagnostic-sources",h,m,driver,tools,diagnostic=True)
        source_a=(temp/"normal-source/project.godot").read_text()
        source_b=(temp/"diagnostic-sources/project.godot").read_text()
        require(len(a)==19 and len(b)==20 and set(b)-set(a)=={"verify/relay_native_driver.gd"} and
                source_b.startswith(source_a) and source_b.count("RelayNativeDriver")==1,
                "production and diagnostic scopes not isolated")
        require("verify/*,override.cfg,launcher/*,evidence/*" in (temp/"normal-source/export_presets.cfg").read_text(),
                "staging lost the existing production exclusions")
        return {"task":"G46","state":"clean source-only preflight; no executable launched or package built",
                "scope":diff,"production_files":a,"test_only_files":b,"runtime_export_attempted":False,
                "same_pinned_game_except_diagnostic_autoload":True}


def native_processes(g,tools,exe,pack,tmp,order=None):
    """Every role uses the real official release program + adjacent PCK. Private stdout terminal."""
    require(pack==exe.with_suffix(".pck"),"official release expects adjacent matching-basename PCK")
    env_group=tools.isolated_env(tmp,"package-runtime-env")
    all_checked=tmp/"all-socket-bindings-checked"
    test_flags={i:tmp/f"verified_ready_{i}" for i in (1,2)}
    env_group["RELAY_READY_FLAG"]=str(all_checked)
    diagnostic=order is not None
    ps=[];readers=[];logs=[];boots=[];commands=[]
    with contextlib.ExitStack() as scope:
        sock=[scope.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for _ in range(3)]
        for s in sock:s.bind((HOST,0))
        ports=[s.getsockname()[1] for s in sock]
        try:
            for i,role in enumerate(("authority","client","client")):
                sock[i].close()
                log=tmp/f"role-{i}.log";logs.append(log)
                argv=[str(exe),"--headless","--",f"--role={role}",f"--port={ports[0]}"]
                env=dict(env_group)
                if i:
                    argv.append(f"--bind-port={ports[i]}")
                    if diagnostic:
                        env["RELAY_READY_FLAG"]=str(test_flags[i])
                        env["RELAY_QA_COMMAND"]=str(tmp/f"command{i}.json")
                proc,stream=tools.launch_with_log(argv,log,cwd=exe.parent,env=env)
                ps.append(proc);readers.append(stream);commands.append([Path(argv[0]).name,*argv[1:]])
                found=g.wait_for(ps,logs,lambda r:g.many(r[i],"ready" if i==0 else "connected"),f"exact native packaged role {i} bound")
                binds=g.kernel_udp(proc.pid)
                require(binds==[[HOST,ports[i]]] and f"Godot Engine v{ENGINE}" in log.read_text(errors="replace"),
                        "unexpected live package version or actual bind")
                boots.append({"role":role,"pid":proc.pid,"native_peer_id":found[0]["id"],"actual_udp_bindings":binds})
            controlled=None
            if diagnostic:
                positions=sorted((1,2),key=lambda i:boots[i]["native_peer_id"],reverse=order=="higher-first")
                first,second=positions
                test_flags[first].touch()
                pre=g.wait_for(ps,logs,lambda rows:g.many(rows[0],"lobby_admitted"),"first actual native Ready admission")
                host=g.events(logs[0])
                require(len(pre)==1 and pre[0]["id"]==boots[first]["native_peer_id"] and pre[0]["team"]==1 and not g.many(host,"spawn"),
                        "test gate did not prove expected ordinary lone Ready with no actor")
                controlled={"requested_order":order,"first_peer_id":boots[first]["native_peer_id"],
                            "second_peer_id":boots[second]["native_peer_id"],"first_peer_alone_at_grant_no_actor":True}
                test_flags[second].touch()
                outcome=g.verification(ps,logs,tmp)
                for t in readers:t.join(2)
                require(outcome["accepted_ready_order"]==[controlled["first_peer_id"],controlled["second_peer_id"]] and
                        outcome["teams_by_sorted_slot"]==([1,2] if order=="lower-first" else [2,1]) and
                        all(p.returncode==0 for p in ps),"exact compiled ready ordering/netplay receipts failed")
            else:
                all_checked.touch()
                g.wait_for(ps,logs,lambda rows:all(g.many(r,"view_bound") and g.many(r,"client_poses") for r in rows[1:]),
                           "normal package active roster and camera")
                a,*clients=[g.events(l) for l in logs];admitted=g.many(a,"lobby_admitted")
                expect={e["id"]:e["team"] for e in admitted}
                require(len(expect)==2 and [e["team"] for e in admitted]==[1,2] and
                        len(g.many(a,"spawn"))==2 and all(e["team"]==expect[e["id"]] and
                          g.close_vec(e["pose"],[.6 if e["team"]==1 else -.6,0,9]) for e in g.many(a,"spawn")) and
                        not g.many(a,"award"),"normal release did not boot correct admitted team-to-spawn readback")
                for c in clients:
                    who=g.single(c,"connected")["id"];bound=g.single(c,"view_bound")
                    require(bound["local_id"]==who and bound["local_team"]==expect[who] and bound["remote_team"]==expect[bound["remote_id"]] and
                            all(x["camera_matches_root"] for x in g.many(c,"client_poses")),"normal release client seat/owner readback")
                outcome={"native_two_clients_joined_default":True,"teams_to_actual_authored_side":True,"cameras_owned":True,
                         "admitted_native_teams":expect,"no_test_autoload":True,"shutdown":"controlled stop of idle bootstrap, not gameplay completion"}
            rows=[g.events(l) for l in logs]
            require(all(g.single(r,"bound")["main"]==g.single(r,"bound")["configured_main"]==MAIN for r in rows),"packaged app did not enter configured default")
            require(not any("ERROR:" in log.read_text(errors="replace") for log in logs),"native engine emitted errors")
            if not diagnostic:
                require(not any("G25QA " in log.read_text(errors="replace") for log in logs),"driver executed in normal release")
            return {"executed_real_linux_program_and_adjacent_pack_not_source":True,"commands":commands,"native_processes":boots,
                    "diagnostic_ready_fence":controlled,"results":outcome,"raw_events":rows,
                    "test_native_inputs":[g.diagnostic(l) for l in logs[1:]] if diagnostic else None,
                    "clean_app_exit_codes":[p.returncode for p in ps] if diagnostic else None}
        finally:
            for p in ps:
                if p.poll() is None:p.terminate()
            for p in ps:
                try:p.wait(timeout=3)
                except subprocess.TimeoutExpired:p.kill();p.wait()
            for reader in readers:reader.join(2)


def build(cfg,h,m,driver,diff):
    require(cfg.receipt is not None and cfg.receipt.is_file(),"blocked: exact G44-specific receipt absent")
    new_approval=json.loads(cfg.receipt.read_text())
    review_guard(cfg,new_approval)
    tools=common_tools(cfg)
    receipt,pair=tools.read_receipt(cfg.receipt)
    require(platform.system()=="Linux" and platform.machine()=="x86_64","G46 only verified Linux x86_64")
    require(cfg.output is not None and not cfg.output.exists(),"choose a new output directory, never overwrite prior packages")
    editor=Path(cfg.godot).resolve(strict=True);pinned_file(editor,tools.EDITOR_SHA)
    result={"task":"G46","exact_sources":diff,"verified_g45_review_sha256":REVIEW,"engine":ENGINE,
            "editor_sha256":tools.EDITOR_SHA,"verified_g32_template_sha256":{k:digest(v) for k,v in pair.items()},
            "runtime_exports":{},"limits":["Headless and loopback only. Engine ownership/HUD events are not visual captures or human play.",
                    "Full two-round scripted runs use the diagnostic release package only, not the normal package.",
                    "Blocked route and departure retained independent G45 source evidence, not replayed in this export task.",
                    "No 20-player match, performance, public host or formal planner approvals."]}
    with tempfile.TemporaryDirectory(prefix="g46-exact-g44-export-") as b:
        tmp=Path(b);env=tools.isolated_env(tmp,"godot-editor")
        tools.version_of(editor,env)
        for member in pair.values():tools.version_of(member,env)
        audit=tmp/"own-pack-audit";audit.mkdir()
        (audit/"project.godot").write_text('config_version=5\n\n[application]\nconfig/name="G46 audited first-party export"\n')
        shutil.copyfile(HERE/"audit_g44_pack.gd",audit/"audit_own_pack.gd")
        files={}
        for mode in ("production","diagnostic"):
            staged=tmp/f"{mode}-source"
            stage_exact(cfg,staged,h,m,driver,tools,pair=pair,diagnostic=mode=="diagnostic")
            exe,pck,editor_log=tools.export_now(editor,staged,tmp/f"{mode}-outputs",mode,env)
            require(digest(exe)==receipt["templates"]["release"]["sha256"],"official nonembedded release ELF bytes differed")
            index=tools.audit_own_pack(editor,audit,pck,mode,env)
            require(index["admission_ledger_present"] and index["slot_handoff_present"],"packaged authority admission dependencies missing")
            arms=(None,) if mode=="production" else ("lower-first","higher-first")
            runs=[]
            for i,order in enumerate(arms):
                subject=tmp/f"{mode}-verify-{i}";subject.mkdir()
                runs.append(native_processes(h,tools,exe,pck,subject,order))
            result["runtime_exports"][mode]={"packaged_inventory":index,"editor_export_log":editor_log,"runs":runs,
                  "artifacts":[{"name":f.name,"bytes":f.stat().st_size,"sha256":digest(f)} for f in (exe,pck)]}
            files[mode]=(exe,pck)
        result["wrong_production_target_negative"]=tools.audit_own_pack(editor,audit,files["diagnostic"][1],"production",env,negative=True)
        cfg.output.mkdir(parents=True,exist_ok=False)
        for mode,arts in files.items():
            out=cfg.output/("production" if mode=="production" else "diagnostic-test-only")
            out.mkdir()
            for f in arts:shutil.copy2(f,out/f.name)
        for n in ("play_packaged.py","terminal_capture.py"):
            shutil.copy2(cfg.g33.resolve()/n,cfg.output/n)
        (cfg.output/"G46-native-packaged-readback.json").write_text(json.dumps(result,indent=2)+"\n")
        return {"task":"G46","receiver":G44,"normal":result["runtime_exports"]["production"]["runs"][0]["results"],
                "normal_audit":result["runtime_exports"]["production"]["packaged_inventory"],
                "diagnostic_arms":[r["results"] for r in result["runtime_exports"]["diagnostic"]["runs"]],
                "evidence_sha256":digest(cfg.output/"G46-native-packaged-readback.json")}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    run=p.add_mutually_exclusive_group(required=True)
    run.add_argument("--preflight",action="store_true")
    run.add_argument("--build",action="store_true")
    p.add_argument("--receiver",type=Path,default=Path("godot-player-live-seats"))
    p.add_argument("--baseline",type=Path,default=Path("godot-player-hud"))
    p.add_argument("--g33",type=Path,default=HERE.parent/"g33")
    p.add_argument("--godot",default=shutil.which("godot") or "godot")
    p.add_argument("--receipt",type=Path)
    p.add_argument("--review-live",type=Path)
    p.add_argument("--review-controls",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--report",type=Path)
    opts=p.parse_args()
    if opts.report and opts.report.exists():p.error("use a new report")
    try:
        h,m,driver,diff=source_inputs(opts)
        content=preflight(opts,h,m,driver,diff) if opts.preflight else build(opts,h,m,driver,diff)
    except (ValueError,RuntimeError,OSError,subprocess.SubprocessError) as e:
        p.exit(2,f"{e}\n")
    text=json.dumps(content,indent=2)+"\n"
    if opts.report:opts.report.write_text(text)
    else:print(text,end="")
