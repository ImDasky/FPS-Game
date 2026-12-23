#!/usr/bin/env python3
"""Prove exact external render textures match pinned GLB images and no protected texel changed."""
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import numpy as np
stock,finish,report=(Path(v).resolve() for v in sys.argv[1:])
g62=Path(__file__).resolve().parents[1]/"g62"
s=importlib.util.spec_from_file_location("g62",g62/"manufacture.py")
g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
pins=json.loads((finish/"manufacture.json").read_text())
pb=(g62/"profile.json").read_bytes()
g.need(g.h(pb)==pins["profile_sha256"]=="13091aa718fed98bc6ec3d9f091dae71ed5e3ca2623dfdc80e988bb530edb9c1","Changed material response profile.")
p=json.loads(pb)
for fn,d in g.PINS.items():g.need(g.h((stock/fn).read_bytes())==d,"Changed dry source.")
cand=(finish/"relay_cast_panel_g62.glb").read_bytes()
g.need(g.h(cand)==pins["candidate_sha256"]=="39c8d1fcf75f32eb0e30fdf68ed93219c150eac554de68ab9e14384ca1a61177","Changed candidate source.")
sm,sb=g.unpack((stock/"relay_cast_panel.glb").read_bytes());cm,cb=g.unpack(cand)
def slots(m,b):
    mat=g.material(m);pbr=mat["pbrMetallicRoughness"]
    out={}
    for role,v in [( "basecolor",pbr["baseColorTexture"]),("roughness",pbr["metallicRoughnessTexture"]),("normal",mat["normalTexture"])]:
        idx=m["images"][m["textures"][v["index"]]["source"]]["bufferView"]
        out[role]=(idx,g.view(m,b,idx))
    return out
hs=slots(sm,sb);hc=slots(cm,cb)
simg={k:g.get_image(stock/"maps"/(k+".png")) for k in hs}
cimg={k:g.get_image(finish/"maps"/(k+".png")) for k in hc}
for k in hs:
    g.need(hs[k][0]==hc[k][0],"Material resource reference moved.")
    h0,h1=[g.get_image(BytesIO(d[k][1])) for d in (hs,hc)]
    a,b=simg[k],cimg[k]
    if k=="roughness":a,b,h0,h1=a[:,:,1],b[:,:,1],h0[:,:,1],h1[:,:,1]
    g.need(np.array_equal(a,h0) and np.array_equal(b,h1),"Rendered map differs from portable asset.")
g.need(hs["normal"][1]==hc["normal"][1] and np.array_equal(simg["normal"],cimg["normal"]),"Source normal changed.")
changed_views={hs[k][0] for k in ("basecolor","roughness")}
safe_views=[i for i in range(len(sm["bufferViews"])) if i not in changed_views]
g.need(all(g.view(sm,sb,i)==g.view(cm,cb,i) for i in safe_views),"Unexpected source buffers changed.")
mi=sm["materials"].index(g.material(sm))
prim,=[u for m in sm["meshes"] for u in m["primitives"] if u["material"]==mi]
ar=prim["attributes"]; xyz=g.attr(sm,sb,ar["POSITION"])
cover,world,nz,_,_=g.raster(g.attr(sm,sb,ar["TEXCOORD_0"]),xyz,g.attr(sm,sb,ar["NORMAL"])[:,2],
                           g.attr(sm,sb,prim["indices"]).reshape(-1,3),p["resolution_px"])
u,f,eligibility=g.fields(cover,world,nz,(xyz.min(0),xyz.max(0)),p,p["source_x_m"])
b_any=(simg["basecolor"]!=cimg["basecolor"]).any(axis=2)
r_any=(simg["roughness"]!=cimg["roughness"]).any(axis=2)
b_out=int(np.sum(b_any&cover&(u<=1e-5)));r_out=int(np.sum(r_any&cover&(f<=1e-5)))
protected=cover&~eligibility
if b_out or r_out or np.any((b_any|r_any)&protected):raise ValueError("Readback shows changed protected normal/back/dry region.")
proof=dict(registered_valid_texels=int(cover.sum()),protected_ineligible_texels=int(protected.sum()),
           protected_texels_changed=0,dry_albedo_outside_active_source_changed=b_out,
           dry_roughness_outside_active_source_changed=r_out,
           all_render_maps_match_pinned_portable_asset=True,normal_bytes_exact=True,
           protected_binary_view_count=len(safe_views),protected_binary_views_exact=True,
           rendered_inputs_sha256={k:g.h((finish/"maps"/(k+".png")).read_bytes()) for k in hc},
           scope="Direct CPU decoded sample/material evidence; independent in-engine radiance comparison is separate.")
report.write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
print(json.dumps(proof,indent=2))
