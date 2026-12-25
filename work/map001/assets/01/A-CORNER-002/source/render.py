"""Genuine CPU Cycles inspection using the Godot-imported mesh, normals, topology and UVs.
Optional adjacent modules are copies from the same native four-way assembly, not separately counted inventory.
The receiving floor and open interior room are neutral fixture context; all mode labels distinguish controls.
"""
import bpy,json,sys,math,os
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]).resolve();mode=sys.argv[-1];rev=os.getenv('CORNER_REV','r2');R=P/'receipt'/rev;OUT=Path(os.getenv('CORNER_PREVIEW',str(P/'preview'/rev)));OUT.mkdir(parents=True,exist_ok=True);H=P/'fixture'/rev
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('CORNER_SPP','80'));s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=3;s.render.resolution_x=790;s.render.resolution_y=560;s.render.resolution_percentage=int(os.getenv('CORNER_PCT','100'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('soft overcast courtyard sky');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.74,.82,.96,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.64
def plain(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def bitmap(n,base,scale,ao=True):
 m=plain(n,(.5,.5,.5),.6);nt=m.node_tree;b=nt.nodes['Principled BSDF']
 def load(suffix,space):
  img=nt.nodes.new('ShaderNodeTexImage');img.image=bpy.data.images.load(str(base.parent/(base.name+'_'+suffix+'.png')),check_existing=True);img.image.colorspace_settings.name=space;img.interpolation='Linear';return img.outputs['Color']
 a=load('BaseColor','sRGB')
 if ao:
  multiply=nt.nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=.12;nt.links.new(a,multiply.inputs[1]);nt.links.new(load('AO','Non-Color'),multiply.inputs[2]);a=multiply.outputs[0]
 nt.links.new(a,b.inputs['Base Color']);nt.links.new(load('Roughness','Non-Color'),b.inputs['Roughness']);nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=scale;nt.links.new(load('NormalGL','Non-Color'),nn.inputs['Color']);nt.links.new(nn.outputs[0],b.inputs['Normal']);return m
def gv(v):return (v[0],-v[2],v[1])
def mesh(name,mat):
 d=json.loads((R/(name+'.readback.json')).read_text());idx=d['idx'];m=bpy.data.meshes.new('native '+name);m.from_pydata([gv(v) for v in d['p']],[],[(idx[i],idx[i+2],idx[i+1]) for i in range(0,len(idx),3)]);m.update();uv=m.uv_layers.new()
 for l in m.loops:
  t=d['uv'][l.vertex_index];uv.data[l.index].uv=(t[0],1.-t[1])
 for face in m.polygons:face.use_smooth=True
 m.normals_split_custom_set_from_vertices([gv(n) for n in d['n']]);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);m.materials.append(mat);return o
def box(name,loc,size,mat,tile):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);uv=o.data.uv_layers.active
 for f in o.data.polygons:
  n=f.normal
  for id in f.loop_indices:
   wp=o.matrix_world@o.data.vertices[o.data.loops[id].vertex_index].co
   if abs(n.z)>.75:t=(wp.x,wp.y)
   elif abs(n.y)>.75:t=(wp.x,wp.z)
   else:t=(wp.y,wp.z)
   uv.data[id].uv=(t[0]/tile+.182,t[1]/tile+.353)
 return o
def key(n,pt,to,pow,size,color,szy=None):
 d=bpy.data.lights.new(n,'AREA');d.energy=pow;d.color=color;d.shape='RECTANGLE' if szy else 'DISK';d.size=size
 if szy:d.size_y=szy
 o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=pt;o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler();return o
c=bpy.data.cameras.new('Calibrated camera');o=bpy.data.objects.new('Calibrated camera',c);bpy.context.collection.objects.link(o);s.camera=o;c.clip_start=.012
def cam(p,t,f):
 o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();c.lens=f
def img(n):s.render.filepath=str(OUT/(n+'.png'));bpy.ops.render.render(write_still=True)
pl=bitmap('Original painted plaster, CC0 Poly Haven; 2m pitch and phase carried through both wall ends',H/'textures/TEX_URB_Plaster_Painted_001',1)
cast=bitmap('Prior wall sill, original K-CONCRETE-001',H/'textures/TEX_URB_Concrete_Cast_001',1)
metal=plain('Original concealed primed channel, matches the receiving service wall',(.064,.073,.073),.65);metal.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.07
clay=plain('Neutral clay, all maps disabled',(.48,.48,.48),.80)
simple=plain('Plain neutral floor / set only',(.16,.18,.175),.76)
corner={n:mesh('Near-'+n,metal if n=='StudChannels' else pl) for n in ['OuterBullnose','InnerCove','StudChannels']}
def receiver():
 walls=[]
 for prefix in ['Prior','Outgoing']:
  for n in ['FrontBoard','RearBoard','NicheLiner','ClosedBack','CastSill','EndChannels']:
   ob=mesh(prefix+'-'+n,cast if n=='CastSill' else metal if n=='EndChannels' else pl)
   if prefix=='Prior':ob.location.x=-2
   else:ob.rotation_euler.z=math.pi/2;ob.location=(.35,.50,0)
   walls.append(ob)
 return walls
def stage():
 box('Neutral floor staging',(0,0,-.075),(8,8,.15),simple,1.4)
 box('Neutral contained ceiling staging',(0,0,3.07),(8,8,.14),pl,2)
def lights():
 key('Soft tall side source',(-1.45,-1.05,2.38),(.45,-.07,1.43),190,.47,(1,.88,.76),1.52)
 key('Receiving cool hall daylight',(1.98,2.15,2.03),(.48,-.13,1.45),260,.85,(.81,.89,1.),1.65)
 key('Modest near fill',(1.76,-1.02,2.32),(.38,-.08,1.55),59,1.20,(.98,.97,.93))
def camimg(name,pos,target,mm):cam(pos,target,mm);img(name)
if mode in ('hero','alternate','close','clay','wire'):
 ww=receiver();stage();lights()
 if mode=='hero':camimg('01-actual-corner-between-two-existing-service-walls',(1.86,-1.56,1.55),(.28,.02,1.47),47)
 elif mode=='alternate':camimg('02-inner-turn-and-original-returning-wall',(-.99,1.46,1.55),(.23,.13,1.46),42)
 elif mode=='close':camimg('03-formed-plaster-arrises-at-hand-distance',(1.01,-.49,1.4),(.475,-.121,1.18),61)
 elif mode=='clay':
  for ob in list(corner.values())+ww:ob.data.materials[0]=clay
  camimg('04-native-corner-textureless-grazing',(.76,-.375,1.37),(.478,-.122,1.29),60)
  corner['OuterBullnose'].hide_render=True
  # Diagnostic geometry only: replace smoothly formed outside board by two square-cornered boards;
  # keep the donor walls, original back, framing, camera and lighting untouched.
  box('WRONG square front',(.25,-.141,1.5),(.5,.018,3),clay,2);box('WRONG square return',(.491,.184,1.5),(.018,.632,3),clay,2)
  img('05-identical-camera-squared-off-front-negative')
 else:
  m=plain('Wire on actual native triangles',(.45,.49,.49),.82);nt=m.node_tree;w=nt.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.6;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.39,.42,.40,1);mix.inputs[2].default_value=(.02,.03,.035,1);nt.links.new(w.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
  for ob in corner.values():ob.data.materials[0]=m
  camimg('06-native-bullnose-stations-and-real-returns',(.91,-.61,1.31),(.475,-.11,1.25),56)
elif mode=='sockets':
 lights()
 camimg('07-exposed-real-socket-boards-and-channel',(-.27,-.19,1.27),(.052,-.079,1.20),62)
 for ob in corner.values():ob.data.materials[0]=clay
 camimg('08-raw-metre-datum-and-layered-cross-section',(.83,-.78,3.48),(.27,.105,2.98),48)
