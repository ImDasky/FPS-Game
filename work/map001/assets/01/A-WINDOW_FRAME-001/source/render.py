"""Actual native wall part/normal/UV readback. Optional neutral room fixtures labelled. Blender CPU Cycles companion, not a Godot framebuffer."""
import bpy,json,sys,math,os
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]).resolve();mode=sys.argv[-1];R=P/'receipt/r5';OUT=Path(os.getenv('FRAME_OUT',str(P/'preview/final')));H=P/'fixture/assembled'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('FRAME_SPP','88'));s.cycles.use_denoising=(os.environ.get('FRAME_DENOISE')=='1');s.cycles.max_bounces=4;s.render.resolution_x=720;s.render.resolution_y=520;s.render.resolution_percentage=int(os.getenv('FRAME_PCT','100'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
# Optional true renderer sample convergence study, never a postprocess.
s.cycles.seed=int(os.getenv('FRAME_SEED','0'))
if os.getenv('FRAME_REGION'):
 x0,y0,x1,y1=map(float,os.getenv('FRAME_REGION').split(','))
 s.render.use_border=True;s.render.use_crop_to_border=True
 s.render.border_min_x=x0;s.render.border_max_x=x1;s.render.border_min_y=y0;s.render.border_max_y=y1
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
pl=bitmap('Prior native 2m painted plaster',H/'textures/TEX_URB_Plaster_Painted_001',1);con=bitmap('Prior 1.4m dry cast sill',H/'textures/TEX_URB_Concrete_Cast_001',1)
powder=bitmap('Earlier verified native green-gray bonded powder on folded rails, orig 64mm UV',H/'assets/map001/architecture/A-DOOR_FRAME-002/material/TEX_Frame_Powder',.125,False)
rubber=plain('Two pressed black window beads, original opaque dielectrics',(.043,.050,.046),.73);rubber.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.33
stud=plain('Hidden utility framing',(.064,.073,.073),.65);clay=plain('Uniform actual topology clay',(.33,.35,.36),.80)
names=['Bottom','Right','Top','Left','FaceAprons','Seal']
def actual(prefix='Near',shift=(0,0,0)):
 a={}
 for n in names:
  ob=mesh(prefix+'-'+n,rubber if n=='Seal' else powder);ob.location=shift;a[n]=ob
 return a
def installed():
 w=actual(shift=(.376,0,.9))
 for n in ['Left','Right','SillHost','Lintel']:mesh('Host-'+n,pl)
 for n in ['FrontBoard','RearBoard','NicheLiner','ClosedBack','CastSill','EndChannels']:
  ob=mesh('PriorRoom-'+n,con if n=='CastSill' else stud if n=='EndChannels' else pl);ob.location.y=2.05
 # Secondary neutral room field outside the two verified assemblies. Non-inventory staging.
 for n,pt,si,m,t in [('right facade continuity',(3.2,-.075,1.5),(2.4,.15,3.),pl,2.),('left facade continuity',(-1.2,-.075,1.5),(2.4,.15,3.),pl,2.),('actual exhibit floor',(1,.8,-.07),(6,9,.14),con,1.4),('test roof underside',(1,1,3.03),(6,3.,.06),pl,2.),('joined back plaster left',(-1.2,1.975,1.5),(2.4,.15,3.),pl,2.),('joined back plaster right',(3.2,1.975,1.5),(2.4,.15,3.),pl,2.),('room side wing right',(2.45,.95,1.5),(.12,2.2,3.),pl,2.),('room side wing left',(-.4,.95,1.5),(.12,2.2,3.),pl,2.)]:box(n,pt,si,m,t)
 return w
def lights():
 key('outer daylight broad',(-.66,-1.74,2.71),(.94,-.08,1.55),308,.89,(1,.92,.78),1.55)
 key('neutral exterior bounce',(2.56,-1.50,1.72),(.93,-.03,1.42),43,.8,(.79,.88,1.0),1.2)
 key('interior upper wall broad wash',(.33,1.05,2.39),(1.04,1.94,1.47),64,1.10,(.86,.92,1.0),1.25)
 key('low interior wall fill',(1.80,.75,1.54),(.69,1.94,1.48),19,.89,(1,.95,.85),1.05)
def small():
 key('cross-light strip',(-.31,-.48,.76),(.32,0,.67),12,.22,(1,.94,.85),.62)
 key('opposite cool wipe',(.54,.38,.50),(.43,0,.61),8,.19,(.76,.87,1.0),.81)
def phot(n,pt,to,mm):cam(pt,to,mm);img(n)
if mode=='hero':
 w=installed();lights()
 phot('01-fitted-open-frame-actual-service-room',(1.49,-2.49,1.55),(1.02,-.062,1.50),42)
elif mode=='reverse':
 w=installed();lights()
 phot('02-room-side-corner-and-pressed-reveal',(.63,1.04,1.55),(1.13,.015,1.54),41)
elif mode=='out-corner':
 w=installed();lights()
 phot('03-exterior-shoulder-and-cut-mitre',(1.29,-.55,1.85),(1.56,-.07,2.072),57)
elif mode=='seat':
 w=actual();key('specular crown',(1.13,-.40,.81),(1.20,-.07,.62),2.6,.08,(1,.90,.77),.43);key('cross reveal',(1.12,.21,.61),(1.22,-.068,.66),2.9,.10,(.78,.88,1),.57)
 phot('04-seated-double-beads-at-grazing',(1.049,-.33,.72),(1.207,-.074,.68),65)
 w['Seal'].hide_render=True;img('05-matched-beads-removed')
elif mode=='cut':
 w=actual()
 # A real flat mitered end is revealed by removing actual neighboring rails; no synthetic sectional drawing.
 w['Top'].hide_render=True;w['Left'].hide_render=True;w['FaceAprons'].hide_render=True;w['Seal'].hide_render=True
 key('cap raking light',(1.12,-.22,1.51),(1.225,-.065,1.18),2.7,.10,(1,.93,.8),.25)
 key('black-side edge',(1.49,.16,1.45),(1.22,-.062,1.18),1.1,.065,(.75,.87,1),.24)
 phot('06-physical-mitre-and-two-real-mount-cavities',(1.087,-.22,1.40),(1.223,-.073,1.191),65)
 for n in names:w[n].data.materials[0]=clay
 img('07-neutral-section-without-texture')
elif mode=='clay':
 w=installed();lights()
 for n in names:w[n].data.materials[0]=clay
 phot('08-real-profile-clay',(.77,-.66,1.91),(.47,-.075,2.05),53)
 for v in w.values():v.hide_render=True
 # Deliberately incorrect flat strips at one surface; zero receiving groove.
 for n,p,sz in [('left',(.398,-.152,1.512),(.044,.004,1.224)),('right',(1.602,-.152,1.512),(.044,.004,1.224)),('top',(1.,-.152,2.102),(1.16,.004,.044)),('base',(1.,-.152,.922),(1.16,.004,.044))]:box('wrong flat strip '+n,p,sz,clay,1.)
 img('09-same-shot-flat-tape-substitute')
elif mode=='wire':
 w=actual();small();ma=plain('actual native triangulated finish',(.54,.55,.54),.72);nt=ma.node_tree;n=nt.nodes.new('ShaderNodeWireframe');n.use_pixel_size=True;n.inputs[0].default_value=.59;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.44,.48,.49,1);mix.inputs[2].default_value=(.03,.04,.044,1);nt.links.new(n.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
 for ob in w.values():ob.data.materials[0]=ma
 key('white',(1.2,-.67,1.71),(1.13,-.061,1.12),40,.48,(1,.97,.90),.85)
 phot('10-actual-native-wire-on-mitre',(1.05,-.48,1.36),(1.198,-.07,1.16),46)
