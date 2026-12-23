#!/usr/bin/env python3
"""Isolated Godot 4.8 indexed scene readback with exact material/control geometry and rejection gates."""
from pathlib import Path
import hashlib,itertools,json,os,subprocess,shutil,sys,tempfile
import numpy as np
from scipy.spatial import cKDTree

HERE=Path(__file__).resolve().parent
KIT,REPORT,SIDECAR,ENGINE=[Path(x).resolve() for x in sys.argv[1:]]
SEED="282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a"
COMMIT="6b1d9928daae3867beddb1110a99468b4b09cf34"
m=json.loads((KIT/"kit.json").read_text())
g=json.loads((KIT/"geometry.json").read_text())
def h(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def n(v,msg):
    if not v:raise ValueError(msg)
asset_files=list(KIT.glob("relay05_g77_*.glb"));n(len(asset_files)==1,"Exactly one scoped visual asset.")
ASSET_NAME=asset_files[0].name
n(h(ENGINE)==SEED and h(KIT/ASSET_NAME)==m["asset_sha256"] and not REPORT.exists(),"Native input pins or fresh path failed.")
p=np.asarray(g["positions_xyz"],np.float64)
i=np.asarray(g["triangles"],np.int64)
a=np.asarray(g["faces_material"],np.int64)
tr=p[i][:,:,[0,2,1]];tr[:,:,2]*=-1
base=np.concatenate((tr.min(axis=(0,1)),tr.max(axis=(0,1))))
PERM=list(itertools.permutations(range(3)))
def score(frame):
    rows=[]
    for item in frame["surfaces"]:
        expected_idx,=[j for j,v in enumerate(m["materials"]) if v["name"]==item["material"]]
        expected=tr[a==expected_idx];actual=np.asarray(item["triangles"],np.float64)
        if actual.shape!=expected.shape:raise ValueError("Native primitive material count changed.")
        b=cKDTree(expected.mean(axis=1));dist,order=b.query(actual.mean(axis=1))
        orig=expected[order];err=np.min([np.max(np.linalg.norm(actual-orig[:,r,:],axis=2),axis=1) for r in PERM],axis=0)
        rows.append({"material":item["material"],"native_roughness":item["roughness"],"native_metallic":item["metallic"],
            "native_indexed_positions":item["positions"],
            "source_triangles":len(expected),"native_triangles":len(actual),"unique_nearest_source_triangles":len(set(order.tolist())),
            "centroid_max_error_mm":float(np.max(dist))*1000,"max_corresponding_vertex_error_mm":float(np.max(err))*1000})
    out=np.concatenate([np.asarray(v["triangles"],np.float64) for v in frame["surfaces"]])
    bbox=np.concatenate((out.min(axis=(0,1)),out.max(axis=(0,1))))
    return {"mesh_count":frame["mesh_count"],"triangle_count":len(out),"materials":rows,
            "world_min_max_m":bbox.tolist(),"bbox_max_error_mm":float(np.max(np.abs(bbox-base)))*1000,
            "physics_and_nav":frame["physics_and_nav"]}
with tempfile.TemporaryDirectory(prefix=".g77-native-",dir=REPORT.parent) as t:
    proj=Path(t); (proj/"visual").mkdir()
    shutil.copyfile(KIT/ASSET_NAME,proj/"visual/g77.glb")
    shutil.copyfile(HERE/"readback.gd",proj/"readback.gd")
    ref=SIDECAR.read_text().replace("relay_stock_architecture.glb","g77.glb").replace("meshes/create_shadow_meshes=true","meshes/create_shadow_meshes=false")
    ref="\n".join(s for s in ref.splitlines() if not s.startswith("uid="))+"\n"
    (proj/"visual/g77.glb.import").write_text(ref)
    (proj/"project.godot").write_text('config_version=5\n[application]\nconfig/name="G77 isolated readback"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
    env=dict(os.environ,LC_ALL="C",GODOT_SILENCE_ROOT_WARNING="1")
    for k in ("CACHE","DATA","CONFIG"):
        pth=proj/k.lower();pth.mkdir();env["XDG_"+k+"_HOME"]=str(pth)
    def run(*args):
        res=subprocess.run([str(ENGINE),"--headless","--path",str(proj),*args],env=env,text=True,capture_output=True,timeout=90)
        n(res.returncode==0 and "ERROR:" not in (res.stdout+res.stderr),"Godot failed:\n"+res.stdout[-500:]+res.stderr[-1600:])
        return res.stdout
    run("--editor","--import")
    n("meshes/force_disable_compression=true" in (proj/"visual/g77.glb.import").read_text(),"Native exact data profile lost.")
    result,=[json.loads(s.split("=",1)[1]) for s in run("--script","res://readback.gd").splitlines() if s.startswith("G77_READBACK=")]
    n(result["godot"]["hash"]==COMMIT,"Exact native commit missing.")
    gs,gx,gc=(score(result[k]) for k in ("control","scale_10","planted_collider"))
guards={
 "one_mesh_three_dry_material_surfaces_and_triangles_preserved":gs["mesh_count"]==1 and len(gs["materials"])==3 and gs["triangle_count"]==m["asset_triangles"],
 "source_geometry_and_basis_exact_to_2um":max(x["max_corresponding_vertex_error_mm"] for x in gs["materials"])<=.002 and all(x["unique_nearest_source_triangles"]==x["source_triangles"] for x in gs["materials"]),
 "material_scalars_match":all(x["native_metallic"]==0 and abs(x["native_roughness"]-next(k["roughness"] for k in m["materials"] if k["name"]==x["material"]))<1e-5 for x in gs["materials"]),
 "admissible_art_has_no_collision_or_nav_nodes":not gs["physics_and_nav"],
 "intentional_scale_failure_rejected_with_same_tris":gx["bbox_max_error_mm"]>1.0 and gx["triangle_count"]==gs["triangle_count"] and not gx["physics_and_nav"],
 "intentional_new_collider_is_seen_without_geometry_change":sorted(gc["physics_and_nav"])==["CollisionShape3D","StaticBody3D"] and gc["materials"]==gs["materials"] and gc["world_min_max_m"]==gs["world_min_max_m"],
}
res={"scope":"Fresh Godot 4.8 native resource reimport and indexed surface arrays only. Not native display, actual gameplay nav or runtime physics regression proof for the map.",
     "asset_sha256":m["asset_sha256"],"expected_native_world_bounds_m":base.tolist(),
     "control":gs,"wrong_scale":gx,"planted_physics":gc,"checks":guards,"passed":all(guards.values())}
REPORT.write_text(json.dumps(res,indent=2,sort_keys=True)+"\n")
print(json.dumps(guards,indent=2))
raise SystemExit(0 if res["passed"] else 3)
