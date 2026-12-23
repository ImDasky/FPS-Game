#!/usr/bin/env python3
"""Independently evaluate the fixed G62 laws with no source; keep the exact stock RGB carrier bytes."""
import hashlib
import importlib.util
import json
import sys
import shutil
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np

stock,finish,out=(Path(i).resolve() for i in sys.argv[1:])
g62=Path(__file__).resolve().parents[1]/"g62"
spec=importlib.util.spec_from_file_location("g62_transfer",g62/"manufacture.py")
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
for filename,digest in g.PINS.items():
    g.need(g.h((stock/filename).read_bytes())==digest,"Stock pin changed.")
pbytes=(g62/"profile.json").read_bytes();p=json.loads(pbytes)
g.need(g.h(pbytes)=="13091aa718fed98bc6ec3d9f091dae71ed5e3ca2623dfdc80e988bb530edb9c1","Changed G62 physical settings.")
g.need(g.h((finish/"relay_cast_panel_g62.glb").read_bytes())=="39c8d1fcf75f32eb0e30fdf68ed93219c150eac554de68ab9e14384ca1a61177","Candidate drifted.")
meta,data=g.unpack((stock/"relay_cast_panel.glb").read_bytes())
mi=meta["materials"].index(g.material(meta))
primitive,=[u for m in meta["meshes"] for u in m["primitives"] if u["material"]==mi]
a=primitive["attributes"]; xyz=g.attr(meta,data,a["POSITION"]); uv=g.attr(meta,data,a["TEXCOORD_0"])
c,world,normal,_,_=g.raster(uv,xyz,g.attr(meta,data,a["NORMAL"])[:,2],g.attr(meta,data,primitive["indices"]).reshape(-1,3),p["resolution_px"])
u,f,support=g.fields(c,world,normal,(xyz.min(0),xyz.max(0)),p,None)
base=g.get_image(stock/"maps/basecolor.png"); rr=g.get_image(stock/"maps/roughness.png")
calculated=g.srgb(g.linear(base)*(1-p["pigment_max_linear_attenuation"]*u[...,None]))
r0=rr[...,0].astype(np.float32)/255
r=np.rint(255*np.minimum(r0,np.maximum(p["roughness_floor"],r0-p["effective_roughness_max_reduction"]*f))).astype(np.uint8)
g.need(not u.any() and not f.any() and not support.any() and np.array_equal(calculated,base) and np.array_equal(r,rr[...,0]),"Off calculation not exactly stock.")
out.mkdir(parents=True,exist_ok=False)
for name in ("basecolor","roughness","normal"):
    shutil.copyfile(stock/"maps"/(name+".png"),out/(name+".png"))
(out/"off.json").write_text(json.dumps(dict(source_x_m=None,zero_field_texels=int(u.size),exact_after_laws=True,valid_covered_texels=int(c.sum()),map_sha256={p.name:g.h(p.read_bytes()) for p in sorted(out.glob("*.png"))}),indent=2)+"\n")
