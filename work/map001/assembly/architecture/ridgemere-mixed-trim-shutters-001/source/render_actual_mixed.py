"""Photograph actual prior native loaded original receiver and both source-backed accessory candidates. CPU Cycles not game pixels."""
from pathlib import Path
import math,hashlib,json,sys
import bpy
D=Path(__file__).resolve().parents[1];driver,data,host,out=map(lambda v:Path(v).resolve(),sys.argv[sys.argv.index('--')+1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();lk=json.loads((D/'checks/actual-source-array-lock.json').read_text());assert sha(driver)==lk['driver_sha256'];assert all(sha(data/n)==v for n,v in lk['array_sha256'].items())
stock=json.loads((D/'source/verified-host-lock.json').read_text());assert all(sha(host/p)==v['sha256']for p,v in stock['existing_files'].items())
out.mkdir(exist_ok=True);orig=driver.read_text();marker="pr=bpy.data.lights.new('Native-position room practical','POINT')";assert orig.count(marker)==1;prefix=orig.split(marker)[0];argv=sys.argv[:]
for group,jobs in [('beauty',[('Eye','with-accessories'),('Eye','bare-control'),('CloseEye','with-accessories')]),('clay',[('CloseEye','clay')])]:
 sys.argv=['blender','--',str(data),str(host),str(out),'Eye','88',group];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=argv
 scene=ctx['scene'];co=ctx['co'];cam=ctx['camera'];J=ctx['j'];scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.adaptive_threshold=.022;scene.cycles.adaptive_min_samples=12;scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=86;scene.view_settings.exposure=.15
 ctx['bg'].inputs['Strength'].default_value=.50;ctx['sun'].energy=2.1;ctx['sun'].angle=math.radians(1.6);ctx['aimed'](ctx['sunob'],[-2.85,2.5,2.84],[.85,.64,.315])
 additions=[o for o in scene.objects if o.type=='MESH' and o.name.startswith(('Band','Shutters'))];assert len(additions)==20
 for view,mode in jobs:
  ci=J['cameras'][view];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2*(720/455)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
  for o in additions:o.hide_render=mode=='bare-control'
  f=out/(view+'-'+mode+'.jpg');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);rec={'scope':'Actual native loaded 8m original wall assembly and both existing candidates, CPU source photographs. No Godot GPU or whole asset approval. Gray removes all maps. Bare control removes only all 20 accessory placements. Both original wall bays are unchanged. Glass translated as approximate Fresnel in CPU, not Godot parity.','view':view,'mode':mode,'camera':ci,'native_array_lock_sha256':sha(data/'native-geometry-manifest.json'),'actual_drawn_placements':ctx['drawn']-sum(o.hide_render for o in additions),'raster':[720,455],'samples_max':88,'blender':bpy.app.version_string,'base_exposure':.15,'sun_from_reference_m':[-2.85,2.5,2.84],'sun_relative_w':2.1,'sky_strength':.50,'sha256':sha(f)};f.with_suffix('.json').write_text(json.dumps(rec,indent=1)+'\n');print('MIXED_ACTUAL',view,mode,rec['sha256'],flush=True)
