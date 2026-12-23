#!/usr/bin/env python3
"""Audit native G26 texture resources/slot wiring, not shader-rendered color or micro-normal parity."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import struct
import subprocess
import tempfile

import numpy as np
from PIL import Image

PINS={
 "relay_cast_panel.glb":"62a209344756bc718aa031651e555553c255c849584a8e13efb310b78e9e3651",
 "relay_cast_panel.glb.import":"a9ad30d0e56ae524f983873305267e7efc888ae3b605ce502f0bd5e5d9eebb0e",
 "maps/basecolor.png":"0b8a88262946861f6172d3c9f43c752bb08a6aa12b652ddcf94b306d1bcfe1d2",
 "maps/roughness.png":"f814db0ba09d84c8a2d5f994672c603309063e41c52fe1224bbdbbc5a6cabc35",
 "maps/normal.png":"dd87f3ef147492794e8cc64d2ae56a851e699a1eed40a0de2609eb5aca63277d",
}
MAT="Relay05_Stock_Cast_ProceduralBake"
ARM_NAMES=("relay_cast_panel","swap","missing")
ENGINE="6b1d9928daae3867beddb1110a99468b4b09cf34"
ENGINE_SHA="282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a"
MAPS={"albedo":"maps/basecolor.png","roughness":"maps/roughness.png","normal":"maps/normal.png"}

def need(x,msg):
    if not x: raise ValueError(msg)

def sha(f):
    with f.open("rb") as p: return hashlib.file_digest(p,"sha256").hexdigest()

def unpack(raw):
    magic, version, count, jlen, chunk=struct.unpack_from("<4sIII4s",raw)
    need((magic,version,count,chunk)==(b"glTF",2,len(raw),b"JSON"),"Unexpected control GLB.")
    bsize,btag=struct.unpack_from("<I4s",raw,20+jlen)
    need(btag==b"BIN\0" and 28+jlen+bsize==len(raw),"Unexpected GLB BIN.")
    return json.loads(raw[20:20+jlen]),raw[28+jlen:]

def pack(meta,binary):
    j=json.dumps(meta,separators=(",",":"),ensure_ascii=False).encode()
    j+=b" "*(-len(j)%4)
    return struct.pack("<4sIII4s",b"glTF",2,28+len(j)+len(binary),len(j),b"JSON")+j+struct.pack("<I4s",len(binary),b"BIN\0")+binary

def named(meta):
    m=[x for x in meta["materials"] if x.get("name")==MAT]
    need(len(m)==1,"Wrong baked material.")
    return m[0]

def declared_ports(meta):
    m=named(meta)
    p=m["pbrMetallicRoughness"]
    need(p["metallicFactor"]==0 and p.get("roughnessFactor",1)==1 and m["normalTexture"].get("scale",1)==1,
         "GLB stock material factor/preflight mismatch.")
    ports={"albedo":p["baseColorTexture"],"roughness":p["metallicRoughnessTexture"],"normal":m["normalTexture"]}
    need(all(x.get("texCoord",0)==0 and not x.get("extensions") for x in ports.values()),"Expected one UV0 material mapping.")
    return ports

def pixels(source):
    im=Image.open(source)
    need(im.size==(2048,2048),"Expected stock 2K texture.")
    return np.asarray(im.convert("RGB"))

def compare(native,ref,source_green=False):
    if source_green:
        a=native[:,:,1];b=ref[:,:,0]
    else:
        a=native[:,:,:3];b=ref
    d=np.abs(a.astype(np.int16)-b.astype(np.int16))
    per_pixel=d.max(axis=2) if d.ndim==3 else d
    return {"worst_8bit_code_error":int(d.max()),"different_texels":int(np.count_nonzero(per_pixel)),
            "compared_texels":a.shape[0]*a.shape[1]}

def run(source,out,exe):
    need(sha(exe)==ENGINE_SHA,"Godot renderer build pin drift.")
    for path,exp in PINS.items(): need(sha(source/path)==exp,f"Changed G26 source: {path}")
    raw=(source/"relay_cast_panel.glb").read_bytes()
    meta,body=unpack(raw);ports=declared_ports(meta)
    need(len(meta["images"])==3 and len(meta["textures"])==3,"Expected exact embedded stock texture triplet.")
    refs, ref_readback={},{}
    for k,d in ports.items():
        i=meta["textures"][d["index"]]["source"]; frame=meta["images"][i]
        need(frame["mimeType"]=="image/png" and "uri" not in frame,"Non-embedded or non-PNG source.")
        view=meta["bufferViews"][frame["bufferView"]]
        st=view.get("byteOffset",0); stop=st+view["byteLength"]
        need(view["buffer"]==0 and 0<=st<stop<=len(body),"PNG slice out of bounds.")
        embedded=body[st:stop]
        r=pixels(source/MAPS[k]);g=pixels(BytesIO(embedded))
        refs[k]=r
        if k=="roughness":
            need(np.array_equal(r[:,:,0],r[:,:,1]) and np.array_equal(r[:,:,0],r[:,:,2]),"Unpacked roughness is no longer grayscale.")
        x=compare(g,r,k=="roughness")
        need(x["worst_8bit_code_error"]==0,f"Embedded texture differs: {k}")
        ref_readback[k]={"texture_index":d["index"],"image_index":i,"embedded_png_sha256":hashlib.sha256(embedded).hexdigest(),
                         "embedded_vs_source":x,"declared_tex_coord":d.get("texCoord",0)}
    controls={}
    swap=deepcopy(meta);s=named(swap)["pbrMetallicRoughness"]
    al,mr=s["baseColorTexture"],s["metallicRoughnessTexture"]
    al["index"],mr["index"]=mr["index"],al["index"]
    miss=deepcopy(meta);del named(miss)["normalTexture"]
    for n,m in [("swap",swap),("missing",miss)]:
        controls[n]=pack(m,body)
        need(unpack(controls[n])[1]==body,"Control must not change any binary mesh/texture chunk.")
    with tempfile.TemporaryDirectory(prefix=".g54-clean-",dir=out.resolve().parent) as x:
        tmp=Path(x);proj=tmp/"game";proj.mkdir();v=proj/"visual";v.mkdir();dump=tmp/"readback";dump.mkdir()
        p=(source/"relay_cast_panel.glb.import").read_text()
        need("gltf/embedded_image_handling=3" in p.splitlines() and "meshes/force_disable_compression=true" in p.splitlines(),
             "G26 pinned uncompressed import settings changed.")
        for name,blob in {"relay_cast_panel":raw,**controls}.items():
            (v/(name+".glb")).write_bytes(blob)
            (v/(name+".glb.import")).write_text(p.replace("relay_cast_panel.glb",name+".glb"))
        (proj/"audit.gd").write_bytes(Path(__file__).with_name("inspect_material.gd").read_bytes())
        (proj/"project.godot").write_text('config_version=5\n[application]\nconfig/name="G54 PBR material wire check"\n[rendering]\n'
                                         'renderer/rendering_method="gl_compatibility"\n')
        env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING="1",LC_ALL="C")
        for label in ("CACHE","CONFIG","DATA"):
            q=tmp/label.lower();q.mkdir();env["XDG_"+label+"_HOME"]=str(q)
        def native(*args):
            r=subprocess.run([str(exe),"--headless","--path",str(proj),*args],text=True,capture_output=True,env=env,timeout=100)
            need(r.returncode==0 and "ERROR:" not in (r.stdout+r.stderr),f"Native Godot failed {r.returncode}:\n{r.stdout}\n{r.stderr}")
            return r.stdout
        need(not (proj/".godot").exists(),"Import was not clean.")
        native("--editor","--import")
        runs=[json.loads(l.partition("=")[2]) for l in native("--script","res://audit.gd","--",str(dump)).splitlines()
              if l.startswith("G54_RESULT=")]
        need(len(runs)==1 and runs[0]["commit"]==ENGINE,"Missing exact native result.")
        result=runs[0]
        for name in ARM_NAMES:
            a=result["arms"][name]
            for role,row in a["slot_images"].items():
                if not row["present"]: continue
                leaf=row.pop("canonical_level0_dump")
                dpath=dump/leaf
                need(dpath.parent==dump and dpath.stat().st_size==2048*2048*4,"Unexpected decoded texture file.")
                rgba=np.memmap(dpath,dtype=np.uint8,mode="r",shape=(2048,2048,4))
                row["canonical_native_rgba8_level0_sha256"]=sha(dpath)
                row["native_level0_vs_pinned_source"]=compare(rgba,refs[role],role=="roughness")
                row["alpha_everywhere_255"]=bool(np.all(rgba[:,:,3]==255))
                del rgba
    def eq_role(info,role):
        d=info["slot_images"][role]
        return d["present"] and d["native_level0_vs_pinned_source"]["worst_8bit_code_error"]==0
    a,b,c=(result["arms"][n] for n in ARM_NAMES)
    w=a["wiring"]
    for arm in [a,b,c]:
        arm["gate_verdict"]="accept" if all(eq_role(arm,r) for r in refs) and (
              arm["wiring"]["roughness_channel_is_green"] and arm["wiring"]["normal_enabled"] and
              arm["finite_surface_basis"] and arm["tangent_w_is_unit_signed"]) else "reject"
    guard={
      "positive_import_channels":a["gate_verdict"]=="accept" and a["distinct_texture_resources"]==3 and
          a["triangle_count"]==108 and a["vertices"]==a["uv0_pairs"]==a["normals"]==a["tangent_scalars"]//4 and
          w["base_color_multiplier"]==[1,1,1,1] and w["roughness_factor"]==w["normal_scale"]==1 and
          w["metallic_factor"]==0 and not w["unlit"],
      "swap_fails_despite_three_same_size_textures":b["gate_verdict"]=="reject" and b["distinct_texture_resources"]==3
          and not eq_role(b,"albedo") and not eq_role(b,"roughness") and eq_role(b,"normal"),
      "missing_normal_fails_but_other_slots_exact":c["gate_verdict"]=="reject" and c["distinct_texture_resources"]==2
          and not c["slot_images"]["normal"]["present"] and eq_role(c,"albedo") and eq_role(c,"roughness"),
      "negative_control_bound_triangle_counts_match":all(arm["triangle_count"]==108 for arm in [a,b,c]),
    }
    return {"source_pin_sha256":PINS,"editor_sha256":ENGINE_SHA,
      "scope":"Actual G26 2K native imported material property and level-zero texture byte assay only. No texture sampling/lighting, color-space shader evaluation, tonemapping, normal look, VRAM, map, or on-screen verification.",
      "control_policy":"One real clean import of original and two scratch GLB copies, only material JSON mutated; binary chunk unchanged; readback in separate native process.",
      "data_roles":{"albedo":"source sRGB color, bound to native albedo; raw byte pass does not prove sRGB decoding at render time",
                    "roughness":"linear material data, only selected Green compared to pinned grayscale",
                    "normal":"tangent-space raw RGB, checked RGB, enabled flag and finite UV0/tangent attributes; no shader-space parity claim"},
      "embedded_stage":ref_readback,"native":result,"guards":guard,"passed":all(guard.values())}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("g26_visual",type=Path);p.add_argument("report",type=Path)
    p.add_argument("--godot",default="godot");c=p.parse_args()
    need(not c.report.exists(),"Use fresh evidence path.")
    r=run(c.g26_visual,c.report,Path(shutil.which(c.godot)).resolve())
    with c.report.open("x") as f:json.dump(r,f,indent=2,sort_keys=True);f.write("\n")
    print(json.dumps({"verified":r["passed"],"gates":r["guards"],"report":str(c.report)},indent=2))
    return 0 if r["passed"] else 1

if __name__=="__main__": raise SystemExit(main())
