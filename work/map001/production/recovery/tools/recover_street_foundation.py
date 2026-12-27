#!/usr/bin/env python3
"""Restore 6 Map001 foundational GLBs and cold-test the 3-bay receiving fixture.
Offline. Requires the project checkout at the named revision, both original
owner archives, and four exact CC0 Medieval Blocks 05 PNGs. Requires Blender
4.3.2, Godot 4.8, Python, Pillow, NumPy, SciPy. Nothing in the checkout is
modified. No Git/LFS write, grade, gameplay, or target GPU assertion.
"""
import argparse,hashlib,io,json,os,shutil,subprocess,sys,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
BASIS="32f4bb0328599ca4488195dfbf4dc8b97d6d36f6"
SOURCE={"curb_lod":["D-CURB-001/revision-r2/production/curb_lod.gd","5c5a7324c8e13ba08ea6e072d48739db83ea28626be974bc24f291afc4b7ea27"],"curb_joint":["D-CURB-001/revision-r2/production/MAT_URB_Curb_Joint.tres","9524a987da4843106e2bbecbe86b78bb963c167c95899c6db1d682b246a8a443"],"curb_scene":["D-CURB-001/revision-r2/production/D-CURB-001.tscn","5368585b69040e204015b23909a0e52c1a756a38ae0fedfb5348e64d9802f446"],"stone_atlas":["D-CURB-001/revision-r2/source/build_stone_atlas.py","34b1e44f93114e1b800ebfb5171f6f0644ac7cf4d18f98ced898e88a1e301613"],"curb_mesh":["D-CURB-001/revision-r2/source/build_curb.py","9517dbcece5e7a201b73536f6d69cfdac0aa99e419f46622cbc8bbe828a04f54"],"curb_mat":["D-CURB-001/revision-r2/production/MAT_URB_Curb_Limestone.tres","3c3b57b17e7b5e964e17575efd0b0192e3e26b55a9ce83c7a5e222166b1925c4"],"sw_lod":["D-SIDEWALK-001/revision-r2/production/sidewalk_lod.gd","5a5e06add2821226697581cafc0d42da927a6945f8e9cff8119ec01f2d7ea059"],"sw_joint":["D-SIDEWALK-001/production/MAT_URB_Sidewalk_Joint.tres","9524a987da4843106e2bbecbe86b78bb963c167c95899c6db1d682b246a8a443"],"sw_mat":["D-SIDEWALK-001/production/MAT_URB_Sidewalk_ConcreteShared.tres","9835969d68e3fa06de4c43123b7a828e0b1b072c078f2640fd0b9203097b5a2f"],"sw_scene":["D-SIDEWALK-001/revision-r2/production/D-SIDEWALK-001.tscn","b6fde944320761accd1a1b9e2eb8d62f45d06b6025eb2a306e646f0aa896c2f3"],"sw_projection":["D-SIDEWALK-001/revision-r4/source/correct_editable_projection.py","2e2a5fa8b9e242af856089a045aa355a53a93b968fcf1defaac4859595e99e37"],"sw_mesh":["D-SIDEWALK-001/revision-r3/source/build_sidewalk.py","f71b217d7e9470956fbedd73735702c599abdf4ed698c16930dba3d9817a2603"],"road_lod":["D-ROAD-001/revision-r2/production/road_lod.gd","70309a0c634102b3cdd5e5237bfb34370dbcfba24e8ed130f3e5f2fec5cb483a"],"road_normal":["D-ROAD-001/revision-r4/source/equalize_existing_material.py","e1d6f492f5ccc520a47400e9a5ef9a3c92bb8b722c8fc8d219a746a8b0ee65b0"],"road_scene":["D-ROAD-001/revision-r2/production/D-ROAD-001.tscn","09352760738ee8603858671c1b20de4440c5e6ad8bd45a3f9dad5bf62fc280ea"],"road_detail":["D-ROAD-001/revision-r4/production/MAT_URB_AsphaltDetail.tres","3f1c54b32a0bd674415de8730b95cb1e3f0bbaf89362bfb37ffc0b37448f9d94"],"road_mesh":["D-ROAD-001/revision-r3/source/build_runtime_near_patch.py","0aea9d97c4df2a9dd109ff3903fc689a34f4356692e959e39e3fa5a5be7e2898"],"integration_test":["D-ROAD-001/revision-r4/native-composite/project/verify_street_assembly.gd","604dc0d157592f8036f9542039615074ab917d9b8e599e48188d1d7ca728cf28"]}
MESHES={"D-CURB-001-Far.glb":[69036,"6e24ed9f51ead7c26187c18f67013d031be60261a2c8a11cd4d1d2b490f0cd4a"],"D-CURB-001-Near.glb":[193080,"90b63bee409d679dc0d2730d2d004ef04f9820d6a22785b297a5ec9495a3c23d"],"D-ROAD-001-Far.glb":[52024,"7532b0021cd550c4bd0a33b5c48a186ce62def0fc7c45edf245a9330195ffcf6"],"D-ROAD-001-Near.glb":[344216,"a4320230e323d5580c97fc4167abca3a55bd941282fc0f79c97b864aa2b2e98c"],"D-SIDEWALK-001-Far.glb":[99820,"b910a0ce5a396cbe7cde9d10caa74a661e115c63825852fb8f23ca10a838ab75"],"D-SIDEWALK-001-Near.glb":[282472,"412bb670a4c22031628e0ada59b80142c8d0cfca89e2319d23be06cf88eb6e66"]}
LIMESTONE={"medieval_blocks_05_ao_2k.png":[3696961,"b95f07ba0d85ee1c3abcb8960957da2f455c64df1d1a17fffc73b3a86c959266"],"medieval_blocks_05_diff_2k.png":[7692153,"a20187c2167708c3ec780db03e54c1e951a880f843198599fe69adb8f15e014e"],"medieval_blocks_05_nor_gl_2k.png":[8126790,"aa305968b44064d9fcbb2b0b95fdb9b10c63b278238c4a8e5fc8a9ddb86b7298"],"medieval_blocks_05_rough_2k.png":[7290947,"83f1a3ff250dd8d3d45fcb0b104efb70d4639a7031d0aab6a4ae52cdefdb6a06"]}
TEXTURES={"TEX_URB_Concrete_Cast_001_AO.png":[2787267,"ef97602421c7ab47d15be5c9e80586b927c69b8800ff098e42aea3da88885b25"],"TEX_URB_Concrete_Cast_001_BaseColor.png":[9022503,"36a1a1ae05b7f6f7021b89a6a5f89d990e6eb395e922ce9d076397b55e15e142"],"TEX_URB_Concrete_Cast_001_NormalGL.png":[9460920,"9248761505af800b948f4c654246a432711903379d24e096d244ce3a4b791bab"],"TEX_URB_Concrete_Cast_001_Roughness.png":[2604952,"997f26f4e6ac9ae580ba6e517f9dd4989f1fc52d955fd48b5b2f910f9b6f36a5"],"TEX_URB_Curb_Limestone_001_AO.png":[505415,"4089e5d21d6f1f821f8cb283ee5dd20608c9524d865e20c1333201a2d367dc3e"],"TEX_URB_Curb_Limestone_001_Base.png":[1676932,"91d71147d14beb6b22f33ce7f65ed8c99edc5fdb8711f1ca262c827e2441802c"],"TEX_URB_Curb_Limestone_001_NormalGL.png":[1557687,"319d738681a03daa2f0202decd999946f4248ed8eaf5261173367beec5ac233e"],"TEX_URB_Curb_Limestone_001_Roughness.png":[344157,"4f105e8253502925ff3cea1e7a778734c2e3126b58f4f6ccae49433ba759dcb5"]}
ROAD=(229173521,"0175f12120978219d8491a3db524589c85b21025bfc15698547c317e2727ff48")
CONCRETE=(186011739,"f2b45a5deab924c647a07a199b09a456a6a4eb2d6d81ad20313ed25dca941861")
def req(b,m):
    if not b:raise ValueError(str(m))
def checksum(p):
    h=hashlib.sha256()
    with p.open("rb")as f:
        for b in iter(lambda:f.read(1048576),b""):h.update(b)
    return h.hexdigest()
def check(p,rec):
    req(p.is_file() and p.stat().st_size==rec[0] and checksum(p)==rec[1],"size/SHA mismatch: "+str(p))
def copy(p,q):
    q.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,q)
def extract(z,name,p):
    p.parent.mkdir(exist_ok=True,parents=True)
    with z.open(name)as a,p.open("wb")as b:shutil.copyfileobj(a,b,1048576)
def main():
    a=argparse.ArgumentParser(description=__doc__)
    for name in ["repo","output","road-original","concrete-original","limestone"]:a.add_argument("--"+name,required=True,type=Path)
    opt=a.parse_args();repo=opt.repo.resolve();out=opt.output.resolve();root=repo/"work/map001/assets/05"
    req(not out.exists() and out!=repo and repo not in out.parents,"output must be new and outside the checkout")
    for v in [("blender",["--version"],"Blender 4.3.2"),("godot",["--version"],"4.8.stable")]:
        req(v[2] in subprocess.check_output([v[0],*v[1]],text=True),v[0]+" version does not match pinned run")
    check(opt.road_original,ROAD);check(opt.concrete_original,CONCRETE)
    for n,x in LIMESTONE.items():check(opt.limestone/n,x)
    for rel,h in SOURCE.values():req(checksum(root/rel)==h,"source drift: "+rel)
    out.mkdir(parents=True);out_fixture=out/"native";out_fixture.mkdir();logs=out/"reports";logs.mkdir()
    tmp=out/"editable";r=tmp/"RoadRevision";s=tmp/"WalkRevision";c=tmp/"CurbRevision"
    for b in [r,s,c]:
        for x in ["source","production/textures","evidence"]:(b/x).mkdir(parents=True)
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",GODOT_SILENCE_ROOT_WARNING="1")
    home=out/"private-runtime-home";home.mkdir()
    env.update(HOME=str(home),XDG_DATA_HOME=str(home/"data"),XDG_CONFIG_HOME=str(home/"config"),XDG_CACHE_HOME=str(home/"cache"))
    def source(key,dest):
        rel,h=SOURCE[key];t=dest/Path(rel).name;copy(root/rel,t);return t
    def run(cmd,log,timeout=180):
        with (logs/(log+".txt")).open("wb")as f:
            proc=subprocess.run([str(x)for x in cmd],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=timeout)
        req(proc.returncode==0,log+" failed (see "+str(logs)+")")
    def build(key,dest):run(["blender","-b","-t","2","--python-exit-code","1","--python",source(key,dest/"source")],key)
    for n in LIMESTONE:copy(opt.limestone/n,c/"limestone-donor"/n)
    run([sys.executable,source("stone_atlas",c/"source")],"stone-atlas")
    with zipfile.ZipFile(opt.concrete_original)as z:
        req(z.testzip() is None,"concrete original CRC")
        for n in TEXTURES:
            if "Concrete_Cast" in n:extract(z,"production/textures/"+n,c/"production/textures"/n)
        h=z.read("maps/TEX_URB_Concrete_Cast_001_HeightSource16.png")
        req(hashlib.sha256(h).hexdigest()=="e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508","original height mismatch")
        im=np.asarray(Image.open(io.BytesIO(h)));req(im.shape==(2048,2048) and im.dtype==np.uint16,"expected 16-bit 2K field")
        np.save(s/"source/registered-height.npy",im.astype(np.float32)/65535.)
    for n,rec in TEXTURES.items():
        check(c/"production/textures"/n,rec);copy(c/"production/textures"/n,out_fixture/"textures"/n)
        if "Concrete_Cast" in n:copy(c/"production/textures"/n,s/"production/textures"/n)
    with zipfile.ZipFile(opt.road_original)as z:
        req(z.testzip() is None,"road original CRC")
        extract(z,"source/D-ROAD-001-Editable.blend",tmp/"D-ROAD-001/source/D-ROAD-001-Editable.blend")
        for n in ["height-original.npy","height-filtered.npy"]:extract(z,"source/"+n,r/"source"/n)
        extract(z,"production/D-ROAD-001-Far.glb",r/"production/D-ROAD-001-Far.glb")
        extract(z,"production/MAT_URB_Asphalt033.tres",out_fixture/"MAT_URB_Asphalt033.tres")
        for role in ["AmbientOcclusion","Color","NormalGL","Roughness"]:
            n="Asphalt033_2K-PNG_"+role+".png";extract(z,"production/textures/"+n,out_fixture/"textures"/n)
    build("curb_mesh",c);build("sw_mesh",s);build("sw_projection",s);build("road_mesh",r);build("road_normal",r)
    for n,rec in MESHES.items():
        b=r if n.startswith("D-ROAD")else s if n.startswith("D-SIDEWALK")else c
        f=b/"production"/n;check(f,rec);copy(f,out_fixture/n)
    for key in ["curb_scene","curb_lod","curb_mat","curb_joint","sw_scene","sw_lod","sw_mat","sw_joint","road_scene","road_lod","road_detail","integration_test"]:source(key,out_fixture)
    # This is a newly written receiving fixture from the repo's documented grid,
    # not a claim to possess or byte-match the old 781-byte scene wrapper.
    scene=['[gd_scene load_steps=4 format=3]','']
    for i,k in enumerate(["ROAD","CURB","SIDEWALK"]):scene.append('[ext_resource type="PackedScene" path="res://D-'+k+'-001.tscn" id="'+str(i+1)+'"]')
    scene+=['','[node name="Map001RecoveredStreetReceiver" type="Node3D"]','']
    for name,k,x,z,left in [("Road",1,0,0,False),("RightCurb",2,8,0,False),("RightWalk",3,8,0,False),("LeftCurb",2,0,-4,True),("LeftWalk",3,0,-4,True)]:
        scene+=['[node name="'+name+'" parent="." instance=ExtResource("'+str(k)+'")]','position = Vector3('+str(x)+', 0, '+str(z)+')']
        if left:scene+=['rotation = Vector3(0, 3.141592654, 0)']
        scene+=['']
    (out_fixture/"StreetSegment_001.tscn").write_text("\n".join(scene)+"\n")
    (out_fixture/"project.godot").write_text('config_version=5\n[application]\nconfig/name="Map001 cold street receiving proof"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
    run(["godot","--headless","--path",out_fixture,"--editor","--import"],"cold-import")
    run(["godot","--headless","--path",out_fixture,"--script","res://verify_street_assembly.gd"],"cold-assembly")
    report=next(json.loads(x)for x in (logs/"cold-assembly.txt").read_text().splitlines()if x.startswith("{")and "four_walk_runs"in x)
    req(report["pass"] and not report["fails"] and report["composite_grade_hits"]==80,"street test failed")
    req(len(report["four_walk_runs"])==4 and all(w["grounded"]==65 and w["walls"]==0 for w in report["four_walk_runs"]),"grounding regression")
    receipt={"source_basis":BASIS,"native_glb":MESHES,"matched_receiver_textures":TEXTURES,"actual_native":report,
             "limits":["All six runtime GLBs match archived SHA and sizes; editable output .blend files are project-source rebuilds, not verified historical byte-identical .blend containers.",
             "Real street modules with a newly reconstructed fixture wrapper. No gameplay controller, GPU image, target hardware perf, networking or finished map placement checked.",
             "Do not count rebuilt files as additional delivered assets, and do not check in this tool's cache directories."],
             "owner_inputs":{"Map001-D-ROAD-001-HELD.zip":ROAD,"Map001-K-CONCRETE-001-Concrete040-review.zip":CONCRETE},"cc0_inputs":LIMESTONE}
    (out/"result.json").write_text(json.dumps(receipt,indent=2)+"\n");print("All six pinned GLBs restored, 80 grade hits, 4x65 grounded/0 wall. "+str(out/"result.json"))
if __name__=="__main__":main()
