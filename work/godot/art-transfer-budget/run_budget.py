#!/usr/bin/env python3
"""Clean private diagnostic import of exact Relay art and a one-setting shadow-mesh arm."""
import argparse, hashlib, json, os, re, shutil, struct, subprocess, tempfile
from pathlib import Path

SOURCE_SHA = "c91b60c2e775d579a2224999d27a8c4a62cbb762193506c098d7b36e3f4df571"
PROFILE_SHA = "9a8789d68ea264628ef34278744264180af9052000d72828fbca38a264999e8d"
ENGINE_SHA = "282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a"
ENGINE = "6b1d9928daae3867beddb1110a99468b4b09cf34"
SET = "meshes/create_shadow_meshes"
ASSET = "relay_stock_architecture.glb"
NEAR = [-6.032500267028809,-0.527999997138977,-10.500000953674316]
FAR = [6.032500267028809,4.305500030517578,0.6000000238418579]
POSITION_TOL_M = .0001

def need(value,message):
    if not value: raise ValueError(message)

def sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def read_glb(path):
    with path.open("rb") as f:
        magic,v,size,chunk_size,kind=struct.unpack("<4sIII4s",f.read(20))
        need(magic==b"glTF" and v==2 and size==path.stat().st_size and kind==b"JSON","Unexpected GLB.")
        gltf=json.loads(f.read(chunk_size))
        bin_size,bkind=struct.unpack("<I4s",f.read(8))
        need(bkind==b"BIN\0" and 28+chunk_size+bin_size==size,"Unexpected GLB chunks.")
    need(not any("uri" in e for e in gltf.get("buffers",[]) + gltf.get("images",[])),"Nonportable asset dependency.")
    return {"file_bytes":size,"json_chunk_bytes":chunk_size,"bin_chunk_bytes":bin_size,
        **{k:len(gltf.get(k,[])) for k in ("nodes","meshes","materials","textures","images")}}

def run_one(godot, source, profile, target, use_shadow):
    target.mkdir()
    cfg=target/"project.godot"
    a=target/"visual"
    a.mkdir()
    shutil.copyfile(source,a/ASSET)
    content=profile.read_text()
    need(content.splitlines().count(SET+"=true")==1,"G14 option pin missing.")
    if not use_shadow:
        content=content.replace(SET+"=true",SET+"=false")
    (a/(ASSET+".import")).write_text(content)
    (target/"measure.gd").write_bytes(Path(__file__).with_name("measure.gd").read_bytes())
    cfg.write_text('config_version=5\n[application]\nconfig/name="G48 Relay art budget"\n[rendering]\n'
                   'renderer/rendering_method="gl_compatibility"\n')
    env=dict(os.environ,LC_ALL="C",GODOT_SILENCE_ROOT_WARNING="1")
    for k in ("CACHE","DATA","CONFIG"):
        v=target/("isolated_"+k.lower())
        v.mkdir()
        env["XDG_"+k+"_HOME"]=str(v)
    def native(*args):
        p=subprocess.run([str(godot),"--headless","--path",str(target),*args],env=env,
                          text=True,capture_output=True,timeout=100)
        need(not p.returncode and "ERROR:" not in (p.stdout+p.stderr),f"Native Godot error {p.returncode}:\n{p.stdout}\n{p.stderr}")
        return p.stdout
    need(not (target/".godot").exists(),"Expected newly staged project.")
    native("--editor","--import")
    sidecar=(a/(ASSET+".import")).read_text()
    need(f"{SET}=" + ("true" if use_shadow else "false") in sidecar.splitlines(),"Shadow setting lost.")
    need("meshes/force_disable_compression=true" in sidecar.splitlines(),"Precision setting lost.")
    m=re.search(r'^path="res://([^"]+\.scn)"',sidecar,re.M)
    need(m is not None,"Godot import cache has no scene path.")
    imported=target/m[1]
    native_payload={"import_scn_bytes":imported.stat().st_size,"import_scn_sha256":sha(imported),
           "import_sidecar_bytes":(a/(ASSET+".import")).stat().st_size,
           "cache_index_md5_bytes":imported.with_suffix(".md5").stat().st_size}
    def measure(arm):
        raw=native("--script","res://measure.gd","--",arm)
        records=[json.loads(l.partition("=")[2]) for l in raw.splitlines() if l.startswith("G48_RESULT=")]
        need(len(records)==1 and records[0]["engine_commit"]==ENGINE,raw)
        return records[0]
    r={"native_files":native_payload,"control":measure("control")}
    if use_shadow:
        r["same_native_control_across_two_fresh_runtime_processes"]=r["control"]==measure("control")
        r["scale_10x"]=measure("scale_10x")
        r["foreign_collider"]=measure("foreign_collider")
    return r

def inside(native):
    return max(abs(a-b) for a,b in zip(native["world_min_m"]+native["world_max_m"],NEAR+FAR,strict=True))<=POSITION_TOL_M

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("asset",type=Path);p.add_argument("profile",type=Path);p.add_argument("report",type=Path)
    p.add_argument("--godot",default="godot")
    a=p.parse_args()
    need(not a.report.exists(),"Use a fresh report path.")
    exe=Path(shutil.which(a.godot)).resolve()
    need(sha(exe)==ENGINE_SHA and sha(a.asset)==SOURCE_SHA and sha(a.profile)==PROFILE_SHA,"Pinned input mismatch.")
    src=read_glb(a.asset)
    with tempfile.TemporaryDirectory(prefix=".g48-clean-",dir=a.report.resolve().parent) as box:
        root=Path(box)
        stock=run_one(exe,a.asset,a.profile,root/"stock",True)
        noshadow=run_one(exe,a.asset,a.profile,root/"no-shadow-variant",False)
    s,v=stock["control"],noshadow["control"]
    scale,foreign=stock["scale_10x"],stock["foreign_collider"]
    guard={
        "stock_fresh_readbacks_exact":stock["same_native_control_across_two_fresh_runtime_processes"],
        "stock_visual_count_bounds_and_no_physics":inside(s) and s["mesh_instances"]==52 and s["triangle_instances"]==39172 and not s["physics_nodes"],
        "scale_wrong_with_fixed_triangle_count_and_no_physics":not inside(scale) and
            scale["triangle_instances"]==s["triangle_instances"] and not scale["physics_nodes"],
        "foreign_physics_detected_with_identical_visual_digest":len(foreign["physics_nodes"])==2 and
            foreign["per_mesh_render_arrays_material_and_transform_sha256"]==s["per_mesh_render_arrays_material_and_transform_sha256"],
        "variant_visible_arrays_and_materials_exact_no_physics":not v["physics_nodes"] and inside(v) and
            v["mesh_arrays"]==s["mesh_arrays"] and v["per_mesh_render_arrays_material_and_transform_sha256"]==s["per_mesh_render_arrays_material_and_transform_sha256"],
        "selected_imports_preserve_float_geometry_options":s["mesh_arrays"]["compressed_surfaces"]==v["mesh_arrays"]["compressed_surfaces"]==0,
    }
    b0=stock["native_files"]["import_scn_bytes"];b1=noshadow["native_files"]["import_scn_bytes"]
    d={
        "scope":"One optional 52-mesh Relay visible asset, native clean/import/PackedScene headless only. No art adoption, final scene, renderer timing, GPU or VRAM evidence.",
        "input":{"source_sha256":SOURCE_SHA,"profile_sha256":PROFILE_SHA,"tool_sha256":ENGINE_SHA,"glb_metadata":src},
        "clean_stock_import":stock,
        "detached_no_generated_shadow_meshes_only":noshadow,
        "disk_import_scn_savings_bytes":b0-b1,"disk_import_scn_savings_fraction":(b0-b1)/b0,
        "measured_attribute_fold":"Decoded CPU positions/normals use 12 bytes each; tangent vectors 16; indices 4. This projects array payload from native types, not resident allocation or VRAM.",
        "control_bounds_tolerance_m":POSITION_TOL_M,"guards":guard,"passes":all(guard.values()),
    }
    with a.report.open("x") as f:
        json.dump(d,f,indent=2,sort_keys=True);f.write("\n")
    print(json.dumps({"report":str(a.report),"guards":guard,"stock_scn_bytes":b0,"no_shadow_scn_bytes":b1,"stock_visible_counts":s["mesh_arrays"],"native_materials":s["unique_material_resources"],"decoded_texture_bytes":s["decoded_texture_image_bytes"]},indent=2))
    raise SystemExit(0 if d["passes"] else 1)

if __name__=="__main__":
    main()
