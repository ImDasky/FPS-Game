#!/usr/bin/env python3
"""Run independently staged bytes of the already approved G35 Linux export, never re-export/install/publish."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
PIN="4b52935481f0c4940003588152e1b01cc5c7faeb3d2a5d8c25d70fff48814b73"
ENGINE="4.8.stable.official.6b1d9928d"
EDITOR="282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a"
ELF="b82e14a8372e07ac58abf333459175bbe2c156e2c66258390dcc7adb4900a535"
PACKS={"production":("production","relay-linux","d2ec4cea27b60184324363c4a239c7f3c3c00dc0a047d67bf8fd6ad404375ad8",85604),
       "diagnostic":("diagnostic-test-only","relay-diagnostic-linux","6aec40124d706a1cae7a2f39735b62de6275415b436bec93584060dc29442cdd",89704)}
def require(x,b):
    if not x:raise ValueError(b)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    return m
def check_artifact(exe,pck,mode):
    _,_,data,n=PACKS[mode]
    h=exe.read_bytes()[:20]
    require(h[:6]==b"\x7fELF\x02\x01" and (int.from_bytes(h[18:20],"little")==62) and os.access(exe,os.X_OK),"not approved runnable Linux x86-64 ELF")
    require(exe.stat().st_size==75_827_976 and sha(exe)==ELF and pck.stat().st_size==n and sha(pck)==data,"export bytes differ")
    return {exe.name:{"sha256":ELF,"bytes":exe.stat().st_size},pck.name:{"sha256":data,"bytes":n}}
def run(a,t):
    bundle=a.approved_bundle.resolve();ex_source=a.export_tools.resolve()
    require(sha(a.receiver/"launcher/source_manifest.json")==PIN,"wrong current receiver")
    editor=Path(a.godot).resolve()
    require(sha(editor)==EDITOR,"wrong native inspector editor")
    parent=load("g33",ex_source/"export_relay_linux.py")
    go, manifest, _=parent.load_g29(a.receiver)
    expected={i["path"]:i["sha256"] for i in manifest["files"]}
    require(len(expected)==16 and all(sha(a.receiver/"game"/k)==v for k,v in expected.items()),"current G35 source differs")
    source_report=bundle/"G33-packaged-evidence.json"
    refs=json.loads(source_report.read_text())
    require(refs["receiver_manifest_sha256"]==PIN and refs["engine"]==ENGINE and refs["template_sha256"]["release"]==ELF,"not the approved G35 evidence provenance")
    read_project=t/"audit";read_project.mkdir()
    (read_project/"project.godot").write_text("config_version=5\n[application]\nconfig/name=\"Read-only own export audit\"\n")
    shutil.copyfile(ex_source/"audit_own_pack.gd",read_project/"audit_own_pack.gd")
    bootdir=t/"boot";bootdir.mkdir()
    env=parent.isolated_env(bootdir,"xdg")
    verified={};specimens={}
    for mode,(dest,name,_,_) in PACKS.items():
        src=bundle/dest
        spec=t/dest
        spec.mkdir()
        exe=spec/name
        pck=exe.with_suffix(".pck")
        artifacts=check_artifact(src/name,(src/name).with_suffix(".pck"),mode)
        require(artifacts=={r["name"]:{"bytes":r["bytes"],"sha256":r["sha256"]} for r in refs["packs"][mode]["native_packaged_processes"]["artifacts"]},"producer proof not for this exact artifact pair")
        shutil.copy2(src/name,exe);shutil.copy2((src/name).with_suffix(".pck"),pck)
        require(set(x.name for x in spec.iterdir())=={exe.name,pck.name} and check_artifact(exe,pck,mode)==artifacts,"private clean byte copy failed")
        specimens[mode]=(exe,pck,artifacts)
    # Treat production as an independently copied ELF/PCK; demonstrate that the same executable cannot
    # find game resources when the adjacent pack is removed. It is isolated and no server flags are passed.
    noadj=t/"missing-adjacent-pack";noadj.mkdir()
    raw=noadj/"bare-release-template"
    shutil.copy2(specimens["production"][0],raw)
    denial=subprocess.run([str(raw),"--headless","--quit-after","2"],cwd=noadj,env=env,text=True,capture_output=True,timeout=15)
    err=(denial.stdout+"\n"+denial.stderr).strip()
    require(denial.returncode!=0 and "G25 " not in err and re.search(r"(?i)(couldn.t load project|could not load|pack|project.godot)",err),"lack of sidecar failed to distinguish game from engine")
    orig_net=go.kernel_udp
    for mode,(exe,pck,digests) in specimens.items():
        seen=[]
        native=parent.audit_own_pack(editor,read_project,pck,mode,env)
        def owned(pid):
            bind=orig_net(pid)
            p=Path(f"/proc/{pid}")
            executable=Path(os.readlink(p/"exe")).resolve()
            require(executable==exe and Path(os.readlink(p/"cwd")).resolve()==exe.parent,"not actual staged release process")
            argv=(p/"cmdline").read_bytes().rstrip(b"\0").split(b"\0")
            normalized=[Path(argv[0].decode()).name,*[v.decode() for v in argv[1:]]]
            require(normalized[0]==exe.name and normalized[1:3]==["--headless","--"] and not any(v in normalized for v in ("--main-pack","--path","--script")),"not a sidecar-only release launch")
            refs_fd=[]
            for fd in (p/"fd").iterdir():
                try:fn=Path(fd.readlink())
                except FileNotFoundError:continue
                if fn.suffix==".pck":refs_fd.append(fn.resolve().name)
            seen.append({"pid":pid,"observed_proc_exe":executable.name,"observed_cmdline":normalized,"pack_fds_sampled":sorted(refs_fd),"cwd_only_exe_and_adjacent_pck":True})
            require(all(name==pck.name for name in refs_fd),"unexpected other pack")
            return bind
        go.kernel_udp=owned
        dest=t/(mode+"-runtime");dest.mkdir()
        runtime=parent.actual_pack_processes(go,exe,pck,dest,diagnostic=mode=="diagnostic")
        require(len(seen)==3 and check_artifact(exe,pck,mode)==digests,"lost normal pack/process bytes")
        verified[mode]={"native_inventory":native,"runtime":runtime,"process_identity":seen}
    neg=parent.audit_own_pack(editor,read_project,specimens["diagnostic"][1],"production",env,negative=True)
    require(neg["driver_present"] and neg["autoload_keys"]==["autoload/RelayNativeDriver"],"production inventory detector failed")
    return {"task":"G36","source_manifest_sha256":PIN,"g33_approved_evidence_sha256":sha(source_report),"release_elf_sha256":ELF,"engine":ENGINE,
            "run_type":"Independent staging and rerun of approved export bytes. No clean re-export or global template writes.",
            "cases":verified,"debug_pack_rejected_by_production_inventory":neg,
            "missing_sidecar_control":{"detected":True,"exit_status":denial.returncode,"message":err}}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--approved-bundle",type=Path,required=True);p.add_argument("--receiver",type=Path,required=True)
    p.add_argument("--export-tools",type=Path,required=True);p.add_argument("--report",type=Path,required=True);p.add_argument("--godot",default=shutil.which("godot") or "godot")
    a=p.parse_args()
    if a.report.exists():p.error("fresh report output required")
    sys.path.insert(0,str(a.export_tools.resolve()))
    with tempfile.TemporaryDirectory(prefix="g36-approved-replay-") as s:r=run(a,Path(s))
    a.report.parent.mkdir(parents=True,exist_ok=True)
    with a.report.open("x") as f:json.dump(r,f,indent=2,sort_keys=True);f.write("\n")
    print("G36 native inventory and replay complete")
