"""Genuine previous unchanged reopened Godot room geometry. CPU source diagnostic gray only. No real structural or native game renderer claims."""
from pathlib import Path
import json,math,hashlib,sys
import bpy
D=Path(__file__).resolve().parents[1];driver,arrays,host,out=map(lambda v:Path(v).resolve(),sys.argv[sys.argv.index('--')+1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();lk=json.loads((D/'checks/actual-diagnostic-array-lock.json').read_text());assert sha(driver)==lk['driver_sha256'];assert all(sha(arrays/n)==v for n,v in lk['source_array_sha256'].items())
stock=json.loads((D/'source/exact-existing-room-stock-lock.json').read_text());assert all(sha(host/p)==v['sha256']for p,v in stock['files'].items())
out.mkdir(exist_ok=True);prefix=driver.read_text().split("pr=bpy.data.lights.new('Native-position room practical','POINT')")[0]
argv=sys.argv[:];sys.argv=['blender','--',str(arrays),str(host),str(out),'WestRoofEdge','64','clay'];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=argv
scene=ctx['scene'];co=ctx['co'];cam=ctx['camera'];J=ctx['j'];scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.adaptive_threshold=.024;scene.cycles.adaptive_min_samples=12;scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=86;scene.view_settings.exposure=.15;ctx['bg'].inputs['Strength'].default_value=.60;ctx['sun'].energy=2.3;ctx['sun'].angle=math.radians(1.8)
for name in ['WestRoofEdge','WestFloorEdge','SouthRoofControl']:
 ci=J['cameras'][name];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2*(720/455)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
 # Explicit neutral diagnostic probe light for the ground/free underside, physically illuminating actual source only.
 pos=(-3,-4.,.7) if name=='WestFloorEdge' else (-2.5,1.5,.8)
 ctx['aimed'](ctx['sunob'],pos,(0,-3.16,2)if name=='WestFloorEdge'else(0,-.16,2))
 f=out/(name+'-clay.jpg');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);q={'scope':'Actual previous original room native mesh data, gray maps disabled, new diagnostic native camera only. No source object geometry or transform change. Explicit diagnostic key direction varies for view, not matched material comparisons. CPU Cycles not game GPU. Floor contact and roof support conclusion measured by native rays, not inferred from image.','camera':ci,'native_array_lock_sha256':sha(arrays/'native-geometry-manifest.json'),'actual_drawn_placements':ctx['drawn'],'raster':[720,455],'samples_max':64,'diagnostic_sun_from_m':pos,'sha256':sha(f),'blender':bpy.app.version_string};f.with_suffix('.json').write_text(json.dumps(q,indent=1)+'\n');print('ACTUAL_CONTACT',name,q['sha256'],flush=True)
