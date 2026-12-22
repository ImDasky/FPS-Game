#!/usr/bin/env python3
"""Run native Godot headless importer and separate deterministic readback in a disposable project."""
import argparse, hashlib, json, os, pathlib as P, shutil, subprocess, sys, tempfile

here=P.Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument("bench",type=P.Path);p.add_argument("report",type=P.Path);p.add_argument("--godot",default="godot")
a=p.parse_args()
if a.report.exists(): p.error("refusing to overwrite an existing report")
with tempfile.TemporaryDirectory(prefix="fps-g02-") as d:
    root=P.Path(d); proj=root/"project"; cache=root/"cache"
    env=dict(os.environ,XDG_CACHE_HOME=str(cache),XDG_CONFIG_HOME=str(root/"cfg"),XDG_DATA_HOME=str(root/"data"),GODOT_SILENCE_ROOT_WARNING="1",LC_ALL="C")
    cache.mkdir()
    subprocess.run([sys.executable,str(here/"prepare.py"),str(a.bench),str(proj)],check=True,env=env)
    shutil.copy2(here/"readback.gd",proj/"readback.gd")
    def native(args, timeout=100):
        r=subprocess.run([a.godot,"--headless","--path",str(proj),*args],capture_output=True,text=True,env=env,timeout=timeout)
        if r.returncode!=0 or "SCRIPT ERROR" in r.stderr or "ERROR:" in r.stderr:
            raise SystemExit(f"Godot failed {r.returncode}\n{r.stdout}\n{r.stderr}")
        return r.stdout
    native(["--editor","--import"])
    def probe():
        s=native(["--script","res://readback.gd"])
        return json.loads([l.partition("=")[2] for l in s.splitlines() if l.startswith("G02_RESULT=")].pop())
    r=probe(); again=probe()
    if not r["passed"] or r!=again: raise SystemExit("readback changed across reopen")
    r["two_fresh_readbacks_identical"]=True
    r["source_obj_sha256"]={k:hashlib.sha256((a.bench/(k+".obj")).read_bytes()).hexdigest() for k in ["control","jamb"]}
    r["transfer_glb_sha256"]={v.stem:hashlib.sha256(v.read_bytes()).hexdigest() for v in sorted(proj.glob("*.glb"))}
    a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print(a.report, r["engine"], {k:r["records"][k]["verdict"] for k in r["records"]})
