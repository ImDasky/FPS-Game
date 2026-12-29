from pathlib import Path
import sys,bpy,json,hashlib
from mathutils import Vector
r=Path(sys.argv[sys.argv.index('--')+1]).resolve();base=Path(sys.argv[-1]).resolve();P=r/'production';O=r/'previews';O.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=36;s.cycles.use_denoising=False;s.cycles.max_bounces=3;s.cycles.adaptive_threshold=.015;s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=640;s.render.resolution_y=416;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
m=bpy.data.materials.new('Actual clay test: NO normal map, PBR, albedo, roughness textures, ambient occlusion maps or noise.');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.51,.51,.51,1);b.inputs['Roughness'].default_value=.83;b.inputs['Specular IOR Level'].default_value=.25
def obj(p):
 bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.data.materials.clear();o.data.materials.append(m);return o
a=obj(base/'production/SM_Heathwyn_1_1_Near.obj');c=obj(P/'SM_Heathwyn_1_1_CloseCombs.obj')
me=bpy.data.meshes.new('Physical planar negative');me.from_pydata([(.66666,-.1392,1.834),(1.33334,-.1392,1.834),(1.33334,-.1392,2.417),(.66666,-.1392,2.417)],[],[(0,1,2,3)]);me.update();flat=bpy.data.objects.new('No relief reference',me);s.collection.objects.link(flat);me.materials.append(m)
s.world=bpy.data.worlds.new('Neutral courtyard ambient');s.world.use_nodes=True;bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.78,.82,.86,1);bg.inputs[1].default_value=.18
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
li=bpy.data.lights.new('True shallow rake across rather than along comb marks',type='SUN');li.energy=3.5;li.angle=.016;sun=bpy.data.objects.new('cross-rake',li);s.collection.objects.link(sun);sun.location=(.68,-.53,4.4);target=(1.04,-.141,2.129);aim(sun,target)
cd=bpy.data.cameras.new('registered R2 -> R2.1 physical near field');cam=bpy.data.objects.new('Fixed close camera',cd);s.collection.objects.link(cam);s.camera=cam;cam.location=(.984,-.488,2.145);aim(cam,target);cd.lens=43;cd.clip_start=.012
rows=[]
for o,n in [(a,'01-original-R2-gray'),(c,'02-new-contact-gray'),(flat,'03-truly-flat-gray')]:
 for q in [a,c,flat]:q.hide_render=q!=o
 p=O/(n+'.png');s.render.filepath=str(p);bpy.ops.render.render(write_still=True);rows.append({'name':n,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
 (r/'evidence/registered-gray-revision.json').write_text(json.dumps({'camera':[.984,-.488,2.145],'target':list(target),'lighting':'Identical sun, world, neutral brush, resolution, seed, lens and transforms in all arms. CPU Blender. No maps.','frames':rows},indent=2)+'\n')
