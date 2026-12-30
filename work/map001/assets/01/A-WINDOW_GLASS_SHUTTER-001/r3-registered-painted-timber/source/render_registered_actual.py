"""Actual matched CPU source photographs; no source geometry change or native GPU claim."""
from pathlib import Path
import math,hashlib,sys,json
import bpy
D=Path(__file__).resolve().parents[1];driver,control,candidate,host,out=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
L=json.loads((D/'source/existing-source-lock.json').read_text());assert sha(driver)==L['renderer_sha256'] and all(sha(host/p)==e['sha256']for p,e in L['host_shared_roles'].items())
P=json.loads((D/'checks/native-physical-uv-measurement.json').read_text())
assert sha(control/'native-geometry-manifest.json')==P['native_previous_array_manifest_sha256'];assert sha(candidate/'native-geometry-manifest.json')==P['candidate_array_manifest_sha256']
assert all(sha(candidate/p)==s for p,s in P['candidate_loaded_array_hashes'].items())
prefix=driver.read_text().split("pr=bpy.data.lights.new('Native-position room practical','POINT')")[0];argv=sys.argv[:];out.mkdir(exist_ok=True)
# Prior exact R2 master-eye, master-macro and master-macro-clay already backed. Generate new matched same-source
# Eye/PeelEye/clay, plus true same-camera SlatEye old/new for source scar inspection.
for data,mode,views in [(candidate,'beauty',[('Eye','registered-eye'),('PeelEye','registered-macro'),('SlatEye','registered-slat')]),(candidate,'clay',[('PeelEye','registered-macro-clay')]),(control,'beauty',[('SlatEye','prior-r2-slat')])]:
 sys.argv=['blender','--',str(data),str(host),str(out),'Eye','96',mode];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=argv;scene=ctx['scene'];co=ctx['co'];cam=ctx['camera'];J=ctx['j']
 scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.adaptive_threshold=.019;scene.cycles.use_denoising=False;scene.cycles.adaptive_min_samples=12;scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=86;scene.view_settings.exposure=.2
 ctx['bg'].inputs['Strength'].default_value=.52;ctx['sun'].energy=2.;ctx['sun'].angle=math.radians(1.6);position=[-1.85,2.75,2.84];ctx['aimed'](ctx['sunob'],position,[1.2,1.65,.32])
 for view,label in views:
  ci=J['cameras'][view];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2*(720/455)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
  f=out/(label+'.jpg');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True)
  q={'scope':'Exact actual prior or current headlessly loaded native source, source optical grain UV/material only, actual positions identical. CPU Cycles same fixed prior camera/light/raster/exposure. Genuine four native texture roles checked; CPU path traces contact rather than multiplying AO. Prior original glass remains approximate Fresnel not native alpha. No native GPU, native normal byte parity, performance or whole art claim.','native_array_manifest_sha256':sha(data/'native-geometry-manifest.json'),'camera':ci,'actual_drawn_placements':ctx['drawn'],'raster':[720,455],'samples_max':96,'sun_from_reference_m':position,'sun_relative_w':2.,'sky_strength':.52,'exposure':.2,'sha256':sha(f),'mode':mode}
  f.with_suffix('.json').write_text(json.dumps(q,indent=1)+'\n');print("ALDWYCH_REGISTERED_ACTUAL",label,q['sha256'],flush=True)
