"""Blender 4.3+ Cycles. Render real swatches built with original shader's evaluated maps.
blender -b -t 4 -P render_proof.py -- BAKE_DIRECTORY OUT_DIRECTORY
No assets/models are imported from external game projects."""
import bpy, sys, os, math
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];maps=Path(args[0]).resolve();out=Path(args[1]).resolve();out.mkdir(parents=True,exist_ok=True); selected=set(args[2].split(',')) if len(args)>2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=96;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.018;s.cycles.seed=374
s.cycles.use_denoising=False;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.render.resolution_x=660;s.render.resolution_y=400;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False
s.view_settings.view_transform='AgX';s.view_settings.look='None';s.view_settings.exposure=0
world=bpy.data.worlds.new('neutral studio');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.31,.35,.39,1);world.node_tree.nodes['Background'].inputs[1].default_value=.35
def mat(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;return m
grey=mat('neutral floor only',(.16,.17,.17),.68)
standard=mat('Original roller film — shared source baked to 1024',(.25,.27,.25),.38)
nt=standard.node_tree; bs=nt.nodes['Principled BSDF'];bs.inputs['IOR'].default_value=1.5;bs.inputs['Metallic'].default_value=0.0
texs={}
for role,name in [('Base Color','basecolor.png'),('Roughness','roughness.png'),('Normal','normalgl.png')]:
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(maps/name));tex.image.colorspace_settings.name='sRGB' if role=='Base Color' else 'Non-Color';tex.extension='REPEAT';tex.interpolation='Linear';texs[role]=tex
 if role=='Normal':
  n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=1.0;nt.links.new(tex.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],bs.inputs[role])
 else:nt.links.new(tex.outputs['Color'],bs.inputs[role])
liner=lambda t: t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4
flat=mat('Control same binder / average gloss, no relief',tuple(liner(x) for x in (.335,.390,.355)),.38)
def make_panel():
 # Bend the outer 14mm of a coated test plaque through 65 degrees to show the moving highlight.
 # Metric UVs use developed sheet length, not a stretched projection.
 width=.35;height=.24;u_count=201; developed=[-width/2+i*width/(u_count-1) for i in range(u_count)]
 sx=[];sy=[];curx=0;cury=0
 for i,a in enumerate(developed):
  c=abs(a)/(width/2);ang=math.copysign(max(0,(c-.63)/.37)**1.7*math.radians(58),a)
  if i: curx+=(width/(u_count-1))*math.cos(ang);cury+=(width/(u_count-1))*math.sin(ang)
  sx.append(curx);sy.append(cury)
 avgx=(sx[0]+sx[-1])*.5; ymid=min(sy)
 verts=[(sx[q]-avgx,sy[q]-ymid,.014+row*height) for row in range(2) for q in range(u_count)]
 faces=[(q,q+1,u_count+q+1,u_count+q) for q in range(u_count-1)]
 me=bpy.data.meshes.new('metric rolled service-sheet coupon');me.from_pydata(verts,[],faces);me.update()
 uv=me.uv_layers.new(name='developed metres over .384m')
 for p in me.polygons:
  p.use_smooth=True
  for li in p.loop_indices:
   v=me.loops[li].vertex_index;uv.data[li].uv=((developed[v%u_count]+.074)/.384,(.014+height*(v//u_count))/.384)
 o=bpy.data.objects.new('coating example / curved face',me);s.collection.objects.link(o);o.data.materials.append(standard)
 solid=o.modifiers.new('2mm sheet reference, not sold as door','SOLIDIFY');solid.thickness=.002;solid.offset=-1
 be=o.modifiers.new('small safe edge radius','BEVEL');be.width=.0007;be.segments=3
 return o
panel=make_panel()
def sphere_at(loc,r):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=r,location=loc);o=bpy.context.object;o.name='radius %.3fm material sphere'%r;o.data.materials.append(standard)
 for f in o.data.polygons:f.use_smooth=True
 for v in o.data.uv_layers.active.data:v.uv=(v.uv.x*(2*math.pi*r)/.384,v.uv.y*(math.pi*r)/.384)
 return o
sphere=sphere_at((.203,-.076,.086),.085)
def pair():
 objs=[]
 for ix in [0,1]:
  bpy.ops.mesh.primitive_plane_add(size=.384,location=((ix-.5)*.384,0,0));o=bpy.context.object;o.rotation_euler=(math.pi/2,0,0);o.name='metric tile '+str(ix);o.data.materials.append(standard);objs.append(o)
 return objs
tiles=pair()
def floor():
 bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,0));o=bpy.context.object;o.name='neutral studio sweep ground';o.data.materials.append(grey);return o
flooro=floor()
def cam(pos,target,ortho=None):
 if s.camera is None:
  c=bpy.data.cameras.new('inspection camera');o=bpy.data.objects.new('inspection camera',c);s.collection.objects.link(o);s.camera=o
 o=s.camera;o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.clip_start=.001;o.data.clip_end=30
 if ortho:o.data.type='ORTHO';o.data.ortho_scale=ortho
 else:o.data.type='PERSP';o.data.lens=49
def light(n,pos,target,power,sz,sy,color):
 dat=bpy.data.lights.new(n,'AREA');dat.energy=power;dat.shape='RECTANGLE';dat.size=sz;dat.size_y=sy;dat.color=color
 a=bpy.data.objects.new(n,dat);s.collection.objects.link(a);a.location=pos;a.rotation_euler=(Vector(target)-a.location).to_track_quat('-Z','Y').to_euler();return a
a=light('broad neutral key',(-.32,-.36,.51),(0,0,.09),7,.43,.47,(1,.945,.87))
b=light('thin grazing strip',(.34,-.14,.33),(0,0,.10),1.8,.022,.32,(.88,.93,1))
c=light('back edge',(.41,.14,.42),(.12,-.07,.10),4,.08,.4,(.95,1,1))
def show(which):
 for o in [panel,sphere,flooro]+tiles:o.hide_render=o not in which
def write(name):
 if selected is not None and name not in selected: return
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
show([panel,sphere,flooro]);cam((.33,-.62,.28),(.045,0,.121));write('01-beauty')
show([panel,sphere,flooro]);cam((-.27,-.62,.21),(.025,0,.124));write('02-neutral')
# Inspect close-up at original real-world amplitude. Match right-hand/left-hand light and untextured control.
show(tiles);cam((.057,-.106,.041),(0,0,0),.084)
a.location=(-.23,-.18,.21);a.rotation_euler=(-a.location).to_track_quat('-Z','Y').to_euler();a.data.energy=1.35;a.data.size=.14;a.data.size_y=.24
b.location=(-.14,-.26,-.087);b.rotation_euler=(-b.location).to_track_quat('-Z','Y').to_euler();b.data.energy=2.8;b.data.size=.012;b.data.size_y=.19
c.hide_render=True
write('03-close-film')
for o in tiles:o.data.materials[0]=flat
write('04-close-control')
for o in tiles:o.data.materials[0]=standard
b.location=(.16,-.28,.11);b.rotation_euler=(-b.location).to_track_quat('-Z','Y').to_euler()
write('05-close-reverse-key')
cam((.05,-.9,.04),(0,0,0),.79);write('06-two-tile')
a.data.energy=.19;b.data.energy=.30;s.world.node_tree.nodes['Background'].inputs[1].default_value=.045
cam((.055,-.14,.04),(0,0,0),.15);write('07-low-light')

# R2 bounded, formed sheet: put the grazing highlight across, not over the whole face.
# The 96-SPP early planar R1 shots deliberately remain evidence; never retouch them away.
show([panel]);panel.data.materials[0]=standard;c.hide_render=True
s.render.resolution_x=640;s.render.resolution_y=384;s.cycles.samples=240;s.cycles.adaptive_threshold=.010
s.world.node_tree.nodes['Background'].inputs[1].default_value=.20
def point_at(src,pos,target):
 src.location=pos;src.rotation_euler=(Vector(target)-src.location).to_track_quat('-Z','Y').to_euler()
target=(.127,.003,.20)
cam((.206,-.228,.248),target,.122)
point_at(a,(-.165,-.34,.47),target);a.data.size=.27;a.data.size_y=.31;a.data.energy=1.1
point_at(b,(.192,-.28,.155),target);b.data.size=.024;b.data.size_y=.38;b.data.energy=.41
write('08-formed-close')
panel.data.materials[0]=flat
write('09-formed-control')
panel.data.materials[0]=standard
point_at(b,(.28,-.22,.18),target);b.data.energy=.48;write('10-formed-shifted-key')
