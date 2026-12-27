#!/usr/bin/env python3
"""Build and independently verify ONLY the two revised runtime resources; preserve all R1 files.
python3 source/build_from_r1.py --r1 ../r1 --out /tmp/granite-revision-new
Requires the byte-verified archived R1 source, all its production OBJ/PNGs, Python3,
NumPy and Pillow. The second-cold-replay helper can recover any missing R1 binaries.
"""
import argparse,hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
NEW={"OldWorkedGranite-Near.obj":(3257266,"178da6823e86186d1a831be6836027e11a541fbfe597f6b40cf0bb472b2c55ef"),
     "OldWorkedGranite-Far.obj":(827765,"a23074ac7c19bb2976c10b03455a339b299386a4db0f749d3139d563a6ff0b34")}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ck(p,n,h):
    if not p.is_file() or p.stat().st_size!=n or sha(p)!=h:raise ValueError("source or output mismatch: "+str(p))
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--r1",type=Path,required=True);ap.add_argument("--out",type=Path,required=True);a=ap.parse_args()
    root=a.r1.resolve();dest=a.out.resolve();our=Path(__file__).resolve().parents[1]
    if dest.exists() or root==dest or root in dest.parents or our==dest or our in dest.parents:raise FileExistsError("choose a new output folder outside R1/R3")
    old=root/"evidence/r1-source-handoff.json";ck(old,8057,"97b6ea62d7bcd7c3414b76aac3418df9c0d6fc05ebcd0d24f39ed98ea22e744d")
    j=json.loads(old.read_text());atlas="evidence/registered-original-granite-atlas.json"
    for rel,v in {atlas:j["compact_editable_and_validation"][atlas],**j["four_registered_production_source_maps"],**j["six_production_wavefronts"]}.items():
        ck(root/rel,v["bytes"],v["sha256"])
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
    with tempfile.TemporaryDirectory(prefix="curb-front-build-")as tmp:
        t=Path(tmp);(t/"source").mkdir();(t/"evidence").mkdir();(t/"production/maps").mkdir(parents=True)
        shutil.copy2(root/atlas,t/atlas);shutil.copy2(root/"production/maps/HeightSource.png",t/"production/maps/HeightSource.png")
        shutil.copy2(our/"source/author_repaired_granite.py",t/"source/author_repaired_granite.py")
        subprocess.run([sys.executable,str(t/"source/author_repaired_granite.py")],check=True,env=env)
        subprocess.run([sys.executable,str(our/"tests/verify_front_metric.py"),"--base",str(root),"--candidate",str(t),"--output",str(t/"evidence/checked-front-density.json")],check=True,env=env)
        for n,(size,h)in NEW.items():ck(t/"production"/n,size,h)
        dest.mkdir(parents=True);(dest/"production").mkdir();(dest/"evidence").mkdir()
        for n in NEW:shutil.copy2(t/"production"/n,dest/"production"/n)
        for n in ["actual-parametric-geometry.json","checked-front-density.json"]:shutil.copy2(t/"evidence"/n,dest/"evidence"/n)
    print("Two verified original-geometry replacements; R1 repair, joints, maps and collision are shared, not re-exported.")
if __name__=="__main__":main()
