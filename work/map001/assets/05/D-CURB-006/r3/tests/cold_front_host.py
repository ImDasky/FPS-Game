#!/usr/bin/env python3
"""Run original 26 native controls + 16 density/inheritance checks on the actual prefab.
--r1 and --r3 are the corresponding complete project asset directories.
--foundation is the native/ directory of recover_street_foundation.py.
--out must not exist. This is a standalone receiving test, not the live map.
"""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess
def cp(p,q):q.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(p,q)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ["r1","r3","foundation","out"]:ap.add_argument("--"+n,required=True,type=Path)
    args=ap.parse_args();r1,r3,f,h=[getattr(args,k).resolve()for k in ["r1","r3","foundation","out"]]
    if h.exists()or any(x==h or x in h.parents for x in [r1,r3,f]):raise ValueError("new test folder must be outside all inputs")
    receipt=r1/"evidence/r1-source-handoff.json";assert sha(receipt)=="97b6ea62d7bcd7c3414b76aac3418df9c0d6fc05ebcd0d24f39ed98ea22e744d"
    j=json.loads(receipt.read_text());h.mkdir(parents=True);e=h/"reports";e.mkdir()
    for n,x in j["pinned_existing_game_dependencies"].items():
        assert sha(f/n)==x["sha256"] and (f/n).stat().st_size==x["bytes"]
    for n in ["D-CURB-001.tscn","D-CURB-001-Near.glb","D-CURB-001-Far.glb","curb_lod.gd","D-SIDEWALK-001.tscn","D-SIDEWALK-001-Near.glb","D-SIDEWALK-001-Far.glb","sidewalk_lod.gd","MAT_URB_Curb_Limestone.tres","MAT_URB_Curb_Joint.tres","MAT_URB_Sidewalk_ConcreteShared.tres","MAT_URB_Sidewalk_Joint.tres"]:cp(f/n,h/n)
    for p in (f/"textures").glob("TEX_URB_*.png"):cp(p,h/"textures"/p.name)
    for src,rel in [(r1/"production","kit/r1/production"),(r3/"production","kit/r3/production")]:
        for p in src.rglob("*"):
            if p.is_file():cp(p,h/rel/p.relative_to(src))
    for fname in ["actual-parametric-geometry.json","registered-original-granite-atlas.json"]:cp(r1/"evidence"/fname,h/fname)
    old="res://art/PF_URB_BurnetGraniteRepair_4m.tscn";new="res://kit/r3/production/PF_URB_BurnetGraniteRepair_MetricFront_4m.tscn"
    test=(r1/"tests/verify_native.gd").read_text();pf=(r1/"production/PF_Map001_GraniteRepair_OldEnds.tscn").read_text()
    assert test.count(old)==1 and pf.count(old)==1
    (h/"verify_registration.gd").write_text(test.replace(old,new).replace("res://art/maps/","res://kit/r1/production/maps/"))
    (h/"PF_Map001_GraniteRepair_OldEnds.tscn").write_text(pf.replace(old,new))
    cp(r3/"tests/verify_native_front_metric.gd",h/"verify_native_front_metric.gd")
    (h/"project.godot").write_text('config_version=5\n[application]\nconfig/name="Granite: native comparison"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
    env=dict(os.environ,HOME=str(h/".home"),XDG_CONFIG_HOME=str(h/".home/config"),XDG_DATA_HOME=str(h/".home/data"),XDG_CACHE_HOME=str(h/".home/cache"),GODOT_SILENCE_ROOT_WARNING="1")
    for label,opts in [("cold-import",["--editor","--import"]),("original-registration",["--script","res://verify_registration.gd","--",str(e)]),("native-metric",["--script","res://verify_native_front_metric.gd","--",str(e/"native-metric.json")])]:
        with (e/(label+".log")).open("wb")as log:subprocess.run(["godot","--headless","--path",str(h),*opts],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=150,env=env)
    for n in ["OldWorkedGranite-Near.obj.import","OldWorkedGranite-Far.obj.import"]:assert "generate_lods=false" in (h/"kit/r3/production"/n).read_text()
    results=[json.loads((e/n).read_text())for n in ["native-granite.json","native-metric.json"]]
    assert all(not v["fails"]for v in results)and [len(v["checks"])for v in results]==[26,16]
    print("26 original + 16 metric and shared-resource controls passed with both manual LOD import profiles.")
if __name__=="__main__":main()
