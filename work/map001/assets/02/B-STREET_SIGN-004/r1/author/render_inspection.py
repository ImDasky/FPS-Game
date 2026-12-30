"""Actual original notice board independent source inspection. Neutral wall stage and optional detached rear view."""
from pathlib import Path
import sys,bpy
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();views=sys.argv[sys.argv.index('--')+2:];s=bpy.context.scene
obs=[q for q in bpy.data.objects if q.type=='MESH'];assert len(obs)==20 and sum(len(q.data.polygons)for q in obs)==5448
mats={q.name:q.data.materials[0]for q in obs}
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
wallmat=mat('Diagnostic wall only',(.26,.266,.25),.84);bpy.ops.mesh.primitive_cube_add(size=2,location=(0,.055,0));wall=bpy.context.object;wall.dimensions=(4,.11,4);wall.data.materials.append(wallmat)
def aim(q,t):q.rotation_euler=(Vector(t)-q.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,e,w,h,c,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=c;q=bpy.data.objects.new(n,d);s.collection.objects.link(q);q.location=p;aim(q,t);return q
world=bpy.data.worlds.new('Diagnostic neutral overcast');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.74,.78,.82,1);world.node_tree.nodes['Background'].inputs[1].default_value=.42;s.world=world
key=area('Broad daylight',(-.85,-.88,.70),104,.85,.70,(1,.95,.89),(0,-.02,0))
fill=area('Soft reflected light',(.92,-.76,-.09),39,.7,.8,(.89,.95,1),(0,-.02,0))
rear=area('Rear inspection light',(.7,.82,.35),85,.75,.6,(.96,.98,1),(0,0,0));rear.hide_render=True
clay=mat('Textureless actual plate, geometry only',(.34,.36,.35),.66);wire=mat('Actual topology witness',(.026,.028,.027),.52)
cam=bpy.data.cameras.new('Original notice board camera');co=bpy.data.objects.new('Actual source camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.004
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=112;s.cycles.adaptive_threshold=.016;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={'beauty':((.36,-1.00,.21),(0,-.034,0),53,680,555),'direct-legibility':((0,-1.01,.02),(0,-.033,0),53,760,550),
       'rear-alternate':((-.40,.86,.17),(0,-.033,0),50,680,550),'edge-detail':((.43,-.38,.28),(.08,-.055,.113),59,650,530),
       'clay':((.36,-1.00,.21),(0,-.034,0),53,680,555),'topology':((.36,-1.00,.21),(0,-.034,0),53,680,555),
       'scale':((.31,-1.25,.17),(-.025,-.033,-.04),48,700,630)}
# 0.5m scale witness separate, actual measured ten alternating 5cm segments.
a=mat('Scale pale',(.59,.59,.54),.76);b=mat('Scale dark',(.07,.076,.071),.74);rods=[]
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.35,-.005,-.25+.025+.05*i));o=bpy.context.object;o.dimensions=(.014,.014,.05);o.data.materials.append(a if i%2==0 else b);o.hide_render=True;rods.append(o)
for name in views:
 wall.hide_render=name=='rear-alternate';rear.hide_render=name!='rear-alternate'
 for q in obs:
  for mod in list(q.modifiers):
   if mod.name=='Real topology witness':q.modifiers.remove(mod)
  q.data.materials[0]=clay if name in ('clay','topology')else mats[q.name]
  if name=='topology':
   if wire.name not in q.data.materials:q.data.materials.append(wire)
   mod=q.modifiers.new('Real topology witness','WIREFRAME');mod.thickness=.00019;mod.use_replace=False;mod.material_offset=1
 for q in rods:q.hide_render=name!='scale'
 if name in ('clay','topology'):
  key.location=(-.7,-.81,.17);aim(key,(0,-.02,0));key.data.size=.45;fill.data.energy=26
 else:
  key.location=(-.85,-.88,.70);aim(key,(0,-.02,0));key.data.size=.85;fill.data.energy=39
 p,t,l,w,h=poses[name];co.location=p;aim(co,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(R/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('ORCHARD_ACTUAL_SOURCE',name,flush=True)
