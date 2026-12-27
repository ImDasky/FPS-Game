#!/usr/bin/env python3
"""Cold recovery of existing Map 001 D-CURB-006 R1 / D-SIDEWALK-005 R3 files.
No edits to the checkout. Needs Python 3, numpy/scipy/Pillow and gdal_translate.
Supply --donors DIR (flat CC0 provider files; repeat as needed). Optionally
use --download-cc0 to download only missing, pinned originals from Poly Haven.
Example: python3 recover_world_surfaces.py --repo . --donors scans \
    --output /tmp/map001-fresh
The new output's ready/ tree preserves repository paths; full scans and scratch
remain separate. Nothing is uploaded, promoted, graded or merged by this tool.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlparse
from urllib.request import urlopen
import numpy as np
from PIL import Image

ROOT = Path("work/map001/assets/05")
CURB = ROOT/"D-CURB-006/r1"
WALK = ROOT/"D-SIDEWALK-005/r3"
# The code and two original receipts are frozen, not the latest files by name.
PINS = {
    CURB/"evidence/r1-source-handoff.json":"97b6ea62d7bcd7c3414b76aac3418df9c0d6fc05ebcd0d24f39ed98ea22e744d",
    CURB/"evidence/source-map-intake.json":"6ab45ce3bc9385d4feeaa502286df24e79a088301972959a74381594633b09d3",
    CURB/"source/build_granite_atlas.py":"fa08893d1da2a181f4ee65bdedb1d4a2c83570a03a50f980c4abc1c737e7d61b",
    CURB/"source/author_repaired_granite.py":"0cdfa59f962f92c9e2ff8e43562978d3b8c0f50cefa7905c004b04c6dad36270",
    WALK/"evidence/r3-editable-and-source-review.json":"e98d7a1c23efd3d906dae133af2ec28e5441a92b066933f7af0617ec7c14a6c7",
    WALK/"evidence/soil-source.json":"ed84a0bb1f0848b141af0b128342261363da4f401bc311691d2ab91f7a535e8f",
    WALK/"source/bounded_soil_intake.py":"266d96a5a101810997968849094728c763140094938af28bfcfe626b37632362",
}

def digest(p):
    with p.open("rb") as f:
        h=sha256()
        for block in iter(lambda:f.read(1048576),b""): h.update(block)
    return h.hexdigest()

def require(ok, why):
    if not ok: raise ValueError(why)

def check_file(p,rec):
    require(p.is_file() and p.stat().st_size==rec["bytes"] and digest(p)==rec["sha256"],"size/SHA mismatch: "+str(p))

def load(p):return json.loads(p.read_text())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--donors",type=Path,action="append",default=[])
    ap.add_argument("--download-cc0",action="store_true")
    args=ap.parse_args()
    repo=args.repo.resolve();out=args.output.resolve()
    require(not out.exists(),"output already exists; choose an empty, new location")
    require(repo!=out and repo not in out.parents,"output must be outside checkout")
    for path,sha in PINS.items():require(digest(repo/path)==sha,"source drift: "+str(path))
    require(shutil.which("gdal_translate") is not None,"missing gdal_translate for the original 16-bit channel selection")
    require(args.donors or args.download_cc0,"supply exact donor directories or explicitly opt into CC0 download")
    out.mkdir(parents=True)
    ready=out/"ready";work=out/"scratch/granite";cache=out/"scans";cache.mkdir()
    donor_evidence=[]
    def donor(url,name,rec,asset):
        require(name==Path(name).name and urlparse(url).scheme=="https" and
                urlparse(url).netloc=="dl.polyhaven.org" and
                urlparse(url).path.startswith("/file/ph-assets/Textures/") and
                ("/"+asset+"/") in urlparse(url).path and urlparse(url).path.endswith("/"+name),
                "unexpected provider source")
        choices=[p/name for p in args.donors if (p/name).is_file()]
        if choices:
            chosen=next((p for p in choices if p.stat().st_size==rec["bytes"] and digest(p)==rec["sha256"]),None)
            require(chosen is not None,"local donor mismatch: "+name)
        elif args.download_cc0:
            chosen=cache/name
            with urlopen(url,timeout=90) as resp:
                require(urlparse(resp.geturl()).netloc=="dl.polyhaven.org","unexpected redirect")
                b=resp.read(rec["bytes"]+1)
            require(len(b)==rec["bytes"] and sha256(b).hexdigest()==rec["sha256"],"provider donor mismatch: "+name)
            chosen.write_bytes(b)
        else:raise FileNotFoundError(name)
        check_file(chosen,rec)
        donor_evidence.append(dict(filename=name,bytes=rec["bytes"],sha256=rec["sha256"],source=url))
        return chosen
    g=load(repo/CURB/"evidence/r1-source-handoff.json")
    wk=load(repo/WALK/"evidence/r3-editable-and-source-review.json")
    sf=load(repo/WALK/"evidence/soil-source.json")
    for rel in ["source/inputs","evidence","production/maps"]: (work/rel).mkdir(parents=True,exist_ok=True)
    for rel in ["evidence/source-map-intake.json","source/build_granite_atlas.py","source/author_repaired_granite.py"]:
        shutil.copyfile(repo/CURB/rel,work/rel)
    for v in load(work/"evidence/source-map-intake.json")["roles"].values():
        name=v["file"];pin=g["four_original_cc0_2k_sources"]["source/inputs/"+name]
        chosen=donor(v["source_url"],name,pin,"granite_tile_04")
        shutil.copyfile(chosen,work/"source/inputs"/name)
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
    emitted=[]
    for script in ["build_granite_atlas.py","author_repaired_granite.py"]:
        subprocess.run([sys.executable,str(work/"source"/script)],check=True,env=env)
    def release(src,rel,pin):
        check_file(src,pin)
        dst=ready/rel;dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dst);check_file(dst,pin)
        emitted.append(dict(path=str(rel),bytes=pin["bytes"],sha256=pin["sha256"]))
    for rel,rec in {**g["six_production_wavefronts"],**g["four_registered_production_source_maps"]}.items():
        release(work/rel,CURB/rel,rec)
    soil=out/"scratch/soil";soil.mkdir()
    x,y,w,h=sf["source_extent_original_px"]
    require((x,y,w,h)==(992,384,898,1528),"unexpected historic crop")
    names={"Diffuse":"soil_color.png","nor_gl":"soil_normal_gl.png","arm":"soil_orm.png","Displacement":"soil_height8.png"}
    # Replay only the original R3 crop pixels. No absent R2 survey is invented.
    for role,rec in wk["original_pbr"].items():
        chosen=donor(rec["url"],rec["filename"],rec,"brown_mud")
        with Image.open(chosen) as im:
            require(im.size==(2048,2048),"wrong source dimensions")
            cropped=im.crop((x,y,x+w,y+h))
        if role=="Displacement":require(cropped.mode=="L","wrong historic soil depth precision")
        else:cropped=cropped.convert("RGB")
        if role=="arm":
            a=np.array(cropped);a[:,:,2]=0;cropped=Image.fromarray(a)
        name=names[role];f=soil/name;cropped.save(f,compress_level=7)
        with Image.open(f) as check: require(np.array_equal(np.array(cropped),np.array(check)),"pixel round trip")
        release(f,WALK/"source/maps"/name,wk["crop_pngs"][name])
    require(len(emitted)==14 and len(donor_evidence)==8,"incomplete replay")
    receipt={"status":"byte-identical asset restoration; no integration or visual approval implied",
             "basis_commit":"32f4bb0328599ca4488195dfbf4dc8b97d6d36f6",
             "sources_licensed":"Granite Tile 04 and Brown Mud, original Poly Haven CC0 source records; previous project authoring retained.",
             "source_pins":{str(k):v for k,v in PINS.items()},
             "provider_inputs":donor_evidence,"recovered_files":emitted,
             "limits":"No R2 granite or R2 soil-selection survey reconstruction; no metadata-only stand-in, Godot or GPU validation in this script."}
    (out/"result.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print("Verified %s bytes across %s historic output files; %s"%(sum(e["bytes"]for e in emitted),len(emitted),out/"result.json"))
if __name__=="__main__":main()
