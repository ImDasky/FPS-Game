"""Cold native replay in two tree depths. Camera/geometry/draw-data checks only, not framebuffer or GPU timings."""
import tempfile,shutil,os,json,hashlib,subprocess,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument("--repo",type=Path);p.add_argument("--verified-window",type=Path);p.add_argument("--study",type=Path);a=p.parse_args()
r=Path(__file__).resolve().parents[1];pins=json.loads((r/"evidence/window-pins.json").read_text());assert a.repo or a.verified_window
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();inputs={}
for n,row in pins.items():
 f=(a.verified_window/n) if a.verified_window else a.repo/row["path"];assert f.is_file() and f.stat().st_size==row["bytes"] and sha(f)==row["sha256"],n;inputs[n]=f
if a.study:a.study.mkdir(parents=True,exist_ok=True)
for lab,base in [("primary","map/urban/window"),("relocated","independent/rooms/03/study")]:
 with tempfile.TemporaryDirectory() as td:
  d=Path(td);q=d/base;shutil.copytree(r/"production",q)
  (d/"actual-meshes").mkdir()
  for n,f in inputs.items():shutil.copyfile(f,d/"actual-meshes"/n)
  shutil.copyfile(r/"inspection/verify.gd",d/"test.gd");(d/"project.godot").write_text('config_version=5\n[application]\nconfig/name="Isolated Venn inside fixed window"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  env=os.environ|{"VENN_HOME":"res://"+base,"VENN_RECEIVER":"res://actual-meshes","VENN_OUT":str((r/"evidence"/(lab+"-native.json")).resolve()),"VENN_STUDY":str(a.study.resolve()/"actual-submission.json") if a.study and lab=="primary" else ""}
  for k in ["DATA","CACHE","RUNTIME","CONFIG"]:
   local=d/("local-"+k);local.mkdir();env["XDG_"+k+("_DIR" if k=="RUNTIME" else "_HOME")]=str(local)
  for args in [["--editor","--import"],["--fixed-fps","60","--quit-after","500","--script","res://test.gd"]]:
   z=subprocess.run(["godot","--headless","--audio-driver","Dummy","--path",str(d),*args],env=env,text=True,capture_output=True,timeout=90);out=z.stdout+z.stderr
   if z.returncode or "ERROR:" in out:raise RuntimeError(out[-5300:])
  j=json.loads((r/"evidence"/(lab+"-native.json")).read_text());assert not j["failures"];print(lab,j["checks"],j["through_real_sheet"],j["raw_MultiMesh_transform_matches_per_instance"],flush=True)
assert (r/"evidence/primary-native.json").read_bytes()==(r/"evidence/relocated-native.json").read_bytes()
