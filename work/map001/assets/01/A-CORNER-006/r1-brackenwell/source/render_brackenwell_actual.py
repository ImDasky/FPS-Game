"""Actual imported Brackenwell geometry and unchanged Briarwell/Kirkstead/Rowan sources. Explicit diagnostic CPU Cycles, no native GPU output."""
from pathlib import Path
import sys,json,hashlib,math
import bpy
D=Path(__file__).resolve().parents[1];driver,arrays,host,out=map(lambda v:Path(v).resolve(),sys.argv[sys.argv.index('--')+1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();lk=json.loads((D/'source/existing-stock-lock.json').read_text());assert sha(driver)==lk['renderer_sha256']and all(sha(host/p)==v['sha256']for p,v in lk['files'].items())
L=json.loads((D/'checks/source-rebuild-native-array-lock.json').read_text());assert all(sha(arrays/p)==v for p,v in L['native_loaded_array_sha256'].items())
prefix=driver.read_text().split("pr=bpy.data.lights.new('Native-position room practical','POINT')")[0];argv=sys.argv[:];out.mkdir(exist_ok=True)
for group,views in [('beauty',[('Eye','beauty'),('CornerEye','beauty'),('JointEye','beauty'),('OutgoingEye','beauty')]),('clay',[('CornerEye','clay'),('JointEye','clay')])]:
 sys.argv=['blender','--',str(arrays),str(host),str(out),'Eye','72',group];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=argv;scene=ctx['scene'];scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.adaptive_threshold=.024;scene.cycles.adaptive_min_samples=12;scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=84
 cam=ctx['camera'];co=ctx['co'];J=ctx['j'];ctx['bg'].inputs['Strength'].default_value=.48;ctx['sun'].energy=1.1
 light=bpy.data.lights.new('Neutral opening-side diagnostic','AREA');light.energy=300;light.shape='DISK';light.size=1.8;ob=bpy.data.objects.new(light.name,light);scene.collection.objects.link(ob);ctx['aimed'](ob,[1.1,-1.55,1.5],[2.25,-2.05,.45])
 for view,mode in views:
  ci=J['cameras'][view];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2*(720/455)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
  f=out/(view+'-'+mode+'.jpg');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);q={'scope':'Actual new and original loaded native geometry and cameras; CPU Cycles actual source images, neutral isolated opening-side fill. Gray removes all material maps. No GPU/performance, complete room or original Bexley repair.','mode':mode,'view':view,'camera':ci,'native_array_lock_sha256':sha(arrays/'native-geometry-manifest.json'),'actual_drawn_placements':ctx['drawn'],'raster':[720,455],'samples_max':72,'diagnostic_opening_fill_m':[1.1,-1.55,1.5],'sha256':sha(f)};f.with_suffix('.json').write_text(json.dumps(q,indent=1)+'\n');print('BRACKENWELL_ACTUAL',view,mode,q['sha256'],flush=True)
