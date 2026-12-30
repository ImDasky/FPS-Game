"""Genuine photographed reopened Godot source arrays. Native rendering not available, no game GPU/pipeline/runtime claim."""
from pathlib import Path
import math,hashlib,sys,json
import bpy
D=Path(__file__).resolve().parents[1];driver,data,host,out=map(lambda v:Path(v).resolve(),sys.argv[sys.argv.index('--')+1:]);lk=json.loads((D/'source/existing-stock-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(driver)==lk['renderer']['sha256']
for k in ['materials','receivers']:
 for p,e in lk[k].items():assert sha(host/p)==e['sha256']
out.mkdir(exist_ok=True);orig=driver.read_text();marker="pr=bpy.data.lights.new('Native-position room practical','POINT')";assert orig.count(marker)==1;prefix=orig.split(marker)[0];argv=sys.argv[:]
views=[('beauty',[('Eye','beauty'),('Eye','beauty-bare-control'),('JointEye','beauty'),('DripEye','beauty'),('MatingEye','beauty'),('Assembly','beauty')]),('clay',[('JointEye','clay'),('DripEye','clay'),('DripEye','clay-reverse'),('MatingEye','clay'),('Assembly','topology')])]
for group,jobs in views:
 sys.argv=['blender','--',str(data),str(host),str(out),'Eye','88',group];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=argv
 scene=ctx['scene'];co=ctx['co'];cam=ctx['camera'];J=ctx['j'];scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.adaptive_threshold=.022;scene.cycles.use_denoising=False;scene.cycles.adaptive_min_samples=12;scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=86;scene.view_settings.exposure=.15
 ctx['bg'].inputs['Strength'].default_value=.50;ctx['sun'].energy=2.1;ctx['sun'].angle=math.radians(1.6)
 for view,mode in jobs:
  ci=J['cameras'][view];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2*(720/455)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
  position=[2.92,.02,1.84]if mode=='clay-reverse'else[-2.85,2.50,2.84];ctx['aimed'](ctx['sunob'],position,[.85,.64,.315])
  newest=[o for o in scene.objects if o.type=='MESH'and any(o.name.startswith(p)for p in ('Kingsgate·','EastTrim·','WestTrim·'))];assert len(newest)==9
  for o in newest:o.hide_render=mode=='beauty-bare-control'
  if mode=='topology':
   for m in bpy.data.materials:
    if not m.use_nodes:continue
    nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
    if not p:continue
    wi=nt.nodes.new('ShaderNodeWireframe');wi.use_pixel_size=True;wi.inputs['Size'].default_value=.57;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.39,.41,.43,1);mix.inputs[2].default_value=(.027,.035,.041,1);nt.links.new(wi.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
  f=out/(view+'-'+mode+'.jpg');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);rec={'asset':'Kingsgate A-ARCHITECTURAL_TRIM-003','scope':'Real native imported loaded geometry data, true original PBR refs/cameras photographed by CPU Cycles. No native GPU or original material/engine edits. Gray removes all maps. Reverse key is under-and-right opposite upper left; actual daylight direction not asserted. Bare-wall control removes only all 3 new stone kit placements.','view':view,'mode':mode,'camera':ci,'native_array_lock_sha256':sha(data/'native-geometry-manifest.json'),'actual_drawn_placements':ctx['drawn']-sum(o.hide_render for o in newest),'raster':[720,455],'samples_max':88,'blender':bpy.app.version_string,'base_exposure':.15,'sun_from_reference_m':position,'sun_relative_w':2.1,'sky_strength':.50,'sha256':sha(f)};f.with_suffix('.json').write_text(json.dumps(rec,indent=1)+'\n');print('KINGSGATE_ACTUAL',view,mode,rec['sha256'],flush=True)
