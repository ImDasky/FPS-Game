"""Actual original Kinsley editable mesh inspection. Neutral floor/wall stages explicitly diagnostic."""
from pathlib import Path
import sys,bpy
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();views=sys.argv[sys.argv.index('--')+2:];s=bpy.context.scene
obs=[q for q in bpy.data.objects if q.type=='MESH'];assert len(obs)==9 and sum(len(q.data.polygons)for q in obs)==15552
mats={q.name:q.data.materials[0]for q in obs}
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
floor=mat('Neutral stage floor, not delivered',(.24,.246,.232),.82);bpy.ops.mesh.primitive_plane_add(size=150,location=(0,0,-.0003));bpy.context.object.data.materials.append(floor)
wallmat=mat('Neutral diagnostic wall',(.28,.29,.275),.83);bpy.ops.mesh.primitive_cube_add(size=2,location=(0,.16,.6));wall=bpy.context.object;wall.dimensions=(6,.05,6);wall.data.materials.append(wallmat);wall.hide_render=True
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,e,w,h,c,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;aim(o,t);return o
world=bpy.data.worlds.new('Neutral overcast');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.78,.83,1);world.node_tree.nodes['Background'].inputs[1].default_value=.41;s.world=world
key=area('Soft daylight',(-1.2,-1.30,1.81),155,1.25,1.35,(1,.96,.89),(0,0,.36));fill=area('Ambient bounce',(1.25,-.33,1.02),68,1.1,1.2,(.88,.94,1),(0,0,.36));back=area('Rear bounce',(.45,1.5,1.65),95,.9,1.15,(.98,1,1),(0,0,.36))
clay=mat('Textureless actual source geometry',(.34,.36,.36),.68);wire=mat('Visible native triangle topology',(.024,.027,.027),.52)
cam=bpy.data.cameras.new('Actual source camera');co=bpy.data.objects.new('Actual source camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.009
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=128;s.cycles.adaptive_threshold=.014;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={'beauty':((.76,-1.32,1.04),(0,0,.35),51,620,610),'rear-alternate':((-.72,1.21,.96),(0,0,.335),52,580,570),
'top-opening':((.19,-.51,1.23),(0,0,.59),47,590,520),'neutral':((.04,-1.42,.89),(0,0,.34),53,580,570),
'clay':((.65,-1.18,.99),(0,0,.34),51,570,560),'topology':((.65,-1.18,.99),(0,0,.34),51,570,560),
'first-person-wall-side':((.55,-1.02,1.65),(0,.025,.45),35,620,540),
'perforation-detail':((.14,-.54,.44),(0,-.04,.37),50,620,500),
'shell-only-clay-control':((.47,-.95,.87),(0,0,.365),55,600,550),
'scale':((.76,-1.56,1.14),(.20,0,.39),44,570,560)}
# Separate measured 1m rod; diagnostic only.
a=mat('Scale pale marks',(.57,.58,.55),.77);b=mat('Scale dark marks',(.08,.08,.07),.75);extr=[]
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(.43,0,.05+.1*i));q=bpy.context.object;q.dimensions=(.018,.018,.1);q.data.materials.append(a if i%2==0 else b);q.hide_render=True;extr.append(q)
for name in views:
 wall.hide_render=name!='first-person-wall-side'
 for q in obs:
  q.hide_render=name=='shell-only-clay-control' and not q.name.startswith('Continuously_Punched_D_Curved_Front_Skin')
  for mod in list(q.modifiers):
   if mod.name=='Actual triangle topology':q.modifiers.remove(mod)
  q.data.materials[0]=clay if name in ('clay','topology','shell-only-clay-control')else mats[q.name]
  if name=='topology':
   if wire.name not in q.data.materials:q.data.materials.append(wire)
   mod=q.modifiers.new('Actual triangle topology','WIREFRAME');mod.thickness=.00022;mod.use_replace=False;mod.material_offset=1
 for q in extr:q.hide_render=name!='scale'
 if name in ('clay','topology','shell-only-clay-control'):
  key.location=(-1.2,-1.0,.60);aim(key,(0,0,.35));key.data.size=.58;fill.data.energy=36
 else:
  key.location=(-1.2,-1.30,1.81);aim(key,(0,0,.36));key.data.size=1.25;fill.data.energy=68
 p,t,l,w,h=poses[name];co.location=p;aim(co,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(R/'r11-previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('KINSLEY_ACTUAL_SOURCE',name,flush=True)
