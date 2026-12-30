"""Actual original and parked shutter receiver material, mesh and camera arrays rendered in CPU Cycles; not native Godot GPU output."""
from pathlib import Path
import math,hashlib,sys,json
import bpy
D=Path(__file__).resolve().parents[1];driver,data,host,out=map(lambda v:Path(v).resolve(),sys.argv[sys.argv.index('--')+1:]);lk=json.loads((D/'source/stock-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(driver)==lk['renderer']['sha256']
for k in ['materials','receivers']:
 for p,e in lk[k].items():assert sha(host/p)==e['sha256']
out.mkdir(exist_ok=True);orig=driver.read_text();marker="pr=bpy.data.lights.new('Native-position room practical','POINT')";assert orig.count(marker)==1;prefix=orig.split(marker)[0];argv=sys.argv[:]
views=[('beauty',[('Eye','beauty'),('Eye','beauty-bare-control'),('SeatEye','beauty'),('SlatEye','beauty'),('Oblique','beauty'),('Assembly','beauty')]),('clay',[('Eye','clay'),('SeatEye','clay'),('SlatEye','clay'),('SlatEye','clay-reverse'),('SlatEye','clay-louvre-removed'),('Assembly','topology')])]
if __import__('os').environ.get('ALDWYCH_R11_ONLY')=='1':views=[('beauty',[('Eye','beauty'),('SeatEye','beauty'),('SlatEye','beauty')])]
for group,jobs in views:
 sys.argv=['blender','--',str(data),str(host),str(out),'Eye','96',group];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=argv
 scene=ctx['scene'];co=ctx['co'];cam=ctx['camera'];J=ctx['j'];scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.adaptive_threshold=.019;scene.cycles.use_denoising=False;scene.cycles.adaptive_min_samples=12;scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88;scene.view_settings.exposure=.2
 ctx['bg'].inputs['Strength'].default_value=.52;ctx['sun'].energy=2.0;ctx['sun'].angle=math.radians(1.6)
 for view,mode in jobs:
  ci=J['cameras'][view];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2*(720/455)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
  position=[3.42,2.55,2.78]if mode=='clay-reverse'else[-1.85,2.75,2.84];ctx['aimed'](ctx['sunob'],position,[1.2,1.65,.32])
  newest=[o for o in scene.objects if o.type=='MESH'and o.name.startswith('Aldwych·')];assert len(newest)==4
  for o in newest:o.hide_render=mode=='beauty-bare-control' or (mode=='clay-louvre-removed'and '·Near·Slats' in o.name)
  if mode=='topology':
   for m in bpy.data.materials:
    if not m.use_nodes:continue
    nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
    if not p:continue
    wi=nt.nodes.new('ShaderNodeWireframe');wi.use_pixel_size=True;wi.inputs['Size'].default_value=.55;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.41,.43,.45,1);mix.inputs[2].default_value=(.02,.03,.04,1);nt.links.new(wi.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
  f=out/(view+'-'+mode+'.jpg');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);r={'asset':'Aldwych A-WINDOW_GLASS_SHUTTER-001','scope':'Actual native loaded mesh and cameras in CPU Cycles; original Ridgemere glass translated by prior CPU Fresnel model, not Godot alpha. Original wall and neighbor no geometry changes, only explicit removed-leaf or slat-only negative controls. Solid gray no texture maps.','view':view,'mode':mode,'camera':ci,'native_array_lock_sha256':sha(data/'native-geometry-manifest.json'),'actual_drawn_placements':ctx['drawn']-sum(o.hide_render for o in newest),'raster':[720,455],'blender':bpy.app.version_string,'samples_max':96,'sun_from_reference_m':position,'sun_relative_w':2.,'sky_strength':.52,'exposure':.2,'sha256':sha(f)};f.with_suffix('.json').write_text(json.dumps(r,indent=1)+'\n');print('ALDWYCH_ACTUAL',view,mode,r['sha256'],flush=True)
