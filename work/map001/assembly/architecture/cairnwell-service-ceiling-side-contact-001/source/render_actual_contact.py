"""Actual native source geometry, native camera and previous exact stock. Explicit CPU Cycles diagnostic light; no game GPU pixels."""
from pathlib import Path
import json,math,hashlib,sys
import bpy
D=Path(__file__).resolve().parents[1];driver,data,host,out=map(lambda v:Path(v).resolve(),sys.argv[sys.argv.index('--')+1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();L=json.loads((D/'checks/actual-native-array-lock.json').read_text());assert sha(driver)==L['driver_sha256']and all(sha(data/p)==h for p,h in L['native_array_sha256'].items());S=json.loads((D/'source/existing-stock-lock.json').read_text());assert all(sha(host/p)==e['sha256']for p,e in S['files'].items())
prefix=driver.read_text().split("pr=bpy.data.lights.new('Native-position room practical','POINT')")[0];argv=sys.argv[:]
for group,views in [('beauty',['Eye','FootEye']),('clay',['BeamJoinEye','FootEye'])]:
 sys.argv=['blender','--',str(data),str(host),str(out),'Eye','64',group];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=argv;scene=ctx['scene'];scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.adaptive_threshold=.025;scene.cycles.adaptive_min_samples=10;scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=85
 cam=ctx['camera'];co=ctx['co'];J=ctx['j'];ctx['bg'].inputs['Strength'].default_value=.50;ctx['sun'].energy=1.2
 # Neutral isolated opening-side diffuse diagnostic, actual source shadows but no game lighting assertion.
 light=bpy.data.lights.new('Neutral diagnostic fill from open end','AREA');light.energy=520.;light.size=3.0;ob=bpy.data.objects.new(light.name,light);scene.collection.objects.link(ob);ctx['aimed'](ob,[2.0,-1.2,.05],[2.,-1.,3.7])
 for view in views:
  ci=J['cameras'][view];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2*(720/455)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
  f=out/(view+'-'+group+'.jpg');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);q={'scope':'Actual original loaded source room geometry and native camera; neutral explicit diagnostic opening fill, CPU GPU-parity unavailable. Gray removes all maps. Actual measured floor defect is established by native source rays, not screenshot alone.','mode':group,'view':view,'camera':ci,'native_array_lock_sha256':sha(data/'native-geometry-manifest.json'),'actual_drawn_placements':ctx['drawn'],'raster':[720,455],'samples_max':64,'diagnostic_fill_m':[2.,-1.2,.05],'sha256':sha(f)};f.with_suffix('.json').write_text(json.dumps(q,indent=1)+'\n');print('CAIRNWELL_SIDE_ACTUAL',view,group,q['sha256'],flush=True)
