"""Actual source-derived road+curb+sidewalk receiving study. No render is a Godot game screenshot."""
from pathlib import Path
import bpy,json,math
from mathutils import Vector
root=Path(__file__).resolve().parents[1];out=root/'receiving-previews-r2';out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=128;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.max_bounces=3;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=1056;sc.render.resolution_y=792;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.0
world=bpy.data.worlds.new('Urban neutral daylight');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.50,.55,.60,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.37;sc.world=world
def append(path,names):
 with bpy.data.libraries.load(str(path),link=False) as (a,b):
  assert all(n in a.objects for n in names),(names,a.objects);b.objects=names
 result=list(b.objects)
 for o in result:sc.collection.objects.link(o);o.hide_render=True;o.hide_set(True)
 return result
road=append(root.parent/'D-ROAD-001/source/D-ROAD-001-Editable.blend',['Road_Near'])
curb_names=['Solid curb unit '+str(i) for i in range(4)]+['Recessed bedding joint '+str(i) for i in range(3)]+['Recessed start-half joint','Recessed end-half joint']
curb=append(root.parent/'D-CURB-001-R2/source/D-CURB-001-Editable.blend',curb_names)
walk=append(root/'source/D-SIDEWALK-001-Editable.blend',['Panel 1','Panel 2','Start seated joint','Center seated joint','End seated joint'])
def copies(objs,pos,yaw=0,tag=''):
 result=[]
 for src in objs:
  o=src.copy();o.data=src.data;o.name=tag+' '+src.name;o.hide_render=False;sc.collection.objects.link(o);o.hide_set(False);o.location=pos;o.rotation_euler[2]=yaw;result.append(o)
 return result
roads=[];curbs=[];sidewalks=[]
for i in range(2):
 roads+=copies(road,(0,4*i,0),tag='road%d'%i)
 curbs+=copies(curb,(8,4*i,0),tag='right-curb%d'%i)
 sidewalks+=copies(walk,(8,4*i,0),tag='right-walk%d'%i)
 curbs+=copies(curb,(0,4*(i+1),0),math.pi,'left-curb%d'%i)
 sidewalks+=copies(walk,(0,4*(i+1),0),math.pi,'left-walk%d'%i)
allart=roads+curbs+sidewalks
for o in allart:o.data=o.data.copy()
orig={o.name:[m for m in o.data.materials] for o in allart}
def pure(name,color,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=color;bs.inputs['Roughness'].default_value=r;return m
clay=pure('Clay no material maps',(.44,.44,.44,1),.8);floor=pure('Receiving backdrop below surface only',(.22,.23,.25,1),.83)
bpy.ops.mesh.primitive_plane_add(size=40,location=(4,4,-.055));p=bpy.context.object;p.name='Diagnostic non-asset ground';p.data.materials.append(floor)
sd=bpy.data.lights.new('Directional key','SUN');sd.energy=2.25;sd.angle=math.radians(5);sun=bpy.data.objects.new('Directional key',sd);sc.collection.objects.link(sun)
def key(alt,az):
 v=Vector((math.cos(math.radians(alt))*math.cos(math.radians(az)),math.cos(math.radians(alt))*math.sin(math.radians(az)),math.sin(math.radians(alt))))
 sun.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
camd=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.clip_start=.015
def shot(name,loc,target,lens,clay_only=False,flat_road=False,alt=27,az=215):
 for o in allart:
  for i in range(len(o.data.materials)):o.data.materials[i]=clay if clay_only else orig[o.name][i]
  o.hide_render=False
 roadverts={}
 if flat_road:
  for o in roads:
   roadverts[o.name]=[v.co.z for v in o.data.vertices]
   for v in o.data.vertices:v.co.z=0
   o.data.update()
 key(alt,az);cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens
 sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
 if flat_road:
  for o in roads:
   for v,z in zip(o.data.vertices,roadverts[o.name]):v.co.z=z
   o.data.update()
shot('02-curb-seated-close',(7.65,3.25,.42),(8.15,4.15,.10),55,alt=20,az=155)
shot('01-street-eye-actual',(7.45,1.25,1.55),(8.65,5.0,.10),42)
shot('03-walk-joints-eye',(9.12,1.25,1.65),(8.85,4.35,.10),43)
shot('04-street-overview',(15,-7,9),(4,4,0),37,alt=38,az=230)
# Same actual runtime road geometry vs zero-height road only, matched shallow clay. Curb+walk remain exact.
shot('05-runtime-road-real-clay',(7.25,3.0,.24),(7.9,4.2,.025),55,clay_only=True,alt=13,az=135)
shot('06-runtime-road-flat-control',(7.25,3.0,.24),(7.9,4.2,.025),55,clay_only=True,flat_road=True,alt=13,az=135)
shot('07-curb-and-slab-clay',(7.65,3.25,.42),(8.15,4.15,.10),55,clay_only=True,alt=20,az=155)
# Native assembly proof separately; this is true DCC scene linkage of actual authored assets.
(root/'evidence'/'receiving-render-r2-proof.json').write_text(json.dumps({'source_assets':['D-ROAD-001-Editable.blend','D-CURB-001-Editable.blend','D-SIDEWALK-001-Editable.blend'],'renderer':'Actual Blender Cycles CPU raw128','resolution':[1056,792],'composition':'two 4m bays, actual 8m road + .2m curb +1.8m slabs each side; 12m street, diagnostic background only; no unrelated props or game claim','negative':'only actual runtime road mesh flattened, matched textureless and curb/sidewalk unchanged','images':sorted(p.name for p in out.glob('*.png'))},indent=2))
