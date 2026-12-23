#!/usr/bin/env python3
"""Native headless readback of the actual G62 transfer; names and binary remain in scratch."""
import argparse, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

ENGINE_SHA="282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a"
ENGINE="6b1d9928daae3867beddb1110a99468b4b09cf34"
SIDECAR_SHA="a9ad30d0e56ae524f983873305267e7efc888ae3b605ce502f0bd5e5d9eebb0e"
ROLES={"albedo":"basecolor.png","roughness":"roughness.png","normal":"normal.png"}

def need(v,m):
    if not v: raise ValueError(m)

def h(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def run(stock,candidate,output,script,exe):
    check=json.loads((candidate/"manufacture.json").read_text())
    need(h(exe)==ENGINE_SHA,"Unexpected Godot build.")
    g=stock/"relay_cast_panel.glb"; p=stock/"relay_cast_panel.glb.import"
    arms={
        "stock":g,
        "candidate":candidate/"relay_cast_panel_g62.glb",
        "wrong_roughness":candidate/"wrong_roughness_HOLD.glb"}
    need(h(g)==check["pins"]["relay_cast_panel.glb"] and h(p)==SIDECAR_SHA,"G26 pins drifted.")
    need(h(arms["candidate"])==check["candidate_sha256"] and h(arms["wrong_roughness"])==check["negative_sha256"],
         "Candidate/negative exceeded manufacture pins.")
    with tempfile.TemporaryDirectory(prefix=".g62-native-",dir=output.parent.resolve()) as box:
        d=Path(box);proj=d/"project";proj.mkdir();v=proj/"visual";v.mkdir();out=d/"raw";out.mkdir()
        for name,file in arms.items():
            shutil.copyfile(file,v/(name+".glb"))
            (v/(name+".glb.import")).write_text(p.read_text().replace("relay_cast_panel.glb",name+".glb"))
        (proj/"project.godot").write_text('config_version=5\n[application]\nconfig/name="G62 native response change"\n'
           '[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
        gd=script.read_text()
        need(gd.count('["relay_cast_panel","swap","missing"]')==1,"G54 native source guard changed.")
        gd=gd.replace('["relay_cast_panel","swap","missing"]','["stock","candidate","wrong_roughness"]')
        gd=gd.replace('var res := {"surface_attached_material":mat.resource_name',
          'var sign := HashingContext.new()\n\tsign.start(HashingContext.HASH_SHA256)\n\tsign.update(var_to_bytes(arrays))\n'
          '\tvar res := {"arrays_sha256":sign.finish().hex_encode(),"surface_attached_material":mat.resource_name')
        (proj/"inspect.gd").write_text(gd)
        env=dict(os.environ,LC_ALL="C",GODOT_SILENCE_ROOT_WARNING="1")
        for key in ("DATA","CACHE","CONFIG"):
            path=d/key.lower();path.mkdir();env["XDG_"+key+"_HOME"]=str(path)
        def call(*args):
            r=subprocess.run([str(exe),"--headless","--path",str(proj),*args],env=env,text=True,capture_output=True,timeout=130)
            need(not r.returncode and "ERROR:" not in (r.stdout+r.stderr),f"Godot failed {r.returncode}: {r.stdout}\n{r.stderr}")
            return r.stdout
        call("--editor","--import")
        line=next(l for l in call("--script","res://inspect.gd","--",str(out)).splitlines() if l.startswith("G54_RESULT="))
        res=json.loads(line.partition("=")[2])
        need(res["commit"]==ENGINE and not res["failed_readbacks"],"Changed native runner/readback.")
        for name,a in res["arms"].items():
            root=(stock if name=="stock" else candidate)/"maps"
            comparisons={}
            for role,filename in ROLES.items():
                q=a["slot_images"][role]
                leaf=q.pop("canonical_level0_dump")
                native=out/leaf
                need(native.parent==out and native.stat().st_size==2048*2048*4,"Unexpected native texture output.")
                ref=np.asarray(Image.open(root/filename).convert("RGB"))
                rgba=np.memmap(native,dtype=np.uint8,mode="r",shape=(2048,2048,4))
                dd=np.abs(rgba[:,:,1].astype(np.int16)-ref[:,:,0]) if role=="roughness" else np.abs(rgba[:,:,:3].astype(np.int16)-ref)
                comparisons[role]={"max_8bit_code_error":int(dd.max()),"mismatched_texels":int(np.count_nonzero(dd if role=="roughness" else dd.max(axis=2))),
                                   "native_canonical_8bit_RGBA_sha256":h(native)}
                del rgba
            a["native_vs_pinned_recipe_maps"]=comparisons
    def errors(a):return [e["max_8bit_code_error"] for e in a["native_vs_pinned_recipe_maps"].values()]
    s,c,w=(res["arms"][k] for k in ("stock","candidate","wrong_roughness"))
    g={
       "stock_exact":errors(s)==[0,0,0],
       "candidate_all_slots_and_linear_green_roughness_exact":errors(c)==[0,0,0] and c["wiring"]["roughness_channel_is_green"] and c["wiring"]["normal_enabled"] and c["wiring"]["metallic_factor"]==0 and c["distinct_texture_resources"]==3,
       "wrong_roughness_alone_is_rejected":errors(w)[1]>0 and errors(w)[0]==errors(w)[2]==0,
       "native_geometry_uv_tangent_byte_digest_exact":s["arrays_sha256"]==c["arrays_sha256"]==w["arrays_sha256"] and all(a["triangle_count"]==108 for a in (s,c,w)),
       "native_normal_resource_bytes_match_stock":s["native_vs_pinned_recipe_maps"]["normal"]["native_canonical_8bit_RGBA_sha256"]==c["native_vs_pinned_recipe_maps"]["normal"]["native_canonical_8bit_RGBA_sha256"],
    }
    return {"scope":"Native headless texture and indexed mesh readback. Not physical material calibration, shader response, normal look, rendered Godot frames, VRAM or adoption.",
            "compiled_fixture_shader_policy":"albedo sRGB semantic; linear green roughness; tangent normal kept from stock; Godot shader sampling and tone mapping not measured.",
            "input_sha256":{k:h(v) for k,v in arms.items()},"positive_negative_checks":g,"passed":all(g.values()),"native":res}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stock_visual",type=Path);p.add_argument("candidate",type=Path);p.add_argument("report",type=Path)
    p.add_argument("g54_probe_script",type=Path);p.add_argument("--godot",default="godot")
    a=p.parse_args();need(not a.report.exists(),"Fresh report path required.")
    r=run(a.stock_visual,a.candidate,a.report,a.g54_probe_script,Path(shutil.which(a.godot)).resolve())
    with a.report.open("x") as f:json.dump(r,f,indent=2,sort_keys=True);f.write("\n")
    print(json.dumps({"g62_passed":r["passed"],"guards":r["positive_negative_checks"]},indent=2))
    return 0 if r["passed"] else 1

if __name__=="__main__": raise SystemExit(main())
