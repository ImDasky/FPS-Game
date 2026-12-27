"""Re-run two clean, relocated native imports using the untouched real project receiver and existing project's grade adapter. No default scene is edited."""
from pathlib import Path
import argparse,shutil,hashlib,tempfile,subprocess,os,json
p=argparse.ArgumentParser();p.add_argument("--repo",required=True,type=Path);p.add_argument("--output",type=Path);a=p.parse_args();r=Path(__file__).resolve().parents[1];e=(a.output or r/"evidence").resolve();e.mkdir(parents=True,exist_ok=True);repo=a.repo.resolve()
host=repo/"work/godot/relay-receiver/game/scenes/relay_slice.tscn";helper=repo/"work/map001/assets/06/O-COLOR_GRADE-001/r2/production/ApplySdrGradeToCopy.gd"
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(host)=="5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27"
assert sha(helper)=="da0cc5717939255bbf8e63215967214579083d05a9793a03689295a581754f8e"
for lab,prefix in [("primary","urban/lighting"),("relocated","different/map/fixtures/03")]:
 with tempfile.TemporaryDirectory() as td:
  d=Path(td);asset=d/prefix;shutil.copytree(r/"production",asset)
  for f,b in [(host,d/"fixture/relay_slice.tscn"),(helper,d/"old/ApplySdrGradeToCopy.gd"),(r/"inspection/verify.gd",d/"verify.gd")]:b.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,b)
  (d/"project.godot").write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  env=os.environ|{"KH_PATH":"res://"+prefix,"KH_OUT":str(e/lab)}
  for k in ["CACHE","DATA","CONFIG","RUNTIME"]:
   x=d/("local-"+k);x.mkdir();env["XDG_"+k+("_DIR" if k=="RUNTIME" else "_HOME")]=str(x)
  for args in [["--editor","--import"],["--script","res://verify.gd"]]:
   z=subprocess.run(["godot","--headless","--audio-driver","Dummy","--path",str(d),*args],env=env,text=True,capture_output=True,timeout=80)
   if z.returncode or "ERROR:" in z.stdout+z.stderr:raise RuntimeError((z.stdout+z.stderr)[-3200:])
  receipt=json.loads((e/(lab+"-native.json")).read_text());assert receipt["failures"]==[]
  print(lab,receipt["checks"],receipt["native_RGBAF_sha256"],receipt["untouched_nonadjustment_fields"],flush=True)
for ext in ["-lut.json","-native.json"]:assert (e/("primary"+ext)).read_bytes()==(e/("relocated"+ext)).read_bytes()
