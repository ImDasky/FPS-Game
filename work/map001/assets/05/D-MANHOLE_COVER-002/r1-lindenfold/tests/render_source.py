"""Actual native GLB geometry and editable source materials, original stock, registered camera. Blender Cycles software, not a Godot GPU screenshot."""
import bpy,math,json,sys,hashlib,ast,argparse,struct
import numpy as np
from pathlib import Path
from mathutils import Vector
r,f,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);F=f/'textures';G=g/'tests/render_actual_glenwick.py'
assert hashlib.sha256(G.read_bytes()).hexdigest()=='9c3ef2504724c3f8cda88a52aa17da4f59655f67f31ad9ea2b76a6dfb73eb4b1'
code=ast.parse(G.read_text());mod=ast.Module(body=[n for n in code.body if isinstance(n,ast.FunctionDef)and n.name in ['simple','pbr','read','bl','meshparts','put']],type_ignores=[]);exec(compile(mod,str(G),'exec'))
reg=json.loads((r/'production/Lindenfold-physical-register.json').read_text());bpy.ops.wm.open_mainfile(filepath=str(r/'source/Lindenfold-Editable.blend'));sc=bpy.context.scene
for o in list(sc.objects):o.hide_render=True
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=32;sc.cycles.max_bounces=4;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.resolution_x=840;sc.render.resolution_y=600;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=88;sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Quiet late sky');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes['Background'];bg.inputs['Strength'].default_value=.70;bg.inputs['Color'].default_value=(.72,.82,1.,1)
cast=bpy.data.materials['CastSlab'];joint=bpy.data.materials['WalkJoint'];road=pbr('Exact original street surface',F,'Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.4,.75)
curb=pbr('Exact original curbstone',F,'TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],0,.65)
role_mats={'ReceiverCastSlab':cast,'ReceiverWalkJoint':joint,'SeatCast':cast,**{n:bpy.data.materials[n] for n in reg['tints']}}
objects={}
for tier in ['Near','Far']:
 p=r/'production'/('Lindenfold-'+tier+'.glb');assert hashlib.sha256(p.read_bytes()).hexdigest()==reg['native_tiers'][tier]['native_glb']['sha256'];objects[tier]=[]
 for name,parts in read(p).items():objects[tier]+=put('Actual '+tier+' '+name,meshparts('Actual '+tier+name,parts,[role_mats[name.split('.')[0]]]))
stock={}
for n,aid,ms in [('Walk','D-SIDEWALK-001',[cast,joint]),('Road','D-ROAD-001',[road,road]),('Curb','D-CURB-001',[curb,joint])]:stock[n]=meshparts('Original '+n,list(read(f/(aid+'-Near.glb')).values())[0],ms)
wrong=put('UNTOUCHED old receiver control',stock['Walk']);others=[]
for i in [-1,0,1]:
 others+=put('Original connected road',stock['Road'],-8,i*4)+put('Original connected curb',stock['Curb'],0,i*4)
 if i:others+=put('Adjacent sidewalk',stock['Walk'],0,i*4)
gray=simple('Solid clay, no normals, albedo or roughness maps',(.34,.34,.34),.82);wire=simple('Actual triangles, pixel wires',(.32,.34,.35),.82);nt=wire.node_tree;bs=nt.nodes['Principled BSDF'];wn=nt.nodes.new('ShaderNodeWireframe');wn.use_pixel_size=True;wn.inputs[0].default_value=.60;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.42,.43,.44,1);mix.inputs[2].default_value=(.014,.022,.024,1);nt.links.new(wn.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
neutral=simple('Neutral backing stage only',(.113,.124,.133),.85);bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.17));bpy.context.object.data.materials.append(neutral)
sun=bpy.data.lights.new('Low close inspection light','SUN');sun.energy=3.05;sun.angle=math.radians(3.7);sun.color=(1.,.924,.81);so=bpy.data.objects.new('Raking directional light',sun);sc.collection.objects.link(so)
cam=bpy.data.cameras.new('Source evidence camera');cc=bpy.data.objects.new('Source evidence camera',cam);sc.collection.objects.link(cc);sc.camera=cc;cam.clip_start=.02;cam.sensor_width=36;cx,cy=reg['center_x_blender_y'];target=(cx,cy,.092);common=(cx+.75,cy-.73,.69)
views=[('01-three-quarter',common,target,43,'near'),('02-player-eye',(cx+.04,cy-1.8,1.7),target,34,'near'),('03-matched-gray-clay',common,target,43,'clay'),('04-reverse-grazing',(cx-.59,cy+.61,.345),target,40,'reverse'),('05-topology',(cx,cy,.95),target,40,'wire'),('06-exact-uncut-original',common,target,43,'control'),('07-matched-far',common,target,43,'far'),('08-actual-three-bay-assembly',(cx-2.3,cy-6.3,4.2),(cx-.15,cy,.065),30,'assembly'),('09-matched-open-seat-control',common,target,43,'removed')]
rec=[]
for name,pos,aim,lens,mode in views:
 for o in objects['Near']:o.hide_render=mode in ['far','control'] or (mode=='removed' and('CoverFace'in o.name or'LeafRelief'in o.name))
 for o in objects['Far']:o.hide_render=mode!='far'
 for o in wrong:o.hide_render=mode!='control'
 for o in others:o.hide_render=mode=='wire'
 sc.view_layers[0].material_override=gray if mode=='clay'else(wire if mode=='wire'else None);cc.location=pos;cc.rotation_euler=(Vector(aim)-cc.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;cam.type='ORTHO'if mode=='wire'else'PERSP';cam.ortho_scale=.82;so.rotation_euler=Vector((-.76,.55,-.30)if mode=='reverse'else (.59,.72,-.365)).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(r/'previews'/(name+'.jpg'));bpy.ops.render.render(write_still=True);rec.append({'filename':name+'.jpg','camera':pos,'target':aim,'lens':lens,'mode':mode});print(name,flush=True)
(r/'previews/actual-camera-register.json').write_text(json.dumps({'engine':'Blender 4.3.2 Cycles CPU, 32 samples, no denoiser; reimported production GLBs, original materials and actual neighboring stock, no concept images. Not a Godot GPU render.','views':rec},indent=2)+'\n')
