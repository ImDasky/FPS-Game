"""Genuine CPU Cycles inspection using the Godot-imported mesh, normals, topology and UVs.
Optional adjacent modules are copies from the same native four-way assembly, not separately counted inventory.
The receiving floor and open interior room are neutral fixture context; all mode labels distinguish controls.
"""
import bpy,json,sys,math,os
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]).resolve();mode=sys.argv[-1];rev=os.getenv('LOGGIA_REV','r6');R=P/'receipt'/rev;OUT=Path(os.getenv('LOGGIA_PREVIEW',str(P/'preview'/rev)));OUT.mkdir(parents=True,exist_ok=True);H=P/'fixture'/rev
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('LOGGIA_SPP','80'));s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=3;s.render.resolution_x=880;s.render.resolution_y=620;s.render.resolution_percentage=int(os.getenv('LOGGIA_PCT','100'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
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
pl=bitmap('Shared mineral plaster 001',H/'textures/TEX_URB_Plaster_Painted_001',1)
cast=bitmap('Shared 1.4 m cast mineral',H/'textures/TEX_URB_Concrete_Cast_001',1)
coat=bitmap('Actual bonded muted green-gray powder',H/'assets/map001/architecture/A-DOOR_FRAME-002/material/TEX_Frame_Powder',.125,False)
seal=plain('Graphite received elastomer, exposed only in narrow movement joints',(.023,.025,.024),.72)
clay=plain('Clay; all maps disconnected',(.44,.44,.44),.77)
trans=plain('Fixture understated warm interior',(.40,.34,.26),.88)
m={'Plaster':pl,'Apron':cast,'CastDeck':cast,'Fins':coat,'Seals':seal,'Caps':cast}
level={k:mesh('Near-'+k,v) for k,v in m.items()};door={k:mesh('PriorDoor'+k,v) for k,v in [('Frame',coat),('Buffers',seal)]}
def position(o,x,y,z):
 o.location.x=x;o.location.y=y;o.location.z=z;return o
def duplicate(o,x,y,z):
 ob=o.copy();bpy.context.collection.objects.link(ob);return position(ob,x,y,z)
for ob in door.values():position(ob,1.,1.65,0)
def parts(x,z):
 return [duplicate(ob,x,0,z) for ob in level.values()]+[duplicate(ob,x+1,1.65,z) for ob in door.values()]
def beyond(x,z):
 # Real portal opens into a neutral, three-sided receiving room; original frame is still visible.
 for lab,lc,sz in [('room back left',(x+1.1,4.05,z+1.41),(2.2,.15,2.82)),('offset back face',(x+3.1,3.47,z+1.41),(1.8,.15,2.82)),('return at back offset',(x+2.235,3.762,z+1.41),(.07,.58,2.82)),('room floor',(x+2,2.85,z-.08),(4,2.4,.16)),('room left cheek',(x+.082,2.83,z+1.42),(.16,2.36,2.84)),('room right cheek',(x+3.918,2.83,z+1.42),(.16,2.36,2.84)),('inset room ceiling',(x+2,2.85,z+2.894),(4,2.4,.15))]:
  box('Fixture only: '+lab,lc,sz,trans if 'floor' not in lab else cast,1.4)
 # Only authentic physical source, not painted emphasis: off-camera lateral daylight reaches the neutral receiving test room.
 key('Room lateral daylight fixture', (x+3.55,2.49,z+2.15),(x+2.1,3.7,z+1.2),16,1.2,(.89,.95,1.),1.35)
def soft_sun():
 d=bpy.data.lights.new('Soft broad winter sun into facade and across fluted screen','SUN');d.energy=3.15;d.color=(1.,.887,.744);d.angle=math.radians(2)
 o=bpy.data.objects.new('Soft broad winter sun',d);bpy.context.collection.objects.link(o);o.rotation_euler=Vector((-.82,1.,-.54)).to_track_quat('-Z','Y').to_euler()
 key('Large outside sky patch',(-2.8,-3.3,6.4),(1.6,.65,1.42),1060,4.2,(.86,.91,1.))
def whole():
 for dx,dz in [(-4,0),(4,0),(0,3),(-4,3),(4,3)]:parts(dx,dz)
 for x in (-4.,0.,4.):duplicate(level['CastDeck'],x,0,6.)
 for x in (-4.,0.,4.): 
  for z in (0.,3.):beyond(x,z)
 box('Photographic receiving courtyard ground',(1.4,-4.3,-.264),(22,12,.17),cast,1.4)
def camera_image(n,pos,target,l):cam(pos,target,l);img(n)
soft_sun()
if mode in ('hero','interior','assembly','alternate'):
 whole()
 if mode=='hero':camera_image('01-courtyard-loggia-standing-facing-sunshade',(.75,-4.34,1.55),(2.00,.39,1.40),38)
 elif mode=='alternate':camera_image('02-eastern-folded-screen-and-return',(-1.68,-2.95,1.62),(2.50,.49,1.47),41)
 elif mode=='assembly':camera_image('03-real-joined-loggias-and-upper-floor-closure',(8.19,-11.7,2.28),(2.2,.35,2.80),48)
 else:camera_image('04-from-inside-the-real-return-to-the-door',(3.45,.40,1.56),(1.49,1.48,1.42),29)
elif mode=='close':
 duplicate(level['CastDeck'],0,0,3);beyond(0,0)
 camera_image('05-formed-louvre-caps-and-threshold-plane',(2.47,-.60,1.23),(2.94,.29,.97),47)
elif mode=='clay':
 for ob in list(level.values())+list(door.values()):ob.data.materials[0]=clay
 duplicate(level['CastDeck'],0,0,3)
 camera_image('06-textureless-real-folds-splay-and-shadow',(2.36,-3.94,1.55),(2.06,.47,1.44),40)
 # Same camera. Replace only the seven folded baffles & rails with a featureless wrong card at their envelope.
 level['Fins'].hide_render=True;box('WRONG FLAT OPAQUE SUBSTITUTE',(3.18,.323,1.88),(1.1,.004,1.885),clay,1)
 img('07-same-camera-wrong-flat-screen')
elif mode=='threshold':
 beyond(0,0);duplicate(level['CastDeck'],0,0,3)
 camera_image('08-open-rear-socket-and-sill-join',(2.085,.90,.47),(1.78,1.5,.08),38)
elif mode=='wire':
 wire=plain('Actual runtime triangle wire',(.5,.51,.50),.75);nt=wire.node_tree;w=nt.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.65;mx=nt.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.54,.55,.55,1);mx.inputs[2].default_value=(.045,.058,.065,1);nt.links.new(w.outputs[0],mx.inputs[0]);nt.links.new(mx.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
 for ob in level.values():ob.data.materials[0]=wire
 camera_image('09-native-topology-across-recess-and-screen',(3.9,-3.7,2.32),(2.07,.56,1.35),43)

elif mode in ('cast-clay','cast-pbr'):
 if mode=='cast-clay':
  for ob in list(level.values())+list(door.values()):ob.data.materials[0]=clay
 # Inspect hard geometry from player crouch height. This mode does not artificially add screen detail.
 for ob in bpy.data.objects:
  if ob.type=='LIGHT':ob.hide_render=True
 dom=s.world.node_tree.nodes['Background'];dom.inputs[1].default_value=.47
 r=bpy.data.lights.new('Near-horizontal true cast-relief inspection','SUN');r.color=(1.,.95,.86);r.energy=3.;r.angle=math.radians(1.2)
 sun=bpy.data.objects.new('Cast relief raking',r);bpy.context.collection.objects.link(sun);sun.rotation_euler=Vector((-.97,.27,-.075)).to_track_quat('-Z','Y').to_euler()
 camera_image('10-actual-raking-textureless-cast-flutes' if mode=='cast-clay' else '11-actual-same-angle-weathered-cast-material',(.38,-1.08,.70),(1.17,.054,.59),53)
