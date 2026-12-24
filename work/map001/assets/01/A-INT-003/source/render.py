"""Actual native wall part/normal/UV readback. Optional neutral room fixtures labelled. Blender CPU Cycles companion, not a Godot framebuffer."""
import bpy,json,sys,math,os
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]).resolve();mode=sys.argv[-1];R=P/'receipt/r3';OUT=P/'preview';H=P/'fixture/r2'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('WALL_SPP','88'));s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.render.resolution_x=720;s.render.resolution_y=520;s.render.resolution_percentage=int(os.getenv('WALL_PCT','100'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('dim neutral skylight');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.69,.74,.81,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.15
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
pl=bitmap('K-PLASTER-001 / actual painted mineral plaster scan, 2m',H/'textures/TEX_URB_Plaster_Painted_001',1)
con=bitmap('K-CONCRETE-001 / original 1.4m cast shared scan',H/'textures/TEX_URB_Concrete_Cast_001',1)
metal=plain('Hidden sober factory-primed frame channels',(.064,.073,.073),.65);metal.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.07
clay=plain('Neutral nonmetallic clay',(.38,.38,.38),.79);floor=plain('Neutral photographic fitting floor',(.175,.183,.177),.78)
def wall():
 names=['FrontBoard','RearBoard','NicheLiner','ClosedBack','CastSill','EndChannels'];return {n:mesh('Near-'+n,con if n=='CastSill' else metal if n=='EndChannels' else pl) for n in names}
def receivingroom():
 # Relative to the canonical public plane at Blender y=-.15. No cover panel across the niche!
 for n,p,ss,m,t in [('left next-module field',(-1.50,-.075,1.50),(3.,.15,3.),pl,2.),('right next-module field',(3.5,-.075,1.5),(3.,.15,3.),pl,2.),('contained ceiling',(1.,-1.55,3.055),(7.,3.5,.11),pl,2.),('neutral room floor',(1.,-1.2,-.06),(7.,4.2,.12),con,1.4)]:
  box(n,p,ss,m,t)
def lights():
 key('tall high side window',(-.18,-1.27,2.22),(1.03,-.08,1.47),95,.60,(1,.94,.83),1.25)
 key('very soft opposing passage fill',(2.38,-.97,1.91),(1.07,-.08,1.42),20,.62,(.78,.88,1),.95)
def setclay(o):
 for v in o.values():v.data.materials[0]=clay
def camphoto(n,cp,t,l):cam(cp,t,l);img(n)
a=wall()
if mode=='hero':
 receivingroom();lights()
 camphoto('01-installed-service-alcove-player-eye',(1.85,-2.28,1.55),(1.01,-.085,1.44),43)
elif mode=='oblique':
 receivingroom();lights()
 camphoto('02-sill-corner-and-recess-at-use-distance',(1.80,-.83,1.47),(1.42,-.09,1.27),45)
elif mode=='section':
 # Real unfilled raw modular side, not a fabricated cross-sectional illustration.
 key('edge skylight',(-.49,-.62,1.63),(0,-.06,1.4),24,.48,(1,.94,.86));key('rear soft source',(-.26,.32,1.36),(0,-.082,1.4),15,.36,(.78,.88,1))
 camphoto('03-true-raw-side-socket',(-.42,-.24,1.39),(.014,-.066,1.37),64)
 # Explode actual six components along the normal to show real board & lining depths; no new mesh.
 a['FrontBoard'].location.y-=.30;a['NicheLiner'].location.y-=.14;a['CastSill'].location.y-=.17;a['RearBoard'].location.y+=.14
 camphoto('04-exploded-original-cassette-parts',(-1.43,-2.04,2.05),(.98,-.18,1.42),39)
elif mode=='clay':
 receivingroom();lights();setclay(a)
 camphoto('05-true-alcove-clay',(1.60,-1.40,1.55),(1.03,-.10,1.46),46)
 for ob in a.values():ob.hide_render=True
 box('wrong: featureless solid leaf at original thickness',(1,-.075,1.5),(2,.15,3),clay,2)
 img('06-same-camera-flat-substitute')
elif mode=='rear':
 receivingroom();lights()
 camphoto('07-real-closed-pocket-back',(1.08,-.74,1.63),(1.20,-.054,1.51),49)
 a['ClosedBack'].hide_render=True;img('08-removed-9mm-back-liner-wrong')
elif mode=='edge':
 receivingroom();lights();key('short high reveal slit',(1.13,-.3,1.71),(1.66,-.115,1.76),.82,.025,(.91,.95,1),.22)
 camphoto('09-actual-faced-plaster-return',(1.52,-.34,1.71),(1.647,-.102,1.777),52)
elif mode=='sill':
 receivingroom();lights()
 camphoto('10-cast-sill-nose-and-bearing',(1.45,-.456,1.208),(1.41,-.134,1.119),62)
 setclay(a);img('11-textureless-cast-nose-and-bearing')
elif mode=='topology':
 ma=plain('native actual triangulated wire',(.46,.49,.51),.67);nt=ma.node_tree;nd=nt.nodes.new('ShaderNodeWireframe');nd.use_pixel_size=True;nd.inputs[0].default_value=.53;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.48,.5,.51,1);mix.inputs[2].default_value=(.022,.032,.042,1);nt.links.new(nd.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
 for ob in a.values():ob.data.materials[0]=ma
 lights();camphoto('12-actual-topology-at-lined-opening',(1.72,-.97,1.68),(1.48,-.10,1.66),43)

elif mode in ('door-assembly','door-wide'):
 # Native QA dumped the prior unchanged frame geometry directly in this same Godot host.
 cbase=H/'assets/map001/architecture/A-DOOR_FRAME-002/material/TEX_Frame_Powder'
 coat=bitmap('Frozen original satin powder: A-DOOR_FRAME-002',cbase,.125,False)
 for n,m in [('Frame',coat),('Buffers',plain('Original molded frame buffers',(.06,.065,.058),.72))]:
  ob=mesh('PriorDoor'+n,m);ob.location.x=-2.624
 orig=plain('Prior neutral prefab untextured fitting pieces',(.47,.425,.350),.88)
 for label,x,y,sx,sy in [('Left',-.688,1.5,1.376,3),('Right',1.936,1.5,1.376,3),('Head',.624,2.612,1.248,.776)]:
  box('Original neutral receiver '+label,(x-2.624,-.075,y),(sx,.15,sy),orig,2.)
 # These grounded room-completion blocks are staging only; not counted as content.
 box('Backdrop fitting room floor',(-.78,.6,-.06),(10,12,.12),con,1.4)
 box('Contextual near wall continuation',(3.55,-.075,1.5),(3.1,.15,3),pl,2.)
 box('Contextual opposite interior wall',(-2.02,2.22,1.50),(5,.15,3),pl,2.)
 box('Fixture-only return by adjoining door',(-3.75,1.1,1.50),(.15,2.2,3),pl,2.)
 box('Contextual ceiling',(-.88,-.08,3.055),(8.3,7.8,.11),pl,2.)
 key('Receiver side daylight',(-1.06,-2.05,2.59),(.6,-.10,1.35),255,1.05,(1.,.93,.82),1.62)
 key('Diffuse window spill',(2.50,-1.75,2.2),(.65,0,1.35),50,.95,(.77,.87,1),1.40)
 key('Adjoining room skylight',(-2.48,1.54,2.45),(-2.05,.46,1.2),35,.76,(.79,.87,1),1.10)
 if mode=='door-wide':
  camphoto('13-actual-alcove-and-prior-door-receiver',(.12,-4.53,1.55),(-.42,-.04,1.45),29.5)
 else:
  camphoto('14-walk-in-from-existing-door',(-.59,-1.99,1.55),(.91,-.075,1.46),37)
