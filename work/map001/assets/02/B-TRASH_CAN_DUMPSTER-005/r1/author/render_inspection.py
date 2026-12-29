"""Actual source asset inspection renders from the independently reopened packed .blend. No concept generation or in-engine GPU claim."""
import sys,bpy
from pathlib import Path
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();views=sys.argv[sys.argv.index('--')+2:];s=bpy.context.scene
obs=[o for o in bpy.data.objects if o.type=='MESH'];mats={o.name:o.data.materials[0] for o in obs};assert sum(len(o.data.polygons)for o in obs)==8208
def mat(n,col,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,p,wat,w,h,color,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=wat;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=color
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=p;aim(o,target);return o
world=bpy.data.worlds.new('Diagnostic overcast daylight');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.76,.80,.84,1);world.node_tree.nodes['Background'].inputs[1].default_value=.38;s.world=world
stage=mat('Neutral diagnostic ground—not delivered asset',(.31,.315,.296),.87);bpy.ops.mesh.primitive_plane_add(size=150,location=(0,0,-.0003));bpy.context.object.data.materials.append(stage)
key=area('Broad sky key',(-1.42,-1.48,2.23),230,1.4,1.5,(1,.95,.88),(0,0,.45))
fill=area('Cool ambient bounce',(1.41,-.2,1.1),85,1.0,1.7,(.88,.96,1),(0,0,.45))
back=area('Tall rear bounce',(.5,1.64,1.97),135,1.,1.35,(.97,.99,1),(0,0,.56))
clay=mat('Geometry only, rough diffuse',(.34,.36,.37),.67)
wiremat=mat('Physical topology line',(.018,.021,.022),.5)
cam=bpy.data.cameras.new('Actual inspection camera');co=bpy.data.objects.new('Actual inspection camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.01
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=192;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.012;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG';s.render.resolution_percentage=100
poses={'beauty':((.95,-1.69,1.22),(0,0,.46),52,640,640),'alternate':((-.95,1.60,1.20),(0,0,.45),50,600,610),'mouth':((.16,-.70,.79),(0,0,.746),45,620,430),'neutral':((.06,-1.85,1.01),(0,0,.45),53,600,600),'clay':((.87,-1.6,1.15),(0,0,.46),48,600,590),'topology':((.87,-1.6,1.15),(0,0,.46),48,600,590),'first-person':((.50,-1.2,1.65),(0,0,.57),36,640,540),'scale':((.90,-2.10,1.42),(.18,0,.50),45,620,620),'cast-cover-detail':((.37,-.68,1.01),(0,0,.811),55,620,430)}
# Scale-reference is a measured 1m rod, separate from source asset, only in the scale view.
rodmat=mat('Diagnostic scale rod white',(.56,.56,.56),.77);dark=mat('Measured 10cm markers',(.07,.07,.07),.70);extras=[]
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(.55,0,.05+i*.1));o=bpy.context.object;o.dimensions=(.021,.021,.1);o.data.materials.append(rodmat if i%2==0 else dark);extras.append(o);o.hide_render=True
for k in views:
 for o in obs:
  for w in list(o.modifiers):
   if w.name=='Topology witness':o.modifiers.remove(w)
  o.data.materials[0]=clay if k in ('clay','topology') else mats[o.name]
  if k=='topology':
   if wiremat.name not in o.data.materials:o.data.materials.append(wiremat)
   w=o.modifiers.new('Topology witness','WIREFRAME');w.thickness=.00055;w.use_replace=False;w.use_even_offset=True;w.material_offset=1
 for o in extras:o.hide_render=k!='scale'
 if k in ('clay','topology'):key.location=(-1.5,-1.64,.75);aim(key,(0,0,.48));key.data.size=.80;fill.data.energy=32
 else:key.location=(-1.42,-1.48,2.23);aim(key,(0,0,.45));key.data.size=1.5;fill.data.energy=85
 pos,target,lens,w,h=poses[k];co.location=pos;aim(co,target);cam.lens=lens;s.render.resolution_x=w;s.render.resolution_y=h
 (R/'previews').mkdir(exist_ok=True);s.render.filepath=str(R/'previews'/(k+'.png'));bpy.ops.render.render(write_still=True);print('BRANWICK_ACTUAL_IMAGE',k,flush=True)
