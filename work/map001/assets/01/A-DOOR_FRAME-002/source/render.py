"""Companion only. Native Godot readback for the asset; deterministic optional registered scan-backed 150 mm wall photo booth. Never represents a game GPU frame."""
import bpy,json,sys,math,os
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]).resolve(); mode=sys.argv[-1];R=P/'receipt/R2'; OUT=P/'preview';D=P/'companion-donors';S=P/'source/native/material'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('FRAME_SPP','96'));s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.render.resolution_x=720;s.render.resolution_y=520;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('soft room bounce');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.64,.73,.81,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.16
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
co=bitmap('Actual original muted green-grey powder coating',S/'TEX_Frame_Powder',.125,False);rub=plain('Actual small graphite buffers',(.023,.025,.024),.72);clay=plain('Single grey neutral clay',(.41,.41,.41),.76)
pl=bitmap('Optional known 2 m wall scan — no frame dependency',D/'TEX_URB_Plaster_Painted_001',1.);con=bitmap('Existing 1.4 m Concrete040 floor, studio only',D/'TEX_URB_Concrete_Cast_001',1.)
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
frame=mesh('NearFrame',co);pads=mesh('NearBuffers',rub)
room=[]
def realroom():
 # Exactly the native test cheek locations in y-up -> z-up; other planes for floor and photographic background only.
 for n,l,ss,ma,tile in [('left receiver',(-.688,-.075,1.50),(1.376,.15,3.),pl,2),('right receiver',(1.936,-.075,1.50),(1.376,.15,3.),pl,2),('head receiver',(.624,-.075,2.612),(1.248,.15,.776),pl,2),('floor',(.5,.8,-.05),(7,8,.1),con,1.4),('distant room return',(.51,2.42,1.55),(5,.11,3.1),pl,2),('distant side return',(-1.63,1.15,1.55),(.12,2.7,3.1),pl,2)]:
  room.append(box(n,l,ss,ma,tile))
def close_presentation_room():
 # Only for complete-room beauty views: hide the finite calibration-wall border,
 # with matching scans continuing in metres. No changes to the installed test frame.
 for n,l,sz in [('left neutral continuation',(-2.876,-.075,1.5),(3.,.15,3.)),('right neutral continuation',(4.124,-.075,1.5),(3.,.15,3.)),('back receiving ceiling',(.5,1.3,3.06),(5.8,3.1,.12))]:
  room.append(box(n,l,sz,pl,2.))
def lighting():
 key('soft side window',(-1.30,-1.30,2.38),(.65,-.11,1.42),145,1.05,(1,.905,.77),2.);key('cool jamb silhouette',(1.9,1.22,2.48),(.92,-.05,1.35),130,.75,(.73,.85,1),1.6);key('distant window onto room',(-.92,.82,1.93),(.73,2.4,1.42),80,.9,(1,.90,.77))
if mode=='install':
 realroom();lighting();cam((1.62,-3.28,1.55),(.62,-.01,1.22),36);img('01-installed-player-eye')
 cam((1.82,-.77,2.48),(1.225,-.081,2.206),55);img('02-front-fold-and-miter')
 cam((1.26,.35,1.18),(1.222,-.056,1.10),61);img('03-reverse-buffer-and-rabbet')
elif mode=='control':
 realroom();lighting();cam((1.82,-.77,2.48),(1.225,-.081,2.206),55);frame.data.materials[0]=clay;pads.data.materials[0]=clay;img('04-same-miter-clay')
 frame.hide_render=True;pads.hide_render=True
 # Deliberately flat proxy at near front coordinates; never shipped as a frame.
 for n,l,d in [('left',(-.001,-.156,1.12),(.097,.002,2.24)),('right',(1.249,-.156,1.12),(.097,.002,2.24)),('head',(.624,-.156,2.227),(1.156,.002,.092))]:box('negative flat '+n,l,d,clay,1)
 img('05-same-miter-flat-negative')
elif mode=='section':
 # Selected bottom free edge is the actual closed gauge. No planes or generated section.
 lighting();key('ribbon highlight',(-.28,-.32,.18),(0,-.07,.045),6,.25,(.92,.97,1),.008)
 cam((.19,-.25,-.13),(-.003,-.073,.027),54);img('06-floor-end-physical-sheet')
 wire=plain('native topology wire',(.42,.42,.42),.65);nt=wire.node_tree;w=nt.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.82;m=nt.nodes.new('ShaderNodeMixRGB');m.inputs[1].default_value=(.32,.35,.34,1);m.inputs[2].default_value=(.015,.022,.023,1);nt.links.new(w.outputs[0],m.inputs[0]);nt.links.new(m.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']);frame.data.materials[0]=wire
 cam((.21,-.38,-.25),(-.002,-.069,.065),47);img('07-floor-end-topology')
elif mode in ('reject','reject_float'):
 realroom();lighting();cam((-.11,.31,1.18),(-.024,.003,1.115),62)
 if mode=='reject':
  img('08-wall-face-seated');frame.location.y-=.005;pads.location.y-=.005;img('09a-wrong-5mm-buried-rear')
 else:
  frame.location.y+=.005;pads.location.y+=.005;img('09b-wrong-5mm-floated-rear')
elif mode=='scale':
 realroom();lighting();cam((.624,-3.63,1.55),(.624,0,1.23),36);m=plain('1.70m neutral calibration body',(.20,.25,.24),.82)
 # Scale gauge matches native .30m radius, 1.70m high capsule without changing runtime.
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.30,location=(.624,.22,1.40));u=bpy.context.object;u.data.materials.append(m)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.30,location=(.624,.22,.30));bpy.context.object.data.materials.append(m)
 bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.30,depth=1.10,location=(.624,.22,.85));bpy.context.object.data.materials.append(m)
 img('10-installed-clearance-capsule-scale')

elif mode=='coat':
 # Bounded actual jamb flange and fold, not a detached sphere or overamplified pigment texture.
 realroom();s.world.node_tree.nodes['Background'].inputs[1].default_value=.075
 key('narrow vertical service window',(1.005,-.445,1.69),(1.267,-.157,1.615),6.0,.035,(.95,.97,1),.52)
 key('broad lobby fill',(1.50,-.50,1.89),(1.269,-.157,1.6),2.5,.31,(1,.93,.82),.43)
 cam((1.39,-.278,1.605),(1.269,-.156,1.610),58);img('11-actual-powder-shoulder-window')
 ff=co.copy();ff.name='Flat film control with unchanged pigment and mean roughness';nt=ff.node_tree;bs=nt.nodes['Principled BSDF']
 for slot in ('Normal','Roughness'):
  for link in list(bs.inputs[slot].links):nt.links.remove(link)
 bs.inputs['Roughness'].default_value=.445;frame.data.materials[0]=ff;img('12-same-frame-flat-film')

elif mode=='hero':
 # Second player-eye view frames both seated bases and the complete head at once.
 realroom()
 for a in room:
  if a.name=='distant side return':a.location.x=-.82;a.location.y=1.37
 lighting()
 close_presentation_room();cam((1.83,-3.72,1.55),(.62,-.015,1.13),34)
 img('13-full-installed-at-player-scale')

elif mode=='inside':
 realroom();close_presentation_room();lighting()
 key('high narrow side window',(.63,-.49,2.325),(1.25,-.085,2.17),13,.055,(.88,.94,1),.65)
 cam((.948,-.413,2.005),(1.218,-.086,2.189),52);img('14-from-inside-formed-head-and-jamb')
