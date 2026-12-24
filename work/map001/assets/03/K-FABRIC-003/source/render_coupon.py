"""Render actual native Godot coupon OBJ, not an invented mesh. No outside textures, audio or models."""
import sys,math,json,bpy
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];obj=Path(args[0]);out=Path(args[1]);out.mkdir(parents=True,exist_ok=True)
vs=[];ns=[];faces=[]
with obj.open() as f:
 for l in f:
  ss=l.strip().split()
  if not ss:continue
  if ss[0]=='v':vs.append(tuple(map(float,ss[1:4])))
  elif ss[0]=='vn':ns.append(tuple(map(float,ss[1:4])))
  elif ss[0]=='f':faces.append(tuple(int(t.split('/')[0])-1 for t in ss[1:]))
assert len(vs)==len(ns)==12896 and len(faces)==24960
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU'
s.cycles.samples=96;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.012;s.cycles.seed=4578;s.cycles.max_bounces=4
s.render.resolution_x=640;s.render.resolution_y=412;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='None'
w=bpy.data.worlds.new('neutral softbox');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.47,.51,.55,1);w.node_tree.nodes['Background'].inputs[1].default_value=.34
def lin(x):return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
def material(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*[lin(x) for x in c],1);b.inputs['Roughness'].default_value=r;b.inputs['IOR'].default_value=1.47;return m
cloth=material('Original opaque coated strand',(.18,.20,.19),.48);clay=material('Clay proof: geometry alone',(.59,.62,.60),.68)
warm=material('BG test card / ceramic',(.61,.43,.29),.67);cool=material('BG test card / slate',(.28,.47,.5),.59);white=material('BG test card / visible alignment rule',(.78,.78,.70),.7)
me=bpy.data.meshes.new('Godot-native 8x8 continuous weave');me.from_pydata(vs,[],faces);me.update()
for p in me.polygons:p.use_smooth=True
me.normals_split_custom_set_from_vertices(ns)
o=bpy.data.objects.new('Native coupon; actual scale in metres',me);s.collection.objects.link(o);o.location=(-0.0112/2,-0.0128/2,0);me.materials.append(cloth)
def slab(name,x0,x1,y0,y1,z,mat):
 m=bpy.data.meshes.new(name);m.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)]);m.update();o=bpy.data.objects.new(name,m);s.collection.objects.link(o);o.data.materials.append(mat);return o
slab('Test backdrop L',-.2,0,-.2,.2,-.0014,warm);slab('Test backdrop R',0,.2,-.2,.2,-.0014,cool);slab('alignment rule',-.2,.2,-.0015,-.00118,-.00138,white)
def aim(o,loc,target):
 o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
ca=bpy.data.cameras.new('metric inspection');ob=bpy.data.objects.new('metric inspection camera',ca);s.collection.objects.link(ob);s.camera=ob;ca.type='ORTHO';ca.clip_start=.00002;ca.clip_end=1
def cam(loc,target,width):aim(ob,loc,target);ca.ortho_scale=width
sun=bpy.data.lights.new('broad daylight','SUN');sun.energy=2.1;sun.angle=math.radians(11);su=bpy.data.objects.new('broad daylight',sun);s.collection.objects.link(su);aim(su,(-.04,-.025,.05),(0,0,0))
ar=bpy.data.lights.new('cool revealed bends','AREA');ar.energy=.0025;ar.shape='RECTANGLE';ar.size=.009;ar.size_y=.018;ar.color=(.83,.91,1);ao=bpy.data.objects.new('cool revealed bends',ar);s.collection.objects.link(ao);aim(ao,(.012,.016,.013),(0,0,0))
def shot(name):s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
cam((.008,-.012,.023),(0,0,0),.0178);shot('01-native-open-weave')
cam((.005,-.009,.0045),(0,0,0),.0078);shot('02-real-crossing-graze')
o.data.materials[0]=clay;shot('03-gray-physical-weave')
cam((0,0,.04),(0,0,0),.0144);o.data.materials[0]=cloth;shot('04-through-gaps-above')
