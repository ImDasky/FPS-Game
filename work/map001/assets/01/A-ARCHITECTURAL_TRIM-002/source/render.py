"""Actual native-array companion evidence for the cove; not a game or generated concept render. Blender 4.3."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]).resolve(); typ=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,rgb,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*rgb,1);n.inputs['Roughness'].default_value=rough;return m
def plaster():
 m=mat('Registered K-PLASTER-001 · installed 2m native UV',(.5,.46,.41),.76);nt=m.node_tree;b=nt.nodes['Principled BSDF']
 def img(role,space):
  x=nt.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(str(P/'cold/textures'/('TEX_URB_Plaster_Painted_001_'+role+'.png')),check_existing=True);x.image.colorspace_settings.name=space;return x.outputs['Color']
 mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.14;nt.links.new(img('BaseColor','sRGB'),mx.inputs[1]);nt.links.new(img('AO','Non-Color'),mx.inputs[2]);nt.links.new(mx.outputs[0],b.inputs['Base Color'])
 nt.links.new(img('Roughness','Non-Color'),b.inputs['Roughness']); n=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(img('NormalGL','Non-Color'),n.inputs['Color']);nt.links.new(n.outputs[0],b.inputs['Normal']);return m
def g(v):return (v[0],-v[2],v[1])
def actual(name,ma):
 q=json.loads((P/'receipt'/(name+'.readback.json')).read_text());v=q['p'];nr=q['n'];uv=q['uv'];ids=q['idx'];f=[(ids[i],ids[i+2],ids[i+1]) for i in range(0,len(ids),3)]
 mm=bpy.data.meshes.new('Godot indexed '+name);mm.from_pydata([g(x) for x in v],[],f);mm.update()
 uv_layer=mm.uv_layers.new()
 for l in mm.loops: u=uv[l.vertex_index];uv_layer.data[l.index].uv=(u[0],1-u[1])
 for face in mm.polygons:face.use_smooth=True
 mm.normals_split_custom_set_from_vertices([g(x) for x in nr]);mm.update();ob=bpy.data.objects.new(name,mm);bpy.context.collection.objects.link(ob);mm.materials.append(ma);return ob
def cube(name,loc,size,ma):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma);return o
def light(name,xyz,target,pow,sz,c):
 a=bpy.data.lights.new(name,'AREA');a.size=sz;a.energy=pow;a.color=c;o=bpy.data.objects.new(name,a);bpy.context.collection.objects.link(o);o.location=xyz;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def cam(pos,target,lens):
 o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
def render(k):s.render.filepath=str(P/'preview'/(k+'.png'));bpy.ops.render.render(write_still=True)
def flat(ma):
 # A deliberately planar straight chamfer between same bounds, not an alternate asset.
 sec=[(0,0),(.019,0),(.152,.184),(0,.184)]
 verts=[(x,-z,y) for x in (0.,2.) for z,y in sec]
 faces=[(0,1,2,3),(7,6,5,4)]+[(i,4+i,4+(i+1)%4,(i+1)%4) for i in range(4)]
 m=bpy.data.meshes.new('flat chamfer control');m.from_pydata(verts,[],faces);m.update();b=bpy.data.objects.new('non-deliverable chamfer',m);bpy.context.collection.objects.link(b);m.materials.append(ma);return b
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=72;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.render.resolution_x=704;s.render.resolution_y=448;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Neutral studio');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.65,.72,.78,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.23
c=bpy.data.cameras.new('fixed inspection camera');o=bpy.data.objects.new('fixed camera',c);bpy.context.collection.objects.link(o);s.camera=o;c.clip_start=.015
pl=plaster();cl=mat('Uniform 55% clay',(.46,.46,.46),.77);wall=mat('Inspection warm grey wall',(.29,.285,.27),.85);ceil=mat('Inspection warm white ceiling',(.69,.67,.60),.9)
if typ=='solo':
 a=actual('Near',pl)
 # The source is intended for the ceiling; grazing key arrives from the street below.
 light('window from left',(1.11,-.58,-.30),(1.53,-.08,.12),29,.40,(1,.91,.79))
 light('cross bounce',(2.38,-.29,.31),(1.63,-.07,.105),7,.35,(.80,.88,1))
 cam((2.54,-.89,-.24),(1.69,-.056,.101),52);render('01-standalone-cut-section')
 a.data.materials[0]=cl;render('02-same-camera-clay')
 a.hide_render=True;b=flat(cl);render('03-same-camera-flat-chamfer');a.hide_render=False;b.hide_render=True
 for ll in list(bpy.data.lights):ll.energy*=.1
 light('opposed edge catch',(2.5,-.49,-.11),(1.78,-.09,.08),25,.24,(.91,.96,1))
 cam((2.36,-.57,-.12),(1.79,-.074,.09),50);render('04-opposed-clay')
 a.data.materials[0]=pl;render('05-opposed-finish')
 wire=mat('actual topology finish',(.48,.48,.48),.72);nt=wire.node_tree;w=nt.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=1.;z=nt.nodes.new('ShaderNodeMixRGB');z.inputs[1].default_value=(.53,.53,.49,1);z.inputs[2].default_value=(.012,.022,.024,1);nt.links.new(w.outputs[0],z.inputs[0]);nt.links.new(z.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']);a.data.materials[0]=wire
 cam((2.86,-1.02,-.40),(1.35,-.06,.105),45);render('06-native-topology')
elif typ=='stop':
 a=actual('FinishedStopNear',pl)
 light('window from left',(1.11,-.58,-.30),(1.53,-.08,.12),29,.40,(1,.91,.79))
 light('cross bounce',(2.38,-.29,.31),(1.63,-.07,.105),7,.35,(.80,.88,1))
 cam((2.54,-.89,-.24),(1.69,-.056,.101),52);render('10-matched-formed-stop')
 a.data.materials[0]=cl;render('11-matched-formed-stop-clay')
 a.data.materials[0]=pl;a.location.z=2.816
 for lamp in list(bpy.data.lights):lamp.energy=0
 cube('actual plane receiver wall',(1.,.048,1.652),(4.,.096,3.304),wall)
 cube('actual plane receiver ceiling',(1.,-.75,3.04),(3.5,1.5,.08),ceil)
 light('raking side window',(2.55,-.88,2.36),(1.82,-.041,2.91),54,.5,(1,.92,.83))
 light('soft remote bounce',(.7,-.61,2.2),(1.85,-.062,2.91),6,.65,(.84,.9,1))
 cam((2.64,-.82,2.48),(1.79,-.06,2.914),54);render('12-formed-stop-against-wall')
elif typ=='rake':
 # End installed over a neutral wall. Same camera, wall and ceiling as the
 # high-key test in 12; only the lighting is changed. A second human-height
 # camera uses the same raking side-window lighting for realistic readability.
 a=actual('FinishedStopNear',pl);a.location.z=2.816
 cube('actual plane receiver wall',(1.,.048,1.652),(4.,.096,3.304),wall)
 cube('actual plane receiver ceiling',(1.,-.75,3.04),(3.5,1.5,.08),ceil)
 s.world.node_tree.nodes['Background'].inputs[1].default_value=.095
 light('raking opening along room wall',(.48,-.30,2.38),(1.85,-.08,2.91),24,.35,(1,.935,.85))
 light('gentle opposite fill',(2.65,-1.2,2.45),(1.85,-.08,2.91),3.5,.78,(.77,.85,1))
 cam((2.64,-.82,2.48),(1.79,-.06,2.914),54);render('13-formed-stop-window-graze')
 cam((2.48,-.92,1.55),(1.67,-.06,2.916),48);render('14-player-eye-1550mm-window-graze')
else:
 x=actual('ReceiveX',pl);z=actual('ReturnZ',pl)
 # Room surfaces are knock-down calibration planes, not separate production art.
 cube('wall A receiver',(1.,.055,1.5),(4.,.11,3.),wall);cube('wall B receiver',(2.055,-1.,1.5),(.11,4.,3.),wall)
 cube('ceiling fixing plane',(1.,-1.,3.055),(4.,4.,.11),ceil)
 light('lower left window',(.31,-1.21,1.63),(1.77,-.17,2.90),113,.85,(1,.90,.78))
 light('room bounce',(1.72,-1.42,2.3),(1.50,-.125,2.9),12,.60,(.78,.87,1))
 cam((.95,-1.02,2.37),(1.80,-.15,2.91),42);render('07-inside-corner-seated')
 z.location.x+=.012;render('08-inside-corner-12mm-negative');z.location.x-=.012
 cam((.83,-1.38,1.55),(1.58,-.23,2.9),39);render('09-player-eye-1550mm')
