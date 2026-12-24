"""Authentic native-A_ROOF_002 geometry and canonical registered Concrete040 four maps. Optional real V7 display walls; illustrated proxies appear ONLY in labeled rejection control. Blender4.3 CPU Cycles companion, not Godot framebuffer."""
import bpy,json,sys,math,os
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]).resolve();mode=sys.argv[-1];R=P/'receipt/r3';OUT=P/'preview';H=P/'fixture/r2'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('ROOF_SPP','96'));s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.render.resolution_x=720;s.render.resolution_y=520;s.render.resolution_percentage=int(os.getenv('ROOF_PCT','100'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('soft exterior daylight');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.65,.74,.84,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.24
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
con=bitmap('Exact K-CONCRETE001 / 1.40 m dry pale cast',H/'textures/TEX_URB_Concrete_Cast_001',1)
fill=plain('Recessed matte mineral seam',(.048,.0415,.0295),.83);clay=plain('Textureless neutral inspection clay',(.44,.44,.44),.74);soil=plain('Presentational quiet warm gray',(.22,.235,.24),.85)
def prop(name,data,loc=(0,0,0),rot=0):
 ob=mesh(data,fill if name.startswith('Joint') else con);ob.name=name;ob.location=loc;ob.rotation_euler.z=rot;return ob
def kit():
 out=[prop('WestRun','WestRun-Near'),prop('JointA','JointA-Near',(2,0,0)),prop('Corner','ReturnedCasting-Near',(2,0,0)),prop('JointB','JointA-Near',(3,1,0),math.pi/2),prop('SouthRun','WestRun-Near',(3,1,0),math.pi/2)]
 return out
def softlights():
 key('late warm wide sky cut',(1.5,-2.4,2.25),(2.5,.05,.06),272,2.8,(1,.90,.77));key('roof-side sky fill',(1.85,1.75,1.3),(2.72,0,0),92,2.1,(.71,.83,1));key('soft ridge highlight',(.30,-.3,.78),(2.45,0,0),58,1.0,(.89,.94,1),.16)
def titled_walls():
 gl=H/'map001/architecture/A-WALL-002/A-WALL-002-Near.glb';bpy.ops.import_scene.gltf(filepath=str(gl),import_pack_images=True);os=list(bpy.context.selected_objects)
 # Imported glTF already mapped to Blender Z-up. Set parent transform on roots, preserve actual child surfaces/normals/UVs.
 roots=[x for x in os if x.parent not in os]
 ob=bpy.data.objects.new('V7 wall seat exact / west',None);bpy.context.collection.objects.link(ob)
 for obj in roots:obj.parent=ob
 ob.location=(-.875,-.125,-4.)
 # A second true instance duplicates object data only, not callbacks or geometry.
 ob2=bpy.data.objects.new('V7 wall seat exact / south',None);bpy.context.collection.objects.link(ob2);ob2.location=(3.125,.125,-4.);ob2.rotation_euler.z=math.pi/2
 for meshob in os:
  if meshob.type!='MESH':continue
  dup=meshob.copy();dup.data=meshob.data;dup.parent=ob2;bpy.context.collection.objects.link(dup)
 return ob,ob2
def roofdeck():
 # Scale/receiver backdrop only. Top is .91m below the cap bearing, not additional production geometry.
 return box('roof deck datum for eye height only',(1.22,2.05,-.97),(3.55,4.15,.12),soil,1.4)
def camphoto(n,pp,tt,lens):cam(pp,tt,lens);img(n)
def flatkit():
 # Deliberately simple flat-top unchipped cuboids at same size and position; no grooves/rounded return. Separate from native.
 for lab,p,sz in [('wrong west',(1,0,.054),(1.994,.342,.108)),('wrong FWD',(2.5,0,.054),(.994,.342,.108)),('wrong return',(3,.5,.054),(.342,.994,.108)),('wrong south',(3,2,.054),(.342,1.994,.108))]:box(lab,p,sz,clay,1)
if mode=='hero':
 a=kit();titled_walls();roofdeck();softlights()
 # Eye 1.55m above physical roof-deck fixture, so eye is 0.64m above parapet bearing.
 camphoto('01-installed-roof-player-eye',(1.42,1.35,.64),(2.60,.065,.038),30)
elif mode=='close':
 # No finite calibration floor in this exterior close-up; it would show a gray triangular edge beyond the cap.
 a=kit();titled_walls();softlights();camphoto('02-formed-corner-and-dry-cast',(3.38,-.49,.31),(3.012,-.003,.062),50)
elif mode=='seam':
 a=kit();titled_walls();softlights();camphoto('03-real-compressed-joint',(2.27,-.52,.26),(1.997,-.013,.070),57)
 a[1].hide_render=True;img('04-identical-missing-joint')
elif mode=='profile':
 a=prop('true straight scan/wet-protected underside','WestRun-Near');softlights()
 camphoto('05-real-drip-and-end-profile',(-.25,-.47,-.12),(.034,-.038,.058),55)
 a.data.materials[0]=clay;img('06-neutral-gray-bearing-and-drip')
 a.hide_render=True;bb=box('wrong flat prism',(1.,0.,.054),(1.994,.342,.108),clay,1);img('07-same-view-flat-prism')
elif mode=='topology':
 a=kit();softlights()
 ma=plain('native topo actual',(.46,.49,.51),.7);nt=ma.node_tree;nd=nt.nodes.new('ShaderNodeWireframe');nd.use_pixel_size=True;nd.inputs[0].default_value=.62;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.48,.5,.51,1);mix.inputs[2].default_value=(.020,.026,.032,1);nt.links.new(nd.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
 for ob in a:ob.data.materials[0]=ma
 camphoto('08-corner-actual-native-topology',(3.76,-1.06,.71),(2.88,.15,.05),52)
elif mode=='assembly':
 a=kit();titled_walls();roofdeck();softlights()
 camphoto('09-three-casts-two-closed-joints',(4.7,-2.6,2.35),(1.76,.94,-.02),38)
elif mode=='chip':
 a=prop('true cast limited handling scuff','WestRun-Near');softlights()
 key('low across cast',(1.11,-.34,.11),(.696,-.165,.09),4,.18,(1,.89,.75),.018)
 camphoto('10-real-local-handling-loss',(.71,-.31,.136),(.696,-.165,.088),66);a.data.materials[0]=clay;img('11-identical-gray-loss');a.hide_render=True;undamaged=prop('intact same native casting, opt-out','WestRun-undamaged');undamaged.data.materials[0]=clay;img('11b-identical-gray-undamaged')
elif mode=='opposite':
 a=kit();titled_walls();roofdeck()
 key('reversed diffuse roof light',(2.72,1.13,1.4),(2.94,.03,.055),95,1.1,(.88,.94,1));key('outer soft fill',(3.28,-.7,.77),(2.91,.0,.055),12,.68,(1,.89,.75))
 camphoto('12-reversed-roof-light',(2.37,.42,.41),(2.96,.034,.079),48)
elif mode=='drip':
 # Free cut edge is naturally visible on this production mesh: no clipping or illustrated section.
 a=prop('isolated true cap underside and free end','WestRun-Near')
 key('below lip inspection bounce',(-.19,-.20,-.12),(.004,-.148,.012),3.7,.11,(.85,.92,1),.055)
 key('under-slab raking strip',(.10,-.265,-.016),(.012,-.150,.014),4.5,.085,(1,.9,.75),.018)
 key('sky over finished edge',(-.1,.05,.25),(.015,-.15,.018),8,.27,(.88,.94,1))
 camphoto('13-actual-extruded-underside-drip',(-.18,-.181,-.046),(.004,-.146,.009),64)
 a.data.materials[0]=clay;img('14-actual-gray-underside-drip')
 a.hide_render=True;box('same outer box: no undercut',(1.,0,.054),(1.994,.342,.108),clay,1);img('15-identical-view-undercut-omitted')
