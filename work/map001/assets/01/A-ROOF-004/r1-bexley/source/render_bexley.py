"""Actual reopened Godot mesh and material array visualization using the previous locked source renderer. For clear glass the CPU physically representative Fresnel approximation is not the native alpha pipeline. No native GPU pixels or performance claim."""
from pathlib import Path
import sys,json,hashlib,math
import bpy
D=Path(__file__).resolve().parents[1];driver,arrays,host,out=map(lambda v:Path(v).resolve(),sys.argv[sys.argv.index('--')+1:]);lk=json.loads((D/'source/stock-lock.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(driver)==lk['renderer']['sha256']
for k in ['materials','receivers']:
 for p,e in lk['existing_stock_lock'][k].items():assert sha(host/p)==e['sha256']
for p,e in lk['asphalt_adapted_reference'].items():
 if 'HeightSource16'not in p:assert sha(host/p)==e['sha256']
for p,e in lk['kirkstead_original_receiver'].items():assert sha(host/'assets/map001/architecture/A-ROOF-003/Kirkstead'/p)==e['sha256']
out.mkdir(exist_ok=True);code=driver.read_text();marker="world=bpy.data.worlds.new('Outdoor horizon, no studio cards')";end="pr=bpy.data.lights.new('Native-position room practical','POINT')";assert code.count(marker)==1 and code.count(end)==1;prefix=code.split(end)[0];arg=sys.argv[:]
jobs=[('beauty',[('Eye','beauty'),('SeatEye','beauty'),('UnderEye','beauty'),('JoinEye','beauty'),('Assembly','beauty'),('CurbEye','beauty')]),('clay',[('SeatEye','clay'),('CurbEye','clay'),('CurbEye','clay-reverse'),('UnderEye','clay'),('UnderEye','clay-glass-removed'),('Assembly','topology')])]
if __import__('os').environ.get('BEXLEY_ROOM_CONTEXT')=='1':
 pins=json.loads((D/'source/context-receiver-lock.json').read_text())
 for file,ent in pins.items():assert sha(host/file)==ent['sha256']
 jobs=[('beauty',[('RoomEye','beauty'),('RoomOpenRoofEye','beauty'),('RoomEdgeEye','beauty')])]
 if __import__('os').environ.get('BEXLEY_ROOM_FILL_ONLY')=='1':jobs=[('beauty',[('RoomEye','beauty-fill')])]
 prefix=prefix.replace("camname=args[3]","camname=args[3]")
for group,modes in jobs:
 sys.argv=['blender','--',str(arrays),str(host),str(out),('RoomEye'if __import__('os').environ.get('BEXLEY_ROOM_CONTEXT')=='1'else 'Eye'),'96',group];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=arg
 scene=ctx['scene'];co=ctx['co'];cam=ctx['camera'];J=ctx['j'];scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.use_denoising=False;scene.cycles.adaptive_threshold=.018;scene.cycles.adaptive_min_samples=14;scene.render.resolution_x=720;scene.render.resolution_y=455;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=86
 sky=ctx['bg'];sky.inputs['Strength'].default_value=.60;sun=ctx['sun'];sun.energy=2.0;sun.angle=math.radians(1.8)
 for view,mode in modes:
  if mode=='beauty-fill':
   lum=bpy.data.lights.new('Explicit neutral diffuse opening-side diagnostic','AREA');lum.energy=460.;lum.size=2.25;lum.shape='DISK';lum.color=(.90,.95,1);ob=bpy.data.objects.new(lum.name,lum);scene.collection.objects.link(ob);ctx['aimed'](ob,[4.30,-1.65,1.9],[1.35,-.65,2.0])
  ci=J['cameras'][view];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2*(720/455)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
  sunfrom=[6.6,1.4,3.8]if mode=='clay-reverse'else[-3.0,1.6,.9];ctx['aimed'](ctx['sunob'],sunfrom,[2.,0.,2.])
  glass=[o for o in scene.objects if o.type=='MESH'and o.name=='Bexley·Common·Glass'];assert len(glass)==1
  glass[0].hide_render=mode=='clay-glass-removed'
  if mode=='topology':
   for m in bpy.data.materials:
    if not m.use_nodes:continue
    nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
    if not p:continue
    wire=nt.nodes.new('ShaderNodeWireframe');wire.use_pixel_size=True;wire.inputs['Size'].default_value=.57;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.38,.40,.42,1);mix.inputs[2].default_value=(.025,.034,.041,1);nt.links.new(wire.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
  f=out/(view+'-'+mode+'.jpg');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True)
  q={'asset':'A-ROOF-004 Bexley','scope':'Native actual imported source mesh arrays/cameras/materials photographed in CPU Cycles. Existing transparent material translated by physically representative Fresnel/transparent mix, NOT native alpha blending or hardware optics. Source photos and all original Kirkstead receiver placements unchanged. Gray clay removes all maps. UnderEye clay-only glass hidden as explicit structural aperture negative control; not production geometry.','view':view,'mode':mode,'native_array_lock_sha256':sha(arrays/'native-geometry-manifest.json'),'raster':[720,455],'camera':ci,'actual_drawn_mesh_placements':ctx['drawn']-(1 if mode=='clay-glass-removed'else 0),'sample_max':96,'sky_strength':.60,'sun_relative_w':2.,'explicit_open_side_fill_source':{'area_relative_w':460.,'size_m':2.25,'position':[4.30,-1.65,1.9],'aim':[1.35,-.65,2.0]}if mode=='beauty-fill'else None,'sun_position_direction_reference':sunfrom,'blender':bpy.app.version_string,'sha256':sha(f)};f.with_suffix('.json').write_text(json.dumps(q,indent=1)+'\n');print('BEXLEY actual',view,mode,q['sha256'],flush=True)
