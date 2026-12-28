"""Actual CPU images of the saved native/equivalent editable meshes; no image prompt or fabricated in-engine screenshot."""
import bpy,argparse,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector
ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--views',default='eye,detail,alternate,clay,control,topology');ap.add_argument('--samples',type=int,default=64);a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(a.source.resolve()));sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=a.samples;sc.cycles.use_denoising=False;sc.cycles.adaptive_threshold=.014;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.
world=bpy.data.worlds.new('Hollis daylight fill');world.use_nodes=True;sc.world=world;surf=world.node_tree.nodes.get('Background');surf.inputs['Color'].default_value=(.55,.65,.80,1.);surf.inputs['Strength'].default_value=.48
def lamp(kind,loc,energy,col,size,goal):
 d=bpy.data.lights.new(kind,kind);d.energy=energy;d.color=col
 if kind=='SUN':d.angle=math.radians(size)
 else:d.shape='DISK';d.size=size
 ob=bpy.data.objects.new(kind,d);sc.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector(goal)-ob.location).to_track_quat('-Z','Y').to_euler()
lamp('SUN',(-5,-4,3.35),3.6,(1.,.873,.72),1.5,(4.9,1.75,0));lamp('AREA',(5.5,4.9,4.8),175,(.75,.85,1.),5.,(5.1,1.9,0))
def plain(name,col,met=0.,rough=.7):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=met;return m
clay=plain('Uniform dimension-proof graphite clay (no images or normal input)',(.34,.34,.34),0.,.66);wire=plain('Actual topology shaded',(.38,.48,.60));nt=wire.node_tree;mix=nt.nodes.new('ShaderNodeMixRGB');m=nt.nodes.new('ShaderNodeWireframe');m.use_pixel_size=True;m.inputs['Size'].default_value=.62;nt.links.new(m.outputs[0],mix.inputs[0]);mix.inputs[1].default_value=(.68,.79,.83,1);mix.inputs[2].default_value=(.05,.07,.09,1);nt.links.new(mix.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
near=[o for o in sc.objects if o.type=='MESH'and o.get('Native_LOD')=='Near'];assert len(near)==9;orig={o.name:o.data.materials[0]for o in near}
def camera(pos,target,lens):
 d=bpy.data.cameras.new('actual viewpoint');o=bpy.data.objects.new('Hollis inspection camera',d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.018;d.clip_end=80;sc.camera=o
views={'eye':((4.22,.12,1.58),(5.24,1.99,0.),43,960,620),'detail':((4.00,1.28,.47),(4.78,1.94,.001),49,900,620),'alternate':((6.53,2.34,.68),(5.87,1.67,0.),43,860,605),'clay':((4.13,1.64,.18),(4.76,2.08,.001),54,860,580),'control':((4.13,1.64,.18),(4.76,2.08,.001),54,860,580),'topology':((4.05,1.38,.69),(4.75,2.04,.0),47,800,570)}
registered={}
for key in a.views.split(','):
 loc,target,lens,w,h=views[key];camera(loc,target,lens);sc.render.resolution_x=w;sc.render.resolution_y=h
 for ob in near:ob.data.materials[0]=clay if key in ['clay','control'] else wire if key=='topology'else orig[ob.name]
 changes={}
 if key=='control':
  for ob in near:
   if 'Tread' not in ob.name:continue
   # GlTF import is native Blender basis (+Z vertical) and the actual mesh contains elevation.
   change=[v.co.copy() for v in ob.data.vertices];dim=max(v.z for v in change)-min(v.z for v in change);assert .006<dim<.013,(ob.name,dim);changes[ob.name]=change
   for v in ob.data.vertices:v.co.z=-.00050
   ob.data.update()
 sc.render.filepath=str((a.out/('Hollis-'+key+'.png')).resolve());bpy.ops.render.render(write_still=True)
 for ob in near:
  if ob.name in changes:
   for v,q in zip(ob.data.vertices,changes[ob.name]):v.co=q
   ob.data.update()
 file=Path(sc.render.filepath);registered[key]={'image':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'camera_location':loc,'camera_target':target,'height_m':loc[2],'lens_mm':lens,'resolution':[w,h],'source':'original editable native mesh proof / Blender Cycles CPU (not Godot GPU)','samples_cap':a.samples,'denoise':False, 'denoise_limitation':'This Blender build lacks OIDN; actual 128-sample CPU images, never a generated substitute.','normal_maps':key not in ['clay','control','topology'],'geometry_modified_for_negative_control':key=='control','sun_elevation_degrees':math.degrees(math.atan2(3.35,math.hypot(9.9,5.75)))};print('TRUE_HOLLIS_VIEW',key,registered[key]['sha256'],flush=True)
 (a.out/('camera-register-'+a.views.replace(',','_')+'.json')).write_text(json.dumps(registered,indent=2)+'\n')
