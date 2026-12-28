"""Optional, detached receiving test for Kestrel recovery R2 against real archived Daylight Anchor and the unchanged project Relay receiver. All runtime inputs are byte pinned."""
import tempfile,argparse,shutil,os,subprocess,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument("--repo",type=Path,required=True);p.add_argument("--daylight-runtime",type=Path);a=p.parse_args();repo=a.repo.resolve();r=Path(__file__).resolve().parents[1];out=Path(__file__).resolve().parent
q=repo/"work/map001/assets/06";lamp=a.daylight_runtime or q/"O-EXPOSURE-002/production";pilot=repo/"work/godot/relay-receiver/game/scenes/relay_slice.tscn";adapter=q/"O-COLOR_GRADE-001/r2/production/ApplySdrGradeToCopy.gd"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(pilot)=="5502dda0d7aec2dce03c1f241e2eb14e678e2e865987b5c6b0a37b3d203e2e27" and sha(adapter)=="da0cc5717939255bbf8e63215967214579083d05a9793a03689295a581754f8e"
pins={"DimInteriorPair.gd":"25c4dfd9b4a3247b093ee8efb8ae57b3c99b942f399db631629c4a725b34c6f5","EXP_URB_DimWorkshop_DaylightAnchor_002.tres":"5347a6e301e06f09e9285521e39cd6bb821a678b986a487a115e72c8525d2cb0"}
for n,h in pins.items():assert sha(lamp/n)==h
for tag,prefix in [("primary","art/room"),("relocated","pilot/themes/grade02")]:
 with tempfile.TemporaryDirectory() as tmp:
  d=Path(tmp);home=d/prefix;shutil.copytree(r/"production",home)
  for src,dst in [(pilot,d/"fixture/relay_slice.tscn"),(adapter,d/"old/ApplySdrGradeToCopy.gd"),(out/"paired_native.gd",d/"test.gd")]+[(lamp/n,d/"daylight"/n) for n in pins]:
   dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
  (d/"project.godot").write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  env=os.environ|{"KH_PATH":"res://"+prefix,"KH_CROSS":str(out/(tag+"-joint.json"))}
  for k in ["DATA","CACHE","RUNTIME","CONFIG"]:
   dest=d/("local-"+k);dest.mkdir();env["XDG_"+k+("_DIR" if k=="RUNTIME" else "_HOME")]=str(dest)
  for opts in [["--editor","--import"],["--script","res://test.gd"]]:
   z=subprocess.run(["godot","--headless","--audio-driver","Dummy","--path",str(d),*opts],env=env,text=True,capture_output=True,timeout=90)
   if z.returncode or "ERROR:" in z.stdout+z.stderr:raise RuntimeError((z.stdout+z.stderr)[-2500:])
  receipt=json.loads((out/(tag+"-joint.json")).read_text());assert not receipt["failures"];print(tag,receipt["checks"],receipt["compared_original_storage_fields_across_strengths"],flush=True)
assert (out/"primary-joint.json").read_bytes()==(out/"relocated-joint.json").read_bytes()
