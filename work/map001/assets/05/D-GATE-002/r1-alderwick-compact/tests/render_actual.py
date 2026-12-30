"""Actual source exports and exact original three-bay sidewalk/road/curb context. CPU Blender material and clay source evidence, not generated concept or native GPU."""
from pathlib import Path
import math,sys,json,hashlib,struct,ast,bpy,numpy as np
from mathutils import Vector
r,s,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);helper=g/'tests/render_actual_glenwick.py';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();assert sha(helper)=='9c3ef2504724c3f8cda88a52aa17da4f59655f67f31ad9ea2b76a6dfb73eb4b1';m=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)and n.name in ['simple','pbr','read','bl','meshparts','put']],type_ignores=[]),str(helper),'exec'))
reg=json.loads((r/'production/Alderwick-physical-register.json').read_text());dep=json.loads((g/'source/shared-dependency-register.json').read_text());bpy.ops.wm.open_mainfile(filepath=str(r/'source/Alderwick-Editable.blend'));sc=bpy.context.scene
for o in sc.objects:o.hide_render=True
cast=pbr('Exact original sidewalk concrete',s/'textures','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65);joint=pbr('Exact original bedding',s/'textures','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65,(.76,.70,.64));curb=pbr('Exact original curb stone',s/'textures','TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],0,.65);road=pbr('Exact original dry asphalt',s/'textures','Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.40,.75)
roles={k:bpy.data.materials[k]for k in ['StoneSeat','FrameMetal','CivicOrnament']};tiers={};loc=reg['native_reference_receiver_position']
for t in ['Near','Far']:
 p=r/'production'/('Alderwick-'+t+'.glb');assert sha(p)==reg['native_tiers'][t]['sha256'];os0=[]
 for n,part in read(p).items():os0+=put('Actual native '+t+n,meshparts(t+n,part,[roles[n.split('.')[0]]]),loc[0],-loc[2])
 for o in os0:o.location.z=loc[1]
 tiers[t]=os0
stocks=[]
for i in [-1,0,1]:
 for name,aid,mats,x in [('walk','D-SIDEWALK-001',[cast,joint],0.),('curb','D-CURB-001',[curb,joint],0.),('road','D-ROAD-001',[road,road],-8.)]:
  q=s/(aid+'-Near.glb');assert sha(q)==dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'][q.name]['sha256'];stocks+=put('Actual existing '+name,meshparts(name+str(i),list(read(q).values())[0],mats),x,i*4.)
for o in sc.objects:
 if o.type=='MESH'and o.name.startswith('Actual existing'):pass
wire=simple('Actual near wire',(.39,.39,.39),.78);nt=wire.node_tree;bs=nt.nodes['Principled BSDF'];wn=nt.nodes.new('ShaderNodeWireframe');wn.use_pixel_size=True;wn.inputs[0].default_value=.55;mi=nt.nodes.new('ShaderNodeMixRGB');mi.inputs[1].default_value=(.40,.41,.42,1);mi.inputs[2].default_value=(.02,.03,.03,1);nt.links.new(wn.outputs[0],mi.inputs[0]);nt.links.new(mi.outputs[0],bs.inputs['Base Color']);grey=simple('True clay no material maps',(.36,.36,.36),.83)
gnd=simple('External neutral stage only',(.16,.18,.18),.9);bpy.ops.mesh.primitive_plane_add(size=30,location=(1.,1.,-.17));bpy.context.object.data.materials.append(gnd)
world=bpy.data.worlds.new('Muted sky');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.82,.95,1);world.node_tree.nodes['Background'].inputs[1].default_value=.57;sc.world=world;sun=bpy.data.lights.new('Raking day key','SUN');sun.energy=2.9;sun.angle=.085;sun.color=(1.,.95,.85);so=bpy.data.objects.new('Day key',sun);sc.collection.objects.link(so)
cam=bpy.data.cameras.new('Actual camera');co=bpy.data.objects.new('Actual camera',cam);sc.collection.objects.link(co);sc.camera=co;cam.clip_start=.02;cam.sensor_width=36.
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=32;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.resolution_x=620;sc.render.resolution_y=500;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=80;sc.view_settings.look='AgX - Medium High Contrast'
pose=(2.55,-2.35,1.70);target=(1.08,1.0,1.46)
views=[('01-actual-player-eye',pose,target,34,'near'),('02-matched-true-gray',pose,target,34,'clay'),('03-actual-ornament-close',(2.05,-.16,2.80),(1.1,1.0,2.52),45,'detail'),('04-actual-opposite',(0.05,4.2,1.70),(1.05,1.,1.42),33,'reverse'),('05-actual-wire',(1.10,-3.0,1.48),(1.10,1.0,1.48),36,'wire')]
records=[]
for name,pos,aim,l,kind in views:
 for o in tiers['Near']:o.hide_render=False
 for o in tiers['Far']:o.hide_render=True
 for o in stocks:o.hide_render=kind=='wire'
 sc.view_layers[0].material_override=grey if kind=='clay'else(wire if kind=='wire'else None);so.rotation_euler=Vector((-.48,-.84,-.35)if kind=='reverse'else(.68,.52,-.43)).to_track_quat('-Z','Y').to_euler();co.location=pos;co.rotation_euler=(Vector(aim)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;cam.type='ORTHO'if kind=='wire'else'PERSP';cam.ortho_scale=2.95;sc.render.filepath=str(r/'previews'/(name+'.jpg'));bpy.ops.render.render(write_still=True);records.append({'filename':name+'.jpg','camera':pos,'target':aim,'lens':l,'mode':kind});print('ALDERWICK ACTUAL',name,flush=True)
(r/'previews/camera-register.json').write_text(json.dumps({'engine':'Blender 4.3.2 CPU Cycles, actual source native GLBs and exact original receiving stock bodies. No simulated gameplay/GPU. Matched gray uses no maps. Actual camera eye height 1.70m.','views':records},indent=2)+'\n')
