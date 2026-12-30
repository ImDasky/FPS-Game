"""Actual re-imported emitted GLB artwork and exact original selected Wicklow shell, headstone and reveal OBJ bodies with existing PBR. CPU renderer, no fake concepts."""
from pathlib import Path
import bpy,sys,json,math,struct,hashlib,ast,numpy as np
from mathutils import Vector
r,h,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);shared=json.loads((r/'source/receiver-pins.json').read_text());reg=json.loads((r/'production/Hawthornfold-physical-register.json').read_text());sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();helper=g/'tests/render_actual_glenwick.py';assert sha(helper)=='9c3ef2504724c3f8cda88a52aa17da4f59655f67f31ad9ea2b76a6dfb73eb4b1';mod=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in mod.body if isinstance(n,ast.FunctionDef) and n.name in ['read','bl','meshparts','put','simple','pbr']],type_ignores=[]),str(helper),'exec'))
bpy.ops.wm.open_mainfile(filepath=str(r/'source/Hawthornfold-Editable.blend'));sc=bpy.context.scene
for o in sc.objects:o.hide_render=True
stock=[]
for raw in shared['visual_receiver']['material_bodies']:
 f=h/raw['filename'] if raw['filename'].endswith('.tres')else h/'textures'/raw['filename'];assert sha(f)==raw['sha256']
wallmats={}
for fam in ['Plaster_Painted','Stone_Plinth']:
 wallmats[fam]=pbr('Original exact '+fam,h/'textures','TEX_URB_'+fam+'_001_',['BaseColor','NormalGL','Roughness'],0,1.)
for w in shared['visual_receiver']['mesh_bodies']:
 f=h/'assets/map001/architecture/A-WALL-008'/w['filename'];assert sha(f)==w['sha256'];before=set(sc.objects);bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y')
 for o in set(sc.objects)-before:
  if o.type=='MESH':o.data.materials.clear();o.data.materials.append(wallmats['Plaster_Painted'if 'SplayedOpening' in w['filename']else 'Stone_Plinth']);stock.append(o)
loc=reg['receiver_native_position'];tiers={}
for tier in ['Near','Far']:
 f=r/'production'/('Hawthornfold-'+tier+'.glb');assert sha(f)==reg['actual_tiers'][tier]['sha256'];objs=[]
 for n,parts in read(f).items():
  ms=meshparts(tier+n,parts,[bpy.data.materials[n.split('.')[0]]]);o=put(tier+n,ms,loc[0],-loc[2]);
  for x in o:x.location.z+=loc[1]
  objs+=o
 tiers[tier]=objs
ground=simple('Neutral ground stage only',(.21,.22,.19),.9);bpy.ops.mesh.primitive_plane_add(size=30,location=(2.,-1.5,-.0002));bpy.context.object.data.materials.append(ground)
gray=simple('True textureless gray no normal or height maps',(.36,.36,.36),.84)
wire=simple('Native emission triangulation',(.31,.33,.32),.85);nt=wire.node_tree;b=nt.nodes['Principled BSDF'];w=nt.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.63;mi=nt.nodes.new('ShaderNodeMixRGB');mi.inputs[1].default_value=(.46,.46,.44,1);mi.inputs[2].default_value=(.02,.026,.027,1);nt.links.new(w.outputs[0],mi.inputs[0]);nt.links.new(mi.outputs[0],b.inputs['Base Color'])
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=32;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.resolution_x=960;sc.render.resolution_y=660;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=88;sc.view_settings.look='AgX - Medium High Contrast'
wo=bpy.data.worlds.new('Neutral real daylight');wo.use_nodes=True;wo.node_tree.nodes['Background'].inputs[0].default_value=(.74,.83,.94,1);wo.node_tree.nodes['Background'].inputs[1].default_value=.65;sc.world=wo
sun=bpy.data.lights.new('Shallow late-day sun','SUN');sun.energy=2.7;sun.angle=.075;sun.color=(1.,.955,.88);s=bpy.data.objects.new('Key',sun);sc.collection.objects.link(s)
cam=bpy.data.cameras.new('Actual camera');c=bpy.data.objects.new('Actual camera',cam);sc.collection.objects.link(c);sc.camera=c;cam.clip_start=.012;cam.sensor_width=36.
base=(2.34,-1.72,2.78);aim=(1.90,-.31,2.72)
views=[('01-three-quarter',base,aim,42,'near'),('02-matched-true-clay',base,aim,42,'clay'),('03-player-eye',(1.89,-3.0,1.70),(1.9,-.3,2.57),44,'near'),('04-reverse-grazing',(3.25,-.81,2.84),(1.96,-.32,2.66),40,'reverse'),('05-wireframe',(1.90,-1.6,2.68),(1.90,-.32,2.68),46,'wire'),('06-bare-stock-negative',base,aim,42,'bare'),('07-far-matched',base,aim,42,'far'),('08-wrong-raised-40mm-control',(3.23,-.81,2.74),(1.9,-.30,2.66),40,'float')]
out=[]
for n,pos,targ,l,mode in views:
 for o in stock:o.hide_render=mode=='wire'
 for o in tiers['Near']:o.hide_render=mode in ['bare','far'];o.location.y=-loc[2]-(.04 if mode=='float'else 0.)
 for o in tiers['Far']:o.hide_render=mode!='far'
 sc.view_layers[0].material_override=gray if mode=='clay'else(wire if mode=='wire'else None);s.rotation_euler=Vector((-.76,.61,-.24)if mode=='reverse'else(.65,.69,-.33)).to_track_quat('-Z','Y').to_euler();c.location=pos;c.rotation_euler=(Vector(targ)-c.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;cam.type='ORTHO'if mode=='wire'else'PERSP';cam.ortho_scale=1.23;sc.render.filepath=str(r/'previews'/(n+'.jpg'));bpy.ops.render.render(write_still=True);out.append({'filename':n+'.jpg','location':pos,'aim':targ,'lens':l,'mode':mode});print('HAWTHORNFOLD ACTUAL',n,flush=True)
(r/'previews/camera-register.json').write_text(json.dumps({'engine':'Blender 4.3.2 Cycles CPU, no denoiser; actual exported near/far models with pinned original receiver actual visuals; no Godot hardware render.','views':out},indent=2)+'\n')
