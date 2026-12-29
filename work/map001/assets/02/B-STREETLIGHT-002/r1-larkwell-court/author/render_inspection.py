"""Actual independently reopened original packed source inspection images; stage lights and ruler are diagnostic only, not inside native asset."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();views=sys.argv[sys.argv.index('--')+2:];s=bpy.context.scene
obs=[o for o in bpy.data.objects if o.type=='MESH'];mats={o.name:o.data.materials[0]for o in obs}
assert len(obs)==17 and sum(len(o.data.polygons)for o in obs)==14472 and not [o for o in bpy.data.objects if o.type=='LIGHT']
opal=bpy.data.materials['Larkwell | opal'];em=opal.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];warm_strength=opal['static_warm_appearance_preview_strength']
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,w,sx,sy,col,t):
 d=bpy.data.lights.new(n,'AREA');d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.energy=w;d.color=col
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;aim(o,t);return o
world=bpy.data.worlds.new('Neutral daylight diagnostic');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.73,.78,.82,1);world.node_tree.nodes['Background'].inputs[1].default_value=.43;s.world=world
floor=mat('Separate neutral stage surface',(.22,.235,.23),.75)
bpy.ops.mesh.primitive_plane_add(size=150,location=(0,0,-.0002));bpy.context.object.data.materials.append(floor)
key=area('Large soft courtyard sky',(-1.45,-1.23,2.22),235,1.35,1.7,(1,.96,.90),(0,0,.54))
fill=area('Wall bounce',(1.2,-.35,1.0),90,1.,1.5,(.84,.94,1),(0,0,.56))
back=area('Rim daylight edge',(.6,1.32,1.88),210,1.4,1.2,(.98,.99,1),(0,0,.57))
clay=mat('Geometry-only neutral clay, no texture or normal map',(.33,.35,.36),.68);wiremat=mat('Actual wire witness',(.023,.024,.026),.50)
cam=bpy.data.cameras.new('Actual asset camera');co=bpy.data.objects.new('Actual asset camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.006
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=144;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.012;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.view_settings.view_transform='AgX';s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
poses={'beauty':((.82,-1.36,1.06),(0,0,.486),49,540,670),'hood':((.23,-.55,.934),(0,0,.811),50,610,490),'warm':((.23,-.55,.934),(0,0,.811),50,610,490),'alternate':((-.72,1.42,.96),(0,0,.48),49,500,640),'neutral':((.03,-1.61,.76),(0,0,.48),53,500,660),'clay':((.47,-.98,.94),(0,0,.49),40,540,650),'topology':((.68,-1.10,.87),(0,0,.49),47,520,650),'first-person':((.32,-.70,1.65),(0,0,.52),41,600,625),'scale':((.71,-1.63,1.55),(.17,0,.54),46,570,640)}
rods=[];w=mat('1m reference white',(.57,.57,.56),.75);d=mat('Measured 10cm reference dark',(.07,.07,.07),.72)
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(.27,0,.05+i*.1));o=bpy.context.object;o.dimensions=(.014,.014,.1);o.data.materials.append(w if i%2==0 else d);o.hide_render=True;rods.append(o)
for k in views:
 for o in obs:
  for x in list(o.modifiers):
   if x.name=='Actual topology':o.modifiers.remove(x)
  o.data.materials[0]=clay if k in ('clay','topology')else mats[o.name]
  if k=='topology':
   if wiremat.name not in o.data.materials:o.data.materials.append(wiremat)
   mod=o.modifiers.new('Actual topology','WIREFRAME');mod.thickness=.00035;mod.use_even_offset=True;mod.use_replace=False;mod.material_offset=1
 for o in rods:o.hide_render=k!='scale'
 em.default_value=warm_strength if k=='warm'else 0.
 if k in ('clay','topology'):
  key.location=(-1.45,-1.15,.85);aim(key,(0,0,.49));key.data.size=.75;fill.data.energy=34
 else:
  key.location=(-1.45,-1.23,2.22);aim(key,(0,0,.54));key.data.size=1.35;fill.data.energy=90
 pos,target,lens,wid,hei=poses[k];co.location=pos;aim(co,target);cam.lens=lens;s.render.resolution_x=wid;s.render.resolution_y=hei
 (R/'previews').mkdir(exist_ok=True);s.render.filepath=str(R/'previews'/(k+'.png'));bpy.ops.render.render(write_still=True);print('LARKWELL_ACTUAL_SOURCE_RENDER',k,flush=True)
