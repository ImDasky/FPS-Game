"""Native matched images in the source-regenerated Relay. Does not save over any .blend.
Retains complete frames; independent negative camera and actual full site lighting.
No collision, UE, perf or complete-scene equivalence claim is implied.
"""
import argparse,math,hashlib,json,sys,time,shutil
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=argparse.ArgumentParser();P.add_argument('--stock',type=Path,required=True);P.add_argument('--trial',type=Path,required=True);P.add_argument('--out',type=Path,required=True);P.add_argument('--modes',nargs='+',choices=['site-right','site-detail','site-reach','clay-left','clay-right','ray-only'],default=['site-right','site-detail','clay-left','clay-right'])
P.add_argument('--measure-only',action='store_true',help='Reopen and ray-check only; write JSON explicitly marked not rendered, no image.')
P.add_argument('--reuse-stock-from',type=Path,help='If this same-mode original stock PNG and saved camera signature exist, verify and reuse the *identical* native frame instead of rendering it twice.')
a=P.parse_args(sys.argv[sys.argv.index('--')+1:]);out=a.out.resolve();out.mkdir(exist_ok=True,parents=True)
FIXED_CLAY_T=(2.735,-.1115,1.177)
def vec(v):return [round(float(k),8) for k in v]
def camera(s,name,p,t,lens):
 d=bpy.data.cameras.new(name);d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.lens=lens;d.clip_start=.02;d.clip_end=280
 c=bpy.data.objects.new(name,d);s.collection.objects.link(c);c.location=p;c.rotation_euler=(Vector(t)-c.location).to_track_quat('-Z','Y').to_euler();return c
def freeze(s,mode):
 if mode=='site-detail':
  cam=s.objects['05 Detail'];width=800;spp=8;s.cycles.seed=0
 elif mode=='site-reach':
  cam=camera(s,'REVIEW / literal reach',(2.981,-.650,1.343),(2.662,-.115,1.198),54);width=960;spp=24;s.cycles.seed=44
 else:
  cam=camera(s,'REVIEW / right context',(3.2,-1.3,1.55),(2.73,-.11,1.18),28);width=960;spp=24;s.cycles.seed=44
 s.camera=cam;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp
 # This local Blender build omits OIDN; never silently substitute a post-process.
 # Match actual site lighting, use a fixed higher sample count; this is not a bitwise archive comparison.
 s.cycles.use_denoising=False;s.cycles.samples=32 if mode=='site-detail' else 40
 s.cycles.use_adaptive_sampling=False
 s.render.resolution_x=width;s.render.resolution_y=width*5//8;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 s.render.use_persistent_data=False
 if mode.startswith('clay-'):
  # Controlled global replacement for geometry-only comparison: v7 neutral material, sky, and sun.
  for o in list(s.objects):
   if o.type=='LIGHT':o.hide_render=True
  s.world=bpy.data.worlds.new('REVIEW / v7 fill');s.world.color=(.44,.53,.68)
  sun=bpy.data.lights.new('REVIEW / v7 key','SUN');sun.energy=7.25;sun.angle=math.radians(8);sun.color=(1,.847,.706)
  lp=bpy.data.objects.new(sun.name,sun);s.collection.objects.link(lp);t=Vector(FIXED_CLAY_T)
  lp.location=t+Vector((-1.8 if mode=='clay-left' else 1.8,-.82,1.45));lp.rotation_euler=(t-lp.location).to_track_quat('-Z','Y').to_euler()
  m=bpy.data.materials.new('REVIEW / neutral');m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(.32,.32,.32,1);b.inputs['Roughness'].default_value=.9
  s.view_layers[0].material_override=m
  s.view_settings.exposure=0;s.cycles.max_bounces=2;s.cycles.use_denoising=False;s.cycles.samples=20
 return cam
def probe(s,c):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();rr=[]
 for z in (1.15,1.166,1.18,1.20):
  for x in (2.706,2.713,2.721,2.727,2.731,2.734):
   p=Vector((x,-.1115,z));delta=p-c.location
   h,loc,n,f,obj,w=s.ray_cast(dg,c.location,delta.normalized(),distance=delta.length+.15)
   uv=world_to_camera_view(s,c,p);px=[round(float(uv.x)*s.render.resolution_x,3),round((1-float(uv.y))*s.render.resolution_y,3)]
   rr.append(dict(target=vec(p),pixel_center_xy=px,object=obj.name if h else None,hit=vec(loc) if h else None,depth_offset_mm=round((loc-p).dot(delta.normalized())*1000,3) if h else None))
 return rr
def sig(s,c,mode):
 return dict(camera=c.name,pos=vec(c.location),rotation=vec(c.rotation_euler),focal_mm=c.data.lens,sensor_mm=c.data.sensor_width,fit=c.data.sensor_fit,near_m=c.data.clip_start,
  resolution=[s.render.resolution_x,s.render.resolution_y],engine=s.render.engine,samples=s.cycles.samples,seed=s.cycles.seed,denoise=s.cycles.use_denoising,adaptive=s.cycles.use_adaptive_sampling,exposure=s.view_settings.exposure,view_transform=s.view_settings.view_transform,look=s.view_settings.look,world=s.world.name,
  visible_lights=[(o.name,o.data.type,round(o.data.energy,3),vec(o.rotation_euler)) for o in s.objects if o.type=='LIGHT' and not o.hide_render],material_override=s.view_layers[0].material_override.name if s.view_layers[0].material_override else None)
orig=Path(bpy.data.filepath).resolve() if bpy.data.filepath else None
for mode in a.modes:
 tracked=None
 for state,inp in [('stock',a.stock.resolve()),('trial',a.trial.resolve())]:
  path=out/(mode+'-'+state+'.png');report=out/(mode+'-'+state+'.json');assert not path.exists() and not report.exists(),path
  bpy.ops.wm.open_mainfile(filepath=str(inp),load_ui=False);s=bpy.context.scene;assert s.name=='Relay • Contact'
  cam=freeze(s,mode);rays=probe(s,cam);settings=sig(s,cam,mode)
  if tracked is None:tracked=settings
  else:assert tracked==settings,(mode,tracked,settings)
  r=dict(source='Rebuilt from pinned site-05 / crossing generators, not the original LFS .blend',state=state,mode=mode,source_blend_sha256=hashlib.file_digest(inp.open('rb'),'sha256').hexdigest(),source_revision='be942a2dde57232413cd92770fc3d3f1032d11c0',blender=bpy.app.version_string,settings=settings,ray_samples=rays)
  print('PROBE',mode,state,rays[14],flush=True)
  if state=='stock' and a.reuse_stock_from:
   old=a.reuse_stock_from/(mode+'-stock.json');previous=a.reuse_stock_from/(mode+'-stock.png')
   if old.is_file() and previous.is_file():
    prior=json.loads(old.read_text());assert prior['mode']==mode and prior['state']=='stock'
    canonical=json.loads(json.dumps(settings));mismatches=[k for k in canonical if canonical[k]!=prior['settings'].get(k)]
    assert not mismatches,(mode,'camera/settings differ',mismatches)
    assert rays==prior['ray_samples'],(mode,'stock rays differ')
    assert r['source_blend_sha256']==prior['source_blend_sha256'] and prior['blender']==bpy.app.version_string
    assert hashlib.file_digest(previous.open('rb'),'sha256').hexdigest()==prior['png_sha256']
    shutil.copyfile(previous,path);r.update(png_sha256=prior['png_sha256'],reused_unchanged_native_control=True)
    report.write_text(json.dumps(r,indent=2));print('REUSED',mode,state,path,flush=True);continue
  if a.measure_only: r['status']='measured_only_no_png'
  if mode!='ray-only' and not a.measure_only:
   s.render.filepath=str(path);begin=time.monotonic();bpy.ops.render.render(write_still=True)
   r['seconds']=round(time.monotonic()-begin,2);r['png_sha256']=hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
  report.write_text(json.dumps(r,indent=2))
  print('COMPLETE',mode,state,path,flush=True)
  if (out/'STOP_AFTER_FRAME').is_file(): print('Stopped at requested native frame boundary.');sys.exit(0)
