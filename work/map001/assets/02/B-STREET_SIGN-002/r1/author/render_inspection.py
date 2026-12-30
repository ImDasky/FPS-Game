"""Actual original single-post source, neutral floor; rear physical attachment and clay/topology/scale views."""
from pathlib import Path
import sys,bpy
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();views=sys.argv[sys.argv.index('--')+2:];s=bpy.context.scene
obs=[q for q in bpy.data.objects if q.type=='MESH'];assert len(obs)==20 and sum(len(q.data.polygons)for q in obs)==8280;mats={q.name:q.data.materials[0]for q in obs}
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
floor=mat('Neutral diagnostic floor',(.25,.255,.24),.84);bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-.0004));bpy.context.object.data.materials.append(floor)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,e,w,h,c,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;aim(o,t);return o
world=bpy.data.worlds.new('Neutral diagnostic overcast');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.74,.78,.82,1);world.node_tree.nodes['Background'].inputs[1].default_value=.42;s.world=world
key=area('Broad daylight',(-1.6,-2.2,3.1),290,1.7,2.0,(1,.95,.89),(0,0,1.03));fill=area('Soft reflected exterior',(1.65,-.67,1.22),95,1.5,1.6,(.89,.95,1),(0,0,.98));back=area('Rear sky',(.6,2.1,2.8),115,1.2,1.4,(.98,.99,1),(0,0,1.05))
clay=mat('Actual textureless geometry',(.34,.36,.35),.68);wire=mat('Native topology witness',(.023,.026,.026),.55)
cam=bpy.data.cameras.new('Actual marker camera');co=bpy.data.objects.new('Actual marker camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.01
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=112;s.cycles.adaptive_threshold=.016;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={'beauty':((1.23,-3.1,1.72),(0,0,1.02),40,590,680),'rear-alternate':((-.99,2.88,1.65),(0,0,1.04),40,580,680),'neutral-legibility':((.08,-1.20,1.64),(0,-.045,1.49),49,560,650),'rear-attachment-detail':((-.32,.74,1.62),(0,.005,1.49),53,600,520),'clay':((.97,-2.6,1.56),(0,0,1.03),37,580,650),'topology':((.97,-2.6,1.56),(0,0,1.03),37,580,650),'scale':((1.27,-3.5,1.95),(.20,0,1.04),40,610,680)}
# 2m measured separate rod marks every 0.2m, not delivered prop.
a=mat('Scale pale',(.59,.59,.55),.77);b=mat('Scale dark',(.08,.08,.07),.75);rods=[]
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(.50,0,.1+.2*i));o=bpy.context.object;o.dimensions=(.023,.023,.2);o.data.materials.append(a if i%2==0 else b);o.hide_render=True;rods.append(o)
for n in views:
 for q in obs:
  for mod in list(q.modifiers):
   if mod.name=='Actual triangle topology':q.modifiers.remove(mod)
  q.data.materials[0]=clay if n in ('clay','topology')else mats[q.name]
  if n=='topology':
   if wire.name not in q.data.materials:q.data.materials.append(wire)
   mod=q.modifiers.new('Actual triangle topology','WIREFRAME');mod.thickness=.0003;mod.use_replace=False;mod.material_offset=1
 for q in rods:q.hide_render=n!='scale'
 if n in ('clay','topology'):
  key.location=(-1.3,-1.9,1.0);aim(key,(0,0,1.03));key.data.size=.84;fill.data.energy=50
 else:
  key.location=(-1.6,-2.2,3.1);aim(key,(0,0,1.03));key.data.size=1.7;fill.data.energy=95
 p,t,l,w,h=poses[n];co.location=p;aim(co,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(R/'previews'/(n+'.png'));bpy.ops.render.render(write_still=True);print('CANALWALK_ACTUAL_SOURCE',n,flush=True)
