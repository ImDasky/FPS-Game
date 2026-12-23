#!/usr/bin/env python3
"""One G26 geometry-anchored wet/dry optional material. All outputs in a new private destination."""
import argparse
from copy import deepcopy
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shutil
import struct

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

PINS={
 "relay_cast_panel.glb":"62a209344756bc718aa031651e555553c255c849584a8e13efb310b78e9e3651",
 "maps/basecolor.png":"0b8a88262946861f6172d3c9f43c752bb08a6aa12b652ddcf94b306d1bcfe1d2",
 "maps/roughness.png":"f814db0ba09d84c8a2d5f994672c603309063e41c52fe1224bbdbbc5a6cabc35",
 "maps/normal.png":"dd87f3ef147492794e8cc64d2ae56a851e699a1eed40a0de2609eb5aca63277d",
}
MAT="Relay05_Stock_Cast_ProceduralBake"

def need(x,msg):
    if not x: raise ValueError(msg)

def h(a):return hashlib.sha256(a).hexdigest()

def unpack(raw):
    a,v,sz,j,tag=struct.unpack_from("<4sIII4s",raw)
    need((a,v,sz,tag)==(b"glTF",2,len(raw),b"JSON"),"Not G26 format.")
    length,tag=struct.unpack_from("<I4s",raw,20+j)
    need(tag==b"BIN\0" and 28+j+length==len(raw),"Changed GLB BIN.")
    return json.loads(raw[20:20+j]),raw[28+j:]

def pack(meta,b):
    j=json.dumps(meta,ensure_ascii=False,separators=(",",":")).encode()
    j+=b" "*(-len(j)%4)
    return struct.pack("<4sIII4s",b"glTF",2,28+len(j)+len(b),len(j),b"JSON")+j+struct.pack("<I4s",len(b),b"BIN\0")+b

def view(t,b,v):
    r=t["bufferViews"][v]; start=r.get("byteOffset",0); end=start+r["byteLength"]
    need(r["buffer"]==0 and 0<=start<end<=len(b),"Invalid pinned bufferView.")
    return b[start:end]

def attr(t,b,i):
    a=t["accessors"][i]; vr=t["bufferViews"][a["bufferView"]]
    need("sparse" not in a and "byteStride" not in vr,"Unexpected G26 accessor layout.")
    typ={5126:"<f4",5123:"<u2",5125:"<u4"}[a["componentType"]]
    dim={"VEC2":2,"VEC3":3,"VEC4":4,"SCALAR":1}[a["type"]]
    return np.frombuffer(view(t,b,a["bufferView"]),typ,a["count"]*dim,a.get("byteOffset",0)).reshape(a["count"],dim)

def png(a):
    f=BytesIO();Image.fromarray(a).save(f,format="PNG",compress_level=6);return f.getvalue()

def get_image(src):
    with Image.open(src) as im:return np.asarray(im.convert("RGB")).copy()

def material(m):
    return next(r for r in m["materials"] if r["name"]==MAT)

def raster(uv,xyz,nz,ix,n):
    covered=np.zeros((n,n),bool)
    pos=np.zeros((n,n,3),np.float32)
    normal_z=np.zeros((n,n),np.float32)
    overlap_max=0.; tiny=0
    for ids in ix:
        q=uv[ids].astype(np.float64)*n-.5
        x0,y0=np.maximum(0,np.ceil(q.min(axis=0)-1e-8)).astype(int)
        x1,y1=np.minimum(n-1,np.floor(q.max(axis=0)+1e-8)).astype(int)
        if x1<x0 or y1<y0: tiny+=1;continue
        a,b,c=q;u=b-a;v=c-a;det=u[0]*v[1]-u[1]*v[0]
        need(abs(det)>1e-8,"Degenerate stock UV triangle.")
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        qb=((X-a[0])*v[1]-(Y-a[1])*v[0])/det
        qc=(u[0]*(Y-a[1])-u[1]*(X-a[0]))/det
        qa=1-qb-qc
        valid=(qa>=-1e-8)&(qb>=-1e-8)&(qc>=-1e-8)
        W=np.stack([qa[valid],qb[valid],qc[valid]],axis=1)
        py,px=Y[valid],X[valid]
        p=W@xyz[ids]
        hit=covered[py,px]
        if hit.any():
            overlap_max=max(overlap_max,float(np.linalg.norm(pos[py[hit],px[hit]]-p[hit],axis=1).max()))
        covered[py,px]=True;pos[py,px]=p;normal_z[py,px]=W@nz[ids]
    need(overlap_max<=5e-5 and covered.any(),"Unexpected UV overlap between physical faces.")
    return covered,pos,normal_z,overlap_max,tiny

def smooth(x):
    g=np.clip(x,0,1);return g*g*(3-2*g)

def fields(c,p,nz,box,profile,source_x):
    if source_x is None:
        return np.zeros(c.shape,np.float32),np.zeros(c.shape,np.float32),np.zeros(c.shape,bool)
    lo,hi=box
    x=p[...,0];drop=hi[1]-p[...,1]
    well=c&(p[...,2]>=profile["front_min_z_m"])&(nz>=profile["front_normal_min_z"])&(drop>=-2e-6)&(drop<=profile["max_drop_m"])
    well &= (x>=lo[0]+profile["dry_margin_near_panel_ends_m"])&(x<=hi[0]-profile["dry_margin_near_panel_ends_m"])
    wdrop=np.clip(drop,0,profile["max_drop_m"])
    # Direction is defined in metres along gravity, not UV rows. Scale/response values are artistic hypotheses.
    track=source_x+.0065*np.sin(wdrop*15.4)+.003*np.sin(wdrop*41.7)
    width=.012+.022*smooth(wdrop/.19)
    ratio=np.abs(x-track)/width
    spread=(1-smooth((ratio-.12)/2.05))*np.exp(-.46*ratio*ratio)
    variation=.92+.045*np.sin(390*(x-source_x)+107*wdrop)+.035*np.sin(288*wdrop-119*x)
    stop=1-smooth((wdrop-profile["taper_tail_start_m"])/(profile["max_drop_m"]-profile["taper_tail_start_m"]))
    uptake=well*spread*stop*np.exp(-1.35*wdrop)*variation
    narrow=np.exp(-.5*((x-track)/(.011+.004*smooth(wdrop/.13)))**2)
    thin=well*narrow*(1-smooth(wdrop/profile["film_fade_end_m"]))*(.86+.09*np.sin(239*wdrop))
    return uptake.astype(np.float32),thin.astype(np.float32),well

def linear(x):
    u=x.astype(np.float32)/255
    return np.where(u<=.04045,u/12.92,((u+.055)/1.055)**2.4)

def srgb(x):
    return np.rint(255*np.where(x<.0031308,12.92*x,1.055*np.maximum(x,0)**(1/2.4)-.055)).clip(0,255).astype(np.uint8)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("source",type=Path);ap.add_argument("out",type=Path);a=ap.parse_args()
    for f,d in PINS.items(): need(h((a.source/f).read_bytes())==d,"G26 input changed: "+f)
    prof=Path(__file__).with_name("profile.json")
    p=json.loads(prof.read_text());n=p["resolution_px"]
    a.out.mkdir(parents=True,exist_ok=False);mp=a.out/"maps";mp.mkdir()
    meta,data=unpack((a.source/"relay_cast_panel.glb").read_bytes()); mat=material(meta)
    pbr=mat["pbrMetallicRoughness"]
    mi=meta["materials"].index(mat)
    q=[q for m in meta["meshes"] for q in m["primitives"] if q["material"]==mi]
    need(len(q)==1,"Target not unique.")
    q=q[0];A=q["attributes"]
    xyz=attr(meta,data,A["POSITION"]);nz=attr(meta,data,A["NORMAL"])[:,2]
    uv=attr(meta,data,A["TEXCOORD_0"])
    ix=attr(meta,data,q["indices"]).reshape(-1,3)
    need(ix.shape==(108,3) and len(xyz)==156,"Changed G26 body.")
    box=xyz.min(0),xyz.max(0)
    c,world,normal,overlap,tiny=raster(uv,xyz,nz,ix,n)
    u,f,well=fields(c,world,normal,box,p,p["source_x_m"])
    uu,ff,_=fields(c,world,normal,box,p,p["source_x_m"]+p["shift_test_m"])
    off_u,off_f,_=fields(c,world,normal,box,p,None)
    def cx(field):return float((world[...,0]*field).sum(dtype=np.float64)/field.sum(dtype=np.float64))
    delta=cx(uu)-cx(u)
    need(u.max()>.5 and f.max()>.5 and not off_u.any() and not off_f.any(), "Causal or source-off gate.")
    need(abs(delta-p["shift_test_m"])<.018 and not u[~well].any() and not f[~well].any(), "Flow support or moved-source gate.")
    actual_u=u.copy();actual_f=f.copy()
    dis,near=distance_transform_edt(~c,return_indices=True)
    gutters=(~c)&(dis<=p["uv_padding_px"])
    u[gutters]=u[near[0][gutters],near[1][gutters]]
    f[gutters]=f[near[0][gutters],near[1][gutters]]
    del dis,near
    stock=get_image(a.source/"maps/basecolor.png");rstock=get_image(a.source/"maps/roughness.png")[:,:,0].copy()
    base=stock.copy(); rough=rstock.copy()
    mod=u>1e-5; thin=f>1e-5
    base[mod]=srgb(linear(stock[mod])*(1-p["pigment_max_linear_attenuation"]*u[mod,None]))
    r0=rstock[thin].astype(np.float32)/255
    rough[thin]=np.rint(255*np.minimum(r0,np.maximum(p["roughness_floor"],r0-f[thin]*p["effective_roughness_max_reduction"]))).astype(np.uint8)
    need(np.array_equal(base[~mod],stock[~mod]) and np.array_equal(rough[~thin],rstock[~thin]),"Dry support changed.")
    need(np.all(base<=stock) and np.all(rough<=rstock) and not np.any(np.any(base!=stock,axis=2)&c&~well) and not np.any((rough!=rstock)&c&~well),"Material sign or protected area drift.")
    (mp/"basecolor.png").write_bytes(png(base))
    (mp/"roughness.png").write_bytes(png(np.repeat(rough[:,:,None],3,axis=2)))
    shutil.copyfile(a.source/"maps/normal.png",mp/"normal.png")
    (mp/"uptake-mask.png").write_bytes(png(np.rint(255*u).astype(np.uint8)))
    (mp/"film-mask.png").write_bytes(png(np.rint(255*f).astype(np.uint8)))
    def im_view(slot):
        index=meta["textures"][slot["index"]]["source"];return meta["images"][index]["bufferView"]
    bv=im_view(pbr["baseColorTexture"]);rv=im_view(pbr["metallicRoughnessTexture"]);nv=im_view(mat["normalTexture"])
    packed=get_image(BytesIO(view(meta,data,rv)));packed[:,:,1]=rough
    # Only image bufferViews change; original binary vertices, indices, UVs, tangents and normal PNG remain byte-equal.
    meta_new=deepcopy(meta);new=bytearray();repl={bv:png(base),rv:png(packed)}
    prev=0
    for i,dsc in sorted(enumerate(meta["bufferViews"]),key=lambda kv:kv[1].get("byteOffset",0)):
        off=dsc.get("byteOffset",0)
        need(off>=prev,"Unexpected overlapping G26 bufferViews.")
        prev=off+dsc["byteLength"]
        new+=b"\0"*(-len(new)%4)
        sl=repl[i] if i in repl else view(meta,data,i)
        dst=meta_new["bufferViews"][i]
        dst["byteOffset"]=len(new);dst["byteLength"]=len(sl)
        new+=sl
    new+=b"\0"*(-len(new)%4);meta_new["buffers"][0]["byteLength"]=len(new)
    candidate=pack(meta_new,bytes(new))
    cm,cb=unpack(candidate)
    nonimage_match=all(view(meta,data,i)==view(cm,cb,i) for i in range(len(meta["bufferViews"])) if i not in repl)
    need(nonimage_match and view(meta,data,nv)==view(cm,cb,nv),"Geometry/UV/normal transfer changed.")
    wrong=deepcopy(meta_new);pbr_bad=material(wrong)["pbrMetallicRoughness"];pbr_bad["metallicRoughnessTexture"]["index"]=pbr_bad["baseColorTexture"]["index"]
    negative=pack(wrong,bytes(new));need(unpack(negative)[1]==cb,"Negative changed binary contents.")
    (a.out/"relay_cast_panel_g62.glb").write_bytes(candidate)
    (a.out/"wrong_roughness_HOLD.glb").write_bytes(negative)
    hot=actual_u>.05
    cold=(actual_f>.05)
    def span(mask):
        q=world[mask]
        return [q.min(0).tolist(),q.max(0).tolist()]
    r={"profile":p,"profile_sha256":h(prof.read_bytes()),"pins":PINS,"vertices":156,"triangles":108,"unchanged_all_nonmodified_view_bytes":nonimage_match,
       "original_panel_world_bounds_m":[box[0].tolist(),box[1].tolist()],
       "uv_covered_texels":int(c.sum()),"uv_raster_max_overlap_world_delta_m":overlap,"subtexel_triangles":tiny,
       "source_off_exact_zero":bool(not off_u.any() and not off_f.any()),"moved_source_centroid_delta_m":delta,
       "uptake_surface_mask_gt_005_world_bbox_m":span(hot),"film_surface_mask_gt_005_world_bbox_m":span(cold),
       "uptake_surface_texels":int(hot.sum()),"film_surface_texels":int(cold.sum()),
       "changed_base_surface_texels":int((np.any(base!=stock,axis=2)&c).sum()),
       "changed_roughness_surface_texels":int(((rough!=rstock)&c).sum()),"max_roughness_code_reduction":int(np.max(rstock-rough)),
       "max_srgb_code_reduction":int(np.max(stock-base)),"dry_surface_pixels_outside_eligibility_exact":True,
       "normal_source_png_exact":h((mp/"normal.png").read_bytes())==PINS["maps/normal.png"],
       "candidate_sha256":h(candidate),"negative_sha256":h(negative),"candidate_bytes":len(candidate),
       "scope":"Artist-defined geometry-registered wash-down hypothesis. Stock mesh/UVs/geometry/normal map retained. No calibrated material, actual wetness simulation, game adoption, or scene edits."}
    (a.out/"manufacture.json").write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print(json.dumps(r,indent=2,sort_keys=True))

if __name__=="__main__": main()
