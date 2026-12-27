"""Reopen native R2 in a fresh host from the original archived R1 general material-test implementation, then add an exact world-level physical audit."""
from pathlib import Path
import sys,json,hashlib,shutil
R=Path(__file__).resolve().parents[1];r1=Path(sys.argv[1]).resolve();don=Path(sys.argv[2]).resolve();host=Path(sys.argv[3]).resolve();P=R/'production'
old=json.loads((r1/'evidence/actual-source-first.json').read_text());hx=lambda z:hashlib.sha256(z.read_bytes()).hexdigest()
vf=r1/'source/verify_rain.gd';cf=r1/'source/cold_rain.py';assert hx(vf)==old['files']['source/verify_rain.gd']['sha256'] and hx(cf)==old['files']['source/cold_rain.py']['sha256']
v=vf.read_text().replace('/K-ASPHALT-002/','/K-ASPHALT-002-R2/')
anchor=' var res={';assert v.count(anchor)==1
v=v.replace(anchor,''' var idmap=load(D+"Serein_BasinID.png") as Texture2D;var ids=idmap.get_image();var pin=JSON.parse_string(FileAccess.get_file_as_string("res://hydrostatic-stages.json"));var mxy=Vector2i(int(pin.witness_origin_px[0]),int(pin.witness_origin_px[1]));var grouped={};var wors=0.;var rejected=0;var sampled=0;var no_water_below=0;var expected=0
 for station in pin.matched_groups:expected+=int(station.native_expected_sites)
 for key in raw.WetNear:
  var id=roundi(ids.get_pixelv(mxy+2*key).r*255)
  if id==0:continue
  var k=str(id);var stage=float(pin.stage_by_id[k]);var v=1000.*raw.WetNear[key];var base=1000.*raw.ExposedBed[key];var delta=absf(v-stage);wors=maxf(wors,delta);rejected+=int(absf(v+.5-stage)>.42);sampled+=1;no_water_below+=int(base<=v+.00021)
  if not grouped.has(k):grouped[k]={"count":0,"expected_world_y_mm":stage,"observed_min_mm":v,"observed_max_mm":v}
  var obj=grouped[k];obj.count+=1;obj.observed_min_mm=minf(obj.observed_min_mm,v);obj.observed_max_mm=maxf(obj.observed_max_mm,v);grouped[k]=obj
 chk(sampled==expected and sampled>1500 and sampled==rejected and sampled==no_water_below and wors<.00025,"true enclosed water level, negative +0.5mm grading and dry bed below")
 var occupied={"native_vertices_in_registered_fullres_groups":sampled,"authored_source_expected":expected,"groups":grouped,"max_native_error_to_one_world_head_mm":wors,"deliberate_wrong_0p5mm_level_rejected":rejected,"dry_substrate_below_surface":no_water_below}
 var res={''').replace('"headless_native_data_only":true','"headless_native_data_only":true,"constant_gravitational_head_native":occupied')
(R/'source/verify_rain.gd').write_text(v)
s=cf.read_text().replace('R=Path(__file__).resolve().parents[1];donor=Path(sys.argv[1]).resolve();host=Path(sys.argv[2]).resolve();','R=R2;donor=don;host=dest;')
s=s.replace("'Map001/Materials/K-ASPHALT-002'","'Map001/Materials/K-ASPHALT-002-R2'")
s=s.replace("env=dict(os.environ","shutil.copy(R/'evidence/same-native-sites-original-vs-level-head.json',host/'hydrostatic-stages.json')\nenv=dict(os.environ")
s=s.replace("s=s.replace('mipmaps/generate=false','mipmaps/generate=true')","s=s.replace('mipmaps/generate=false','mipmaps/generate=true') if 'BasinID' not in f.name else s")
exec(compile(s,str(cf),'exec'),dict(__file__=str(cf),R2=R,don=don,dest=host))
