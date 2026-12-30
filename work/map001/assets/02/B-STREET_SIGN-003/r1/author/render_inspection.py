"""Actual original civic emblem independent source inspection. Neutral wall stage and optional detached rear view."""
from pathlib import Path
import sys,bpy
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();views=sys.argv[sys.argv.index('--')+2:];s=bpy.context.scene
obs=[q for q in bpy.data.objects if q.type=='MESH'];assert len(obs)==15 and sum(len(q.data.polygons)for q in obs)==8072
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
cam=bpy.data.cameras.new('Original civic emblem camera');co=bpy.data.objects.new('Actual source camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.004
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=112;s.cycles.adaptive_threshold=.016;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={'beauty':((.38,-.94,.18),(0,-.033,0),54,620,620),'direct-legibility':((0,-.94,.02),(0,-.033,0),53,650,650),
       'rear-alternate':((-.37,.83,.18),(0,-.033,0),50,620,620),'edge-detail':((.47,-.25,.13),(.12,-.035,0),53,650,540),
       'clay':((.38,-.94,.18),(0,-.033,0),54,620,620),'topology':((.38,-.94,.18),(0,-.033,0),54,620,620),
       'scale':((.31,-1.18,.17),(-.025,-.033,-.03),48,650,650)}
# 0.5m scale witness separate, actual measured ten alternating 5cm segments.
a=mat('Scale pale',(.59,.59,.54),.76);b=mat('Scale dark',(.07,.076,.071),.74);rods=[]
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.31,-.005,-.25+.025+.05*i));o=bpy.context.object;o.dimensions=(.014,.014,.05);o.data.materials.append(a if i%2==0 else b);o.hide_render=True;rods.append(o)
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
 p,t,l,w,h=poses[name];co.location=p;aim(co,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(R/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('MEREGATE_ACTUAL_SOURCE',name,flush=True)
