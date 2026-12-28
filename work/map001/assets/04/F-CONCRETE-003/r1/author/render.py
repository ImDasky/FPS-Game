"""Actual CPU Cycles images from the packed authored geometry, near/far and same-topology no-coarse-relief witness. Ground material from the original CC0 concrete restored from project. No native renderer screenshot, no concept art."""
from pathlib import Path
import os,sys,math,json
import bpy
from mathutils import Vector
P=Path(__file__).resolve().parents[1];O=P/'proof'/'visual';O.mkdir(exist_ok=True,parents=True);hosts=Path(os.environ['FALLOW_HOST'])
bpy.ops.wm.open_mainfile(filepath=str(P/'author/Fallow_Curb_EDITABLE.blend'),load_ui=False);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('FALLOW_SAMPLES','42'));sc.cycles.use_denoising=False;sc.cycles.max_bounces=6;sc.render.resolution_x=960;sc.render.resolution_y=680;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.12
world=bpy.data.worlds.new('natural gray outdoor sky');sc.world=world;world.use_nodes=True;bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.78,.87,1.,1.);bg.inputs[1].default_value=.48
objs={k:bpy.data.objects['Fallow_'+k]for k in ('Near','Far','SmoothControl')}
for o in objs.values():o.hide_viewport=False
orig=objs['Near'].data.materials[0]
def mat(name,col,rough=.74):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m
clay=mat('neutral untextured sculpture',(.38,.38,.38),.82)
wire=mat('literal triangulation overlay',(.43,.44,.45),.82);t=wire.node_tree;w=t.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs['Size'].default_value=.42;mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.46,.46,.45,1.);mix.inputs[2].default_value=(.035,.07,.08,1.);t.links.new(w.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],t.nodes['Principled BSDF'].inputs[0])
floor=mat('Original photo concrete at actual 1.4m repeat',(.41,.40,.37),.83);t=floor.node_tree;b=t.nodes['Principled BSDF'];tx=t.nodes.new('ShaderNodeTexCoord');m=t.nodes.new('ShaderNodeVectorMath');m.operation='SCALE';m.inputs['Scale'].default_value=1/1.4;t.links.new(tx.outputs['Object'],m.inputs[0])
for ch,slot,cs in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(hosts/'donors/textures'/('TEX_URB_Concrete_Cast_001_'+ch+'.png')));n.image.colorspace_settings.name=cs;t.links.new(m.outputs[0],n.inputs[0])
 if ch=='NormalGL':nn=t.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.60;t.links.new(n.outputs[0],nn.inputs['Color']);t.links.new(nn.outputs[0],b.inputs[slot])
 else:t.links.new(n.outputs[0],b.inputs[slot])
bpy.ops.mesh.primitive_plane_add(size=10,location=(0,0,-.00001));ground=bpy.context.object;ground.data.materials.append(floor)
def aim(ob,t):ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler()
def sun(name,loc,energy,soft,color):
 bpy.ops.object.light_add(type='SUN',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.angle=soft;o.data.color=color;aim(o,(0,0,0));return o
light=sun('Directional outdoor sun',(1,-.9,.43),2.15,.095,(1,.88,.73));bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.sensor_width=36;cam.data.clip_start=.002;cam.data.clip_end=60
poses={'beauty':((.155,-.232,.135),(.0,.0,.021),58),'fracture':((-.154,.221,.116),(0,0,.024),60),'neutral':((-.154,.221,.116),(0,0,.024),60),'neutral-control':((-.154,.221,.116),(0,0,.024),60),'topology':((-.154,.221,.116),(0,0,.024),60),'far':((.155,-.232,.135),(0,0,.021),58),'reversed':((.155,-.232,.135),(0,0,.021),58),'player-ground':((.77,-.52,1.55),(0,0,.017),36)}
for label in sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else poses:
 loc,tar,lens=poses[label];cam.location=loc;cam.data.lens=lens;aim(cam,tar);light.location=(-1,.7,.20)if label in ('neutral','neutral-control','topology','fracture','reversed')else(1,-.9,.43);aim(light,(0,0,0));light.data.color=(1,1,1)if label in('neutral','neutral-control','topology')else(1,.91,.79);light.data.angle=.045 if label.startswith('neutral')else .095;light.data.energy=2.2
 use='SmoothControl'if label=='neutral-control'else'Far'if label=='far'else'Near'
 for key,ob in objs.items():
  ob.hide_render=key!=use;ob.data.materials.clear();ob.data.materials.append(wire if label=='topology'else clay if label.startswith('neutral')else orig)
 ground.data.materials[0]=clay if label.startswith('neutral') or label=='topology' else floor
 sc.render.filepath=str(O/(label+'.png'));bpy.ops.render.render(write_still=True);print('FALLOW_FRAME',label,flush=True)
