"""Photograph actual imported Godot source arrays in Blender CPU Cycles. No native game pixels, lighting parity or performance assertion. Matched diagnostic clay disables all maps."""
import sys,json,hashlib,math
from pathlib import Path
import bpy
D=Path(__file__).resolve().parents[1];driver,data,host,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:]);lk=json.loads((D/'source/stock-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(driver)==lk['renderer']['sha256']
for category in ['materials','receivers']:
 for file,ent in lk['existing_stock_lock'][category].items():assert sha(host/file)==ent['sha256']
for file,ent in lk['asphalt_adapted_reference'].items():
 if 'HeightSource16'not in file:assert sha(host/file)==ent['sha256']
out.mkdir(exist_ok=True);raw=driver.read_text();tag="world=bpy.data.worlds.new('Outdoor horizon, no studio cards')";assert raw.count(tag)==1;prefix=raw.split(tag)[0];argv=sys.argv[:]
jobs = [('beauty',[('Eye','beauty'),('Lap','beauty'),('PaverEdge','beauty'),('JoinEye','beauty'),('Assembly','beauty'),('TrueLip','beauty')]),('clay',[('Lap','clay'),('Lap','clay-reverse'),('PaverEdge','clay'),('PaverEdge','clay-no-paver'),('Assembly','topology'),('TrueLip','clay'),('TrueLip','clay-reverse')])]
if __import__('os').environ.get('KIRKSTEAD_ADDITIONAL_LIP_ONLY')=='1':jobs=[('beauty',[('TrueLip','beauty')]),('clay',[('TrueLip','clay'),('TrueLip','clay-reverse')])]
for group,views in jobs:
 sys.argv=['blender','--',str(data),str(host),str(out),'Eye','112',group];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=argv
 scene=ctx['scene'];co=ctx['co'];cam=ctx['camera'];J=ctx['j'];scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.use_denoising=False;scene.cycles.adaptive_threshold=.018;scene.cycles.adaptive_min_samples=18;scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88
 w=bpy.data.worlds.new('Roof overcast-blue clear-day diagnostic');scene.world=w;w.use_nodes=True;n=w.node_tree.nodes.get('Background');n.inputs[0].default_value=(.66,.75,.88,1);n.inputs[1].default_value=.28
 sun=bpy.data.lights.new('15deg roof rake inspection','SUN');sun.energy=2.0;sun.angle=math.radians(1.25);sun.color=(1.,.925,.82);so=bpy.data.objects.new(sun.name,sun);scene.collection.objects.link(so)
 for view,mode in views:
  ci=J['cameras'][view];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2.*(720/455)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
  fromp=[7.,1.4,3.4] if mode=='clay-reverse' else [-3.,1.4,1.6];top=[2.,0,2.5];ctx['aimed'](so,fromp,top)
  pavers=[o for o in scene.objects if o.type=='MESH' and ('·Near·Pavers' in o.name or '·Common·Seats'in o.name)];assert len(pavers)==6
  for o in pavers:o.hide_render=mode=='clay-no-paver'
  if mode=='topology':
   for m in bpy.data.materials:
    if not m.use_nodes:continue
    nt=m.node_tree;p=nt.nodes.get('Principled BSDF');
    if not p:continue
    wire=nt.nodes.new('ShaderNodeWireframe');wire.use_pixel_size=True;wire.inputs['Size'].default_value=.62;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.38,.40,.42,1);mix.inputs[2].default_value=(.035,.043,.047,1);nt.links.new(wire.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
  f=out/(view+'-'+mode+'.jpg');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);r={'asset':'A-ROOF-003 Kirkstead','mode':mode,'view':view,'camera':ci,'sha256':sha(f),'native_geometry_lock_sha256':sha(data/'native-geometry-manifest.json'),'scope':'Actual loaded Godot mesh/material and camera buffers translated to Cycles CPU photographs, not a game capture. Same fixture and light unless specifically labeled. Independent original Merrin datum neighbor remains visible where in view. Adapted mineral finish uses existing scaled road scan, not roof photogrammetry. Gray clay has no textures or normal maps.','sky_fill':.28,'sun_relative_w':2.,'sun_position':fromp,'sun_target':top,'blender':bpy.app.version_string,'denoise':False,'samples_max':112,'raster':[720,455],'actual_drawn_surface_placements':ctx['drawn']-(6 if mode=='clay-no-paver' else 0)};f.with_suffix('.json').write_text(json.dumps(r,indent=1)+'\n');print('KIRKSTEAD actual',view,mode,r['sha256'],flush=True)
