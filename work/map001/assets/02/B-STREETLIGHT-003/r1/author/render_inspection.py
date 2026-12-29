"""Actual original editable source inspection. Detached neutral stage, no concept or GPU claim."""
from pathlib import Path
import sys,bpy
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();views=sys.argv[sys.argv.index('--')+2:];s=bpy.context.scene
obs=[o for o in bpy.data.objects if o.type=='MESH'];assert len(obs)==16 and sum(len(o.data.polygons)for o in obs)==7584
mats={o.name:o.data.materials[0]for o in obs}
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
wall=mat('Separate neutral diagnostic wall',(0.26,.255,.24),.86);bpy.ops.mesh.primitive_cube_add(size=2,location=(0,.065,0));w=bpy.context.object;w.dimensions=(8,.13,8);w.data.materials.append(wall)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,e,w,h,c,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;aim(o,t);return o
world=bpy.data.worlds.new('Neutral overcast diagnostic');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.73,.78,.82,1);world.node_tree.nodes['Background'].inputs[1].default_value=.46;s.world=world
key=area('Broad daylight',(-.8,-1.0,.72),82,.80,.7,(1,.96,.90),(0,-.2,.07));fill=area('Bounce',(.80,-.93,-.38),46,.70,.5,(.89,.95,1),(0,-.24,.02))
clay=mat('Textureless real geometry',(.34,.36,.36),.68);wire=mat('Physical topology witness',(.027,.029,.028),.55)
cam=bpy.data.cameras.new('Actual source camera');co=bpy.data.objects.new('Actual source camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.01
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=112;s.cycles.adaptive_threshold=.016;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={'beauty':((.58,-.88,-.26),(0,-.22,.05),47,580,550),'alternate':((-.56,-.90,.23),(0,-.21,.05),47,580,550),
'neutral':((.025,-.78,-.34),(0,-.20,.06),46,560,520),'clay':((.47,-.81,-.20),(0,-.21,.06),50,560,520),
'topology':((.47,-.81,-.20),(0,-.21,.06),50,560,520),'scale':((.56,-1.22,-.30),(.08,-.19,.06),43,580,540)}
# Meter scale diagnostic only: 0.5 m rod, ten 5cm marks, situated alongside asset.
extr=[];light=mat('Scale marks pale',(.66,.66,.59),.7);dark=mat('Scale marks dark',(.065,.065,.06),.78)
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(.33,-.02,-.20+.025+.05*i));o=bpy.context.object;o.dimensions=(.012,.012,.05);o.data.materials.append(light if i%2==0 else dark);o.hide_render=True;extr.append(o)
for n in views:
 for o in obs:
  for mod in list(o.modifiers):
   if mod.name=='Real topology witness':o.modifiers.remove(mod)
  o.data.materials[0]=clay if n in ('clay','topology')else mats[o.name]
  if n=='topology':
   if wire.name not in o.data.materials:o.data.materials.append(wire)
   w=o.modifiers.new('Real topology witness','WIREFRAME');w.thickness=.00028;w.use_replace=False;w.material_offset=1
 for o in extr:o.hide_render=n!='scale'
 if n in ('clay','topology'):
  key.location=(-.72,-.8,.12);aim(key,(0,-.25,.02));key.data.size=.42;fill.data.energy=25
 else:key.location=(-.8,-1,.72);aim(key,(0,-.2,.07));key.data.size=.8;fill.data.energy=46
 p,t,l,w,h=poses[n];co.location=p;aim(co,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(R/'previews'/(n+'.png'));bpy.ops.render.render(write_still=True);print('BROOKMERE_ACTUAL',n,flush=True)
