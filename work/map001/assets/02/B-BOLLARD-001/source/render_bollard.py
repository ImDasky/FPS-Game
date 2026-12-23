"""Actual Blender render of the fictional decorative prop; not a product or safety design."""
from pathlib import Path
import bpy,math,json
from mathutils import Vector
p=Path(__file__).resolve().parents[1];bpy.ops.wm.open_mainfile(filepath=str(p/'source/B-BOLLARD-001-Editable.blend'));sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.014;sc.cycles.use_denoising=False;sc.cycles.seed=42;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=900;sc.render.resolution_y=720;sc.view_settings.view_transform='AgX'
near=list(bpy.data.collections['LOD0 editable original'].objects);far=list(bpy.data.collections['LOD1 editable original'].objects);ob=near+far;orig={o.name:o.data.materials[0] for o in ob}
def mat(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=r;return m
clay=mat('Solid gray textureless witness',(.43,.43,.43,1),.75);stage=mat('Neutral stage not delivered geometry',(.22,.23,.23,1),.83)
bpy.ops.mesh.primitive_plane_add(size=50,location=(0,0,-.0002));floor=bpy.context.object;floor.data.materials.append(stage)
world=bpy.data.worlds.new('Neutral studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Strength'].default_value=.28;sc.world=world
def area(name,pos,target,power,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=area('Large soft directional',(-1.4,-1.8,2.7),(0,0,.45),250,1.5);fill=area('Opposed fill',(1.4,.8,1.8),(0,0,.4),100,1.3);cd=bpy.data.cameras.new('Review');cam=bpy.data.objects.new('Review',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.clip_start=.01
def shot(name,which,loc,aim,lens,gray=False,lift=False,low=False):
 for o in ob:
  o.hide_render=o not in which;o.hide_set(o not in which);o.data.materials[0]=clay if gray else orig[o.name];o.location.z=.015 if lift and o in which and not o.name.startswith('Grounded') else 0
 key.location=(-.45,-.6,.20) if low else (-1.4,-1.8,2.7);key.rotation_euler=(Vector((0,0,.20 if low else .45))-key.location).to_track_quat('-Z','Y').to_euler();key.data.energy=48 if low else 250;key.data.size=.5 if low else 1.5
 cam.location=loc;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
 sc.render.filepath=str(p/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
shot('01-beauty',near,(1.2,-1.6,1.05),(0,0,.44),57)
shot('02-reverse-neutral',near,(-1.3,1.5,1.02),(0,0,.44),55)
shot('03-base-contact-close',near,(.37,-.48,.19),(0,0,.075),70,low=True)
shot('04-base-contact-clay',near,(.37,-.48,.19),(0,0,.075),70,gray=True,low=True)
shot('05-base-lifted-negative-clay',near,(.37,-.48,.19),(0,0,.075),70,gray=True,lift=True,low=True)
shot('06-cap-close',near,(.38,-.50,1.11),(0,0,.868),70)
shot('07-near10m',near,(4,-9.1,1.65),(0,0,.45),50)
shot('08-far10m',far,(4,-9.1,1.65),(0,0,.45),50)
