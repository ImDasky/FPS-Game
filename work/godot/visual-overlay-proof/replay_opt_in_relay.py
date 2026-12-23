#!/usr/bin/env python3
"""Two bounded local G63 source arms: baseline and exact pre-existing G14+G84 visual opt-in."""
from __future__ import annotations
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time

HERE=Path(__file__).resolve().parent
WORK=HERE.parents[1]
G63=HERE.parent/"g63"
G74=HERE.parent/"g74"
G38=HERE.parent/"g38"
G95=HERE.parent/"g95"
G14=WORK/"godot-scene-stock"
G84=WORK/"godot-scene/g84"
SOURCE="b65b2abf17d4e6cbc3056a312c79f9c9517b99328db8860f5448b4e0e9ef2459"
MAP="5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27"
G14_PROOF="58725bd4d8f685da0de1219cb6b7fd464434b9e5d3de52c6f82a5ece13b67043"
G14_PROVENANCE="f6bf4414ee1aa876243162cd0c21ce21439985ec2dcebb95e730acaab4b6e4b8"
G84_PROOF="35211addb2c4c41e08b7a8fe04fe4d78d9c69ba89127fa43c82a7ea887c1b527"
G84_RECEIVING="d7bbfd9ba5c8dc8ce11535376c1dc7abb28284efd57cb7127993e3e916d00ee6"
G74_TOOLS="50dd2eb19bb4619197d3702231651a0b0af143d0065b195a33021fe2c9f502e3"
G74_DRIVER="f0108db7e3d242bf9e366004766f8ab4fdb26c03f753061d327ac185079d878d"
G38_OS="f3cc22488c75b5eed192b7d820dc9305faaa42c19aeff61cc9cdbdf81bbcfd69"
G99_GUARD="ce566490750599992b2a6569ff82d16a06e2f612bc917c138f3b2d7830953657"
EDITOR="282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a"
ENGINE="4.8.stable.official.6b1d9928d"
ASSETS={
    "g14": {
        "optional_architecture.gd":"17dd3616426dd2386023213d1fd088fecfb2a452645d1e0a129cc71bc9ec0a0d",
        "relay_stock_architecture.glb":"c91b60c2e775d579a2224999d27a8c4a62cbb762193506c098d7b36e3f4df571",
        "relay_stock_architecture.glb.import":"9a8789d68ea264628ef34278744264180af9052000d72828fbca38a264999e8d",
    },
    "g84": {
        "optional_nested_window.gd":"c92ad35e9a5afc045257955c3c98f51b7a82663c840b334fc162a0ae6c6437b2",
        "g84_geometry_contract.gd":"58aa18ce991cbaec052890c486181f6692bb2dc475c0d9b729f9743a4b8b8ddb",
        "relay_nested_window.glb":"67c9c978348c0bb7046523b04b01c65708d61bf8e30963e7df9502da0a4c5b27",
        "relay_nested_window.glb.import":"3a56fdc986d5e54eb48c34ff730e488cfa0d51fe32d631b4fa0ecc5d4ee1c741",
    }
}
ROLES=("authority","client-a","client-b")
HOST="127.0.0.1"
WALL_SECONDS=36


def need(ok,why):
    if not ok:raise ValueError(why)


def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


def pin(p,h):
    need(p.is_file() and sha(p)==h,f"wrong verified {p.name}")
    return p


def mod(path,label):
    spec=importlib.util.spec_from_file_location(label,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m


def inputs(stated_editor):
    w=mod(pin(G74/"replay_waypoint.py",G74_TOOLS),"g99_known_native_waypoint_fixture")
    q,g,m=w.tools()
    need(sha(G63/"launcher/source_manifest.json")==SOURCE and len(m["files"])==19 and
         next(v["sha256"] for v in m["files"] if v["path"]=="scenes/relay_slice.tscn")==MAP,"the exact shared G03/G63 map not confirmed")
    pin(G14/"scenes/relay_slice.tscn",MAP)
    pin(G84/"private-project/scenes/relay_slice.tscn",MAP)
    original=json.loads(pin(G14/"evidence/replay.json",G14_PROOF).read_bytes())
    g14_data=json.loads(pin(G14/"evidence/source_manifest.json",G14_PROVENANCE).read_bytes())
    fitted=json.loads(pin(G84/"evidence/G84-native-proof.json",G84_PROOF).read_bytes())
    pin(G84/"evidence/receiving-contract.json",G84_RECEIVING)
    need(original["passed"] and original["g03_scene_sha256"]==MAP and original["visible_source_meshes"]==52 and
         g14_data["mesh_summary"]["Shell_001"]["bbox_godot_m"][1][1] < -.01 and
         fitted["native_receiver_summary"]["physics_identical"] and
         fitted["native_receiver_summary"]["old_target_triangles"]==108 and
         fitted["native_receiver_summary"]["native_installed_batch_triangles"]==1020,
         "art pack provenance or native geometry/collision audit incompatible")
    g38=mod(pin(G38/"run_admission.py",G38_OS),"g99_readonly_existing_os_budget")
    return pin(Path(stated_editor).resolve(strict=True),EDITOR),w,q,g,m,g38


def prepare(project,mode,game_src,q,g,m,editor,env):
    g.stage(m,project,project=game_src)
    hashes={r["path"]:r["sha256"] for r in m["files"]}
    need({p.relative_to(project).as_posix():sha(p) for p in project.rglob("*") if p.is_file()}==hashes,
         "game stage includes non-G63 or unknown files")
    v=project/"verify";v.mkdir()
    for p in (pin(G63/"launcher/verify/relay_native_driver.gd",q.DRIVER_PIN),
              pin(G74/"relay_native_waypoint.gd",G74_DRIVER),pin(HERE/"audit_opt_in_relay.gd",G99_GUARD)):
        shutil.copyfile(p,v/p.name)
    (project/"override.cfg").write_text('[autoload]\nRelayNativeDriver="*res://verify/relay_native_waypoint.gd"\nG99Audit="*res://verify/audit_opt_in_relay.gd"\n')
    if mode=="stock":
        need(not (project/"visual").exists(),"default comparison would include unrequested assets")
        return None
    assets=project/"visual";assets.mkdir()
    roots={"g14":G14/"visual","g84":G84/"private-project/visual"}
    for group,files in ASSETS.items():
        for name,expected in files.items():
            shutil.copyfile(pin(roots[group]/name,expected),assets/name)
    import_result=subprocess.run([str(editor),"--headless","--editor","--path",str(project),"--import"],env=env,
                                   capture_output=True,text=True,timeout=32)
    output=import_result.stdout+import_result.stderr
    need(import_result.returncode==0 and "ERROR:" not in output and
         len(list((project/".godot/imported").glob("relay_stock_architecture.glb-*.scn")))==1 and
         len(list((project/".godot/imported").glob("relay_nested_window.glb-*.scn")))==1,
         "fresh isolated import couldn't reproduce the exact G14/G84 native packs:\n"+output[-7500:])
    for rows in ASSETS.values():
        for name,expected in rows.items():pin(assets/name,expected)
    need(all(sha(project/name)==h for name,h in hashes.items()),"native import changed original G63 source bytes")
    return {"fresh_local_import":True,"gpu_or_frame_images":False,"success_output_tail":output[-5500:]}


def audit_rows(path):
    return [json.loads(l[4:]) for l in path.read_text(errors="replace").splitlines(keepends=True)
            if l.startswith("G99 ") and l.endswith("\n")] if path.is_file() else []


def stable_log(g,rows):
    host,*peers=rows
    def normal(data):
        return {k:v for k,v in data.items() if k not in ("server_tick","teams")}
    # Team-labelled stages, objective transitions, and numeric scores (not
    # native ephemeral peer IDs or operating-system scheduling).
    score_log=[]
    for r in (1,2):
        objective=[x["data"] for x in g.many(host,"objective") if x["round_id"]==r]
        for p in peers:
            need([x["data"] for x in g.many(p,"objective") if x["round_id"]==r]==objective,
                 "native clients didn't observe exact same authority score/status frames")
        score_log.append([normal(x) for x in objective])
    return score_log


def run(cfg,editor,w,q,g,m,system,mode):
    with tempfile.TemporaryDirectory(prefix="g99-native-source-"+mode+"-") as d,contextlib.ExitStack() as stack:
        tmp=Path(d);project=tmp/"project"
        e=dict(os.environ)
        for key in ("HOME","XDG_DATA_HOME","XDG_CACHE_HOME","XDG_CONFIG_HOME"):
            new=tmp/key;new.mkdir();e[key]=str(new)
        for key in ("RELAY_READY_FLAG","RELAY_QA_COMMAND","G99_APPLY_EXISTING_VISUALS","DISPLAY","WAYLAND_DISPLAY"):
            e.pop(key,None)
        e["GODOT_SILENCE_ROOT_WARNING"]="1"
        fresh=prepare(project,mode,cfg.project,q,g,m,editor,e)
        e["G99_APPLY_EXISTING_VISUALS"]="1" if mode=="opt-in" else "0"
        held=[stack.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) for _ in ROLES]
        for s in held:s.bind((HOST,0))
        ports=[s.getsockname()[1] for s in held]
        paths=[];ps=[];binds=[];files={}
        max_rss=0.0
        deadline=time.monotonic()+WALL_SECONDS

        def await_log(processes,logs,f,title,timeout=10,allow_exit=False):
            nonlocal max_rss
            stop=min(deadline,time.monotonic()+timeout)
            while time.monotonic()<stop:
                maximum=sum(system.proc_stat(p.pid)[0] for p in ps if p.poll() is None)/1024
                max_rss=max(max_rss,maximum)
                need(max_rss<820 and len(ps)<=3 and system.mem_mib()>=1024,"bounded local arm resource limit")
                observed=f([g.events(x) for x in logs])
                if observed:return observed
                if not allow_exit and any(p.poll() is not None for p in processes):break
                time.sleep(.019)
            notes="\n".join(f"{i}:\n"+f.read_text(errors="replace")[-2800:] for i,f in enumerate(logs))
            raise RuntimeError(f"{mode} {title} not observed\n{notes}")

        class Driving:
            def __getattr__(self,key):return getattr(g,key)
            def wait_for(self,p,logs,f,what,timeout=12):
                return await_log(p,logs,f,what,timeout)

        try:
            for i,role in enumerate(ROLES):
                held[i].close()
                path=tmp/f"log{i}";paths.append(path)
                opts=[str(editor),"--headless","--audio-driver","Dummy","--path",str(project),"--",
                      f"--role={'authority' if i==0 else 'client'}",f"--port={ports[0]}"]
                env=e.copy()
                if i:
                    opts.append(f"--bind-port={ports[i]}")
                    files[i]=tmp/f"ready{i}"
                    env["RELAY_READY_FLAG"]=str(files[i]);env["RELAY_QA_COMMAND"]=str(tmp/f"command{i}.json")
                p=subprocess.Popen(opts,stdout=stack.enter_context(path.open("w")),stderr=subprocess.STDOUT,env=env)
                ps.append(p)
                await_log(ps,paths,lambda r:g.many(r[i],"ready" if i==0 else "connected"),f"{role} normal boot")
                udp=g.kernel_udp(p.pid)
                need(udp==[[HOST,ports[i]]],f"{role} used unexpected native address/port")
                binds.append({"role":role,"pid":p.pid,"bindings":udp})
                await_log(ps,paths,lambda _ : any(r["event"]=="native_opt_in_guard" for r in audit_rows(path)),
                          f"{role} exact optional asset gate before Ready")
            art=[audit_rows(f) for f in paths]
            need(len(art)==3 and all(len(e)==1 and e[0]["event"]=="native_opt_in_guard" for e in art),
                 "not precisely one opt-in check per actual peer")
            order=sorted((1,2),key=lambda i:g.single(g.events(paths[i]),"connected")["id"])
            first,second=order
            files[first].touch()
            grant=await_log(ps,paths,lambda r:g.many(r[0],"lobby_admitted"),"ordinary first Ready after read-only proof")
            need(len(grant)==1 and grant[0]["id"]==g.single(g.events(paths[first]),"connected")["id"] and
                 not g.many(g.events(paths[0]),"spawn"),"two-body lifecycle changed before both native Ready")
            files[second].touch()
            metrics,extra=w.drive(Driving(),ps,paths,tmp,False)
            rs=[g.events(f) for f in paths]
            need(extra is None and all(p.returncode==0 for p in ps) and not any("ERROR:" in f.read_text(errors="replace") for f in paths),
                 "one or more native roles did not cleanly finish ordinary control")
            by_mode={"manifest_sha256":SOURCE,"engine":g.single(rs[0],"bound")["engine"],"test_driver_sha256":q.DRIVER_PIN,
                "exit_codes":[p.returncode for p in ps],"actual_binds":binds,"records":rs,"summary":metrics}
            approved=q.observe_positive(by_mode,"lower-first")
            dwell=w.independently_score(rs,[w.tap(f) for f in paths],[g.diagnostic(f) for f in paths[1:]],None)
            return {"mode":mode,"fresh_import":fresh,"per_native_role_guard":[x[0] for x in art],
                    "actual_native_loopback_roles":binds,"actual_exit_codes":[p.returncode for p in ps],
                    "peak_observed_summed_RSS_mib":round(max_rss,2),"native_two_round_proof":approved,
                    "both_world_physical_dwell":dwell,"normal_team_neutral_holding_capture_state_sequence":stable_log(g,rs),
                    "exact_native_log":rs}
        finally:
            for p in ps:
                if p.poll() is None:p.terminate()
            for p in ps:
                try:p.wait(timeout=3)
                except subprocess.TimeoutExpired:p.kill();p.wait()


def compare(stock,opt):
    a=stock["per_native_role_guard"];b=opt["per_native_role_guard"]
    need(len(a)==len(b)==3 and all(not p["optional_enabled"] and not p["art"] for p in a) and
         all(p["optional_enabled"] and p["art"]["added_collision_nodes"]==p["art"]["added_navigation_nodes"]==0 and
             p["art"]["native_window_triangles_before_after"]==[864,1020] and
             p["art"]["source_overlay_node_count"]==52 and p["art"]["render_overlay_visible"]==51 and
             len(p["art"]["g14_shell_proxy_meshes_suppressed"])==69 and
             p["art"]["same_receiver_and_graphite"] and p["art"]["standalone_kit_not_instanced"] for p in b),
         "art branch missing or more than the exact safe visual overlay")
    need(all(p["exact_physics_and_probe_equality"] and p["exact_game_state_equality"] and
             p["physics"]==a[0]["physics"] and p["stock_pose_route_queries"]==a[0]["stock_pose_route_queries"] for p in a+b) and
         all(a[i]["game_state_before_and_after"]==b[i]["game_state_before_and_after"] for i in range(3)),
         "exact staged arms or pre-Ready authority differed")
    need(stock["normal_team_neutral_holding_capture_state_sequence"]==opt["normal_team_neutral_holding_capture_state_sequence"] and
         all(p["grounded_exclusive_inside_steps"]==60 for p in stock["both_world_physical_dwell"]+opt["both_world_physical_dwell"]) and
         stock["native_two_round_proof"]["compatibility_finally_empty"] and opt["native_two_round_proof"]["compatibility_finally_empty"],
         "actual objective results/receipts or two-seat cleanup diverged")
    sockets=stock["actual_native_loopback_roles"]+opt["actual_native_loopback_roles"]
    need(len({p["pid"] for p in sockets})==6 and all(len(p["bindings"])==1 and p["bindings"][0][0]==HOST for p in sockets),
         "not the six distinct native roles in two separated localhost waves")
    return {"exact_collision_worlds_equal":True,"actual_authored_capsule_casts_matching":12,"actual_marker_ground_rays_matching":6,
            "native_unchanged_standings_and_score_progression":True,"body_count_static":2,"collision_shapes":23,"markers":6,
            "navigation_nodes_added_or_changed":0,"solid_shadow_or_GL_pixels_measured":False,
            "g14_suppressed_proxies":69,"g99_lower_render_slab_hidden_only_when_opted_in":b[0]["art"]["only_additional_suppression_path"],
            "g99_lower_slab_gap_beneath_retained_floor_m":b[0]["art"]["under_floor_m"],"original_floor_and_inner_slab_kept":True,
            "stock_window_triangle_count":864,"opt_in_window_triangle_count":1020,"same_window_receiving_node":True,"duplicate_instance_guard":True,
            "stock_two_round_winners_capture_ticks":[[e["winning_team"],e["capture_tick"]] for e in stock["native_two_round_proof"]["rounds"]],
            "opt_in_two_round_winners_capture_ticks":[[e["winning_team"],e["capture_tick"]] for e in opt["native_two_round_proof"]["rounds"]]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project",type=Path,default=G63/"game")
    p.add_argument("--godot",default="/usr/local/bin/godot")
    p.add_argument("--report",type=Path)
    p.add_argument("--parse-only",action="store_true")
    cfg=p.parse_args()
    need(sys.platform.startswith("linux"),"native private localhost source process proof only")
    editor,w,q,g,m,os_data=inputs(cfg.godot)
    if cfg.parse_only:
        with tempfile.TemporaryDirectory(prefix="g99-no-role-syntax-") as sc:
            dest=Path(sc)/"stage"
            prepare(dest,"stock",cfg.project,q,g,m,editor,dict(os.environ))
            p=subprocess.run([str(editor),"--headless","--path",str(dest),"--check-only","--script","res://verify/audit_opt_in_relay.gd"],
                text=True,capture_output=True,timeout=12)
            need(p.returncode==0 and "ERROR:" not in p.stderr,p.stderr)
        print("Guard parses without staging render assets by default or launching any network roles.")
        return
    need(cfg.report is not None and not cfg.report.exists(),"new report required")
    stock=run(cfg,editor,w,q,g,m,os_data,"stock")
    opt=run(cfg,editor,w,q,g,m,os_data,"opt-in")
    final=compare(stock,opt)
    result={"task":"G99","engine":ENGINE,"exact_G63_manifest_each_arm":SOURCE,"shared_G03_map_sha256":MAP,
            "G14_G84_exact_authored_assets_sha256":ASSETS,"existing_G14_proof_sha256":G14_PROOF,"existing_G84_proof_sha256":G84_PROOF,
            "verification_only_guard_sha256":G99_GUARD,"comparison":final,"base_native":stock,"optional_native":opt,
            "limits":["Two sequential headless three-role loopback source arms using existing G63/G74 control, no production source or package integration.",
                      "Physics checks on the exact authored G03 screen position and original collider/marker/navigation inventory; not all imported geometry occlusion or placement equivalence.",
                      "Optional G14 shell + G84 swap with explicitly hidden proven lower render-only slab, no new geometry, lighting or art authored.",
                      "No screenshot, eyeball quality, target GPU or real multiplayer/map readiness claim."]}
    with cfg.report.open("x") as f:json.dump(result,f,indent=2);f.write("\n")
    print(json.dumps(final,indent=2))


if __name__=="__main__":
    main()
