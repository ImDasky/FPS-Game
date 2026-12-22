#!/usr/bin/env python3
"""Rerun Relay (G03/G04) with independent Godot physics and a deliberately broken private copy."""
import argparse, hashlib, json, os, re, shutil, subprocess, tempfile
from pathlib import Path

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def require(v,why):
    if not v: raise AssertionError(why)

def run(args, d):
    q=Path(__file__).with_name("relay_slice_probe.gd")
    project=d/"project"; project.mkdir()
    for n,src in (("scenes",args.scene_project),("player",args.player_project or args.scene_project)):
        shutil.copytree(src/n,project/n,ignore=shutil.ignore_patterns("*.uid","*.import","__pycache__",".git"))
    shutil.copy2(args.scene_project/"project.godot",project/"project.godot")
    (project/"qa").mkdir(); shutil.copy2(q,project/"qa"/q.name)
    sources={n:sha(project/n) for n in ("scenes/relay_slice.tscn","player/relay_player.gd","player/relay_player.tscn","qa/relay_slice_probe.gd","project.godot")}
    env={**os.environ,"XDG_DATA_HOME":str(d/"data"),"XDG_CONFIG_HOME":str(d/"config"),"XDG_CACHE_HOME":str(d/"cache"),"LC_ALL":"C"}
    for k in ("XDG_DATA_HOME","XDG_CONFIG_HOME","XDG_CACHE_HOME"):Path(env[k]).mkdir()
    def native(tag,code):
        f=d/(tag+".json")
        a=subprocess.run([args.godot,"--headless","--fixed-fps","60","--path",str(project),"--script","res://qa/relay_slice_probe.gd","--","--out="+str(f)],env=env,text=True,capture_output=True,timeout=60)
        logs=a.stdout+'\n'+a.stderr
        require(a.returncode==code and "SCRIPT ERROR" not in logs and "ERROR:" not in logs and f.is_file(),f"Godot {tag} status {a.returncode}: {logs}")
        return json.loads(f.read_text())
    first=native("clean1",0); repeat=native("clean2",0)
    require(first==repeat and first["result"]=="PASS" and len(first["checks"])>=30,"inconsistent or incomplete clean readback")
    # Independent offline regression: screen remains visible at the right position, but all its colliders lose their layer.
    asset=project/"scenes/relay_slice.tscn"; content=asset.read_text()
    section=r'(?ms)(^\[node name="LowScreen" type="StaticBody3D"[^\n]*\][^\[]*?^collision_layer = )1(?=\s*$)'
    changed,count=re.subn(section,r'\g<1>0',content)
    require(count==1,"positive scene layout/schema changed; do not silently skip the planted test")
    asset.write_text(changed)
    planted=native("missing_screen_collision",2)
    expected={"sweep_x0.60_r0.30_forward","sweep_x0.60_r0.30_reverse","stock_outer_witness","walk_contact_outer_not_clear","planted_center_blocker"}
    require(planted["result"]=="FAIL" and set(planted["failed_checks"])==expected,"wrong failure signature: "+str(planted["failed_checks"]))
    # Recover source bytes and rerun; reject a QA harness which only works if preceded by the mutation.
    asset.write_text(content); final=native("restored",0)
    require(first==final and all(sha(project/n)==h for n,h in sources.items()),"restoration mismatch")
    return {"schema":"g06-native-qa-replay-v1","godot_build":subprocess.check_output([args.godot,"--version"],text=True,env=env).strip(),"hashes":sources,
            "identical_clean_runs_including_post_mutation":3,"normal":first,
            "independent_failure_control":{"only_change":"LowScreen collision layer 1 -> 0, still visible. In a temporary copy only.","godot_exit":2,"failed_checks":planted["failed_checks"]},
            "interpretation":"Local derived Relay approach/collider/player fixture; no original archiving parity, production scale, user-playtest, export or multiplayer claims."}
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scene-project",type=Path,required=True,help="Contains project.godot and scenes")
    ap.add_argument("--player-project",type=Path,help="Contains player/; default: --scene-project")
    ap.add_argument("--godot",default="godot"); ap.add_argument("--report",type=Path,required=True)
    a=ap.parse_args()
    if a.report.exists():ap.error("Please use a fresh report filename.")
    with tempfile.TemporaryDirectory(prefix="relay_g06_") as t: report=run(a,Path(t))
    a.report.parent.mkdir(parents=True,exist_ok=True)
    with a.report.open("x") as f: json.dump(report,f,indent=2,sort_keys=True);f.write("\n")
    print("G06 PASS",len(report["normal"]["checks"]),"positive checks,",len(report["independent_failure_control"]["failed_checks"]),"expected red checks breaking collision alone.")
