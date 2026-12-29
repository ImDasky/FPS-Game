"""Actual reopened packed-source canopy inspection. Neutral wall/floor and metre rod are diagnostic fixtures only; not the original Wicklow visual mesh."""
from pathlib import Path
import sys,bpy
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();views=sys.argv[sys.argv.index('--')+2:];s=bpy.context.scene
obs=[o for o in bpy.data.objects if o.type=='MESH'];mats={o.name:o.data.materials[0]for o in obs};assert len(obs)==18 and sum(len(o.data.polygons)for o in obs)==3244
# Same 2.90m measured reference mount used by native receiving collision test; actual source object local datum kept in original master.
for o in obs:o.location.z+=2.90
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,w,sx,sy,col,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=w;d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;aim(o,t);return o
def slab(n,center,dim,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.name=n;o.dimensions=dim;o.data.materials.append(material);return o
world=bpy.data.worlds.new('Neutral overcast courtyard studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.76,.8,.84,1);world.node_tree.nodes['Background'].inputs[1].default_value=.30;s.world=world
wallm=mat('Diagnostic neutral facade only—not Wicklow visual geometry',(.40,.405,.386),.88);floorm=mat('Diagnostic ground only',(.21,.22,.215),.87)
# Modular neutral host wall with honest clear doorway; no decorative fake building asset.
stage=[]
stage.append(slab('Diagnostic upper host plane',(0,.10,2.60),(4,.20,.80),wallm))
stage.append(slab('Diagnostic left pier',(-1.30,.10,1.10),(1.40,.20,2.20),wallm));stage.append(slab('Diagnostic right pier',(1.30,.10,1.10),(1.40,.20,2.20),wallm))
bpy.ops.mesh.primitive_plane_add(size=150,location=(0,0,-.0002));bpy.context.object.name='Diagnostic ground';bpy.context.object.data.materials.append(floorm)
key=area('Diffuse sky reflection',(-2.0,-2.9,4.4),370,2.8,2.2,(1,.96,.91),(0,-.35,2.7))
fill=area('Cool storefront bounce',(2.1,-1.2,2.0),130,2.0,1.6,(.85,.94,1),(0,-.35,2.6))
edge=area('Light cross from street',(.9,-1.1,3.6),115,.85,2.1,(.98,.99,1),(0,-.35,2.8))
clay=mat('Actual textureless relief',(.32,.34,.35),.67);wire=mat('Actual triangle witness',(.02,.023,.027),.5)
cam=bpy.data.cameras.new('Actual geometry inspection camera');co=bpy.data.objects.new('Actual geometry inspection camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.01
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=144;s.cycles.adaptive_threshold=.012;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.view_settings.view_transform='AgX';s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
poses={
'beauty':((1.65,-2.55,3.27),(0,-.36,2.73),44,670,540),
'soffit':((1.03,-1.61,2.26),(0,-.33,2.70),41,670,540),
'deck':((.72,-1.62,3.72),(0,-.38,2.83),43,670,510),
'alternate':((-1.55,-2.50,2.50),(0,-.37,2.69),43,620,540),
'neutral':((.03,-2.65,2.84),(0,-.37,2.72),48,650,460),
'clay':((1.05,-1.90,3.35),(0,-.37,2.75),39,620,510),
'topology':((1.18,-1.95,2.34),(0,-.38,2.72),39,620,510),
'first-person':((.25,-1.65,1.65),(0,-.28,2.65),34,650,560),
'scale':((1.74,-3.35,2.30),(.25,-.28,2.42),43,650,650)}
rs=[];w=mat('Diagnostic metre white',(.57,.57,.56),.74);d=mat('Diagnostic 10cm dark',(.08,.08,.08),.72)
for i in range(10):
 o=slab('Measured independent ruler '+str(i),(1.08,-.01,1.90+.05+i*.10),(.022,.022,.10),w if i%2==0 else d);o.hide_render=True;rs.append(o)
for k in views:
 for o in obs:
  for m in list(o.modifiers):
   if m.name=='Actual topology':o.modifiers.remove(m)
  o.data.materials[0]=clay if k in ('clay','topology')else mats[o.name]
  if k=='topology':
   if wire.name not in o.data.materials:o.data.materials.append(wire)
   m=o.modifiers.new('Actual topology','WIREFRAME');m.thickness=.00065;m.use_replace=False;m.use_even_offset=True;m.material_offset=1
 for o in rs:o.hide_render=k!='scale'
 if k in ('clay','topology'):key.location=(-2.,-2.,3.15);aim(key,(0,-.34,2.75));key.data.size=1.20;fill.data.energy=36
 else:key.location=(-2.,-2.9,4.4);aim(key,(0,-.35,2.70));key.data.size=2.8;fill.data.energy=130
 pos,target,lens,wid,hei=poses[k];co.location=pos;aim(co,target);cam.lens=lens;s.render.resolution_x=wid;s.render.resolution_y=hei
 (R/'previews').mkdir(exist_ok=True);s.render.filepath=str(R/'previews'/(k+'.png'));bpy.ops.render.render(write_still=True);print('ALDEN_ACTUAL_SOURCE_RENDER',k,flush=True)
