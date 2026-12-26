"""Photographic inspection of actual Godot-decoded triangles/UV/normals. Blender CPU Cycles, not a GPU/game capture."""
from pathlib import Path
import bpy,json,math,sys,hashlib
from mathutils import Vector
import numpy as np
root=Path(__file__).resolve().parents[1];E=root/'evidence';P=root/'previews';D=root.parent/'sources/donors'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012
sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=2
sc.render.resolution_x=900;sc.render.resolution_y=580;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.world=bpy.data.worlds.new('Soft overcast fill');sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.78,.85,1.,1.);bg.inputs['Strength'].default_value=.36
def basic(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;m.diffuse_color=(*col,1);return m
def pbr(name,base,norm,rough,ao,fac=1.0,nscale=.65):
 m=basic(name,(.5,.5,.5),.75);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 def tex(f,space='Non-Color'):
  n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(f),check_existing=True);n.image.colorspace_settings.name=space;return n
 color=tex(base,'sRGB');roughness=tex(rough);normal=tex(norm);ao_node=tex(ao)
 tint=nt.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.;tint.inputs[2].default_value=(fac,fac*.98 if fac<1 else 1,fac*.95 if fac<1 else 1,1);nt.links.new(color.outputs[0],tint.inputs[1]);nt.links.new(tint.outputs[0],bs.inputs['Base Color'])
 nt.links.new(roughness.outputs[0],bs.inputs['Roughness']);nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=nscale;nt.links.new(normal.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
 return m
T=D/'textures'
def ms(stem,labels):return [T/(stem+l+'.png') for l in labels]
stone=pbr('Limestone, registered four-strip original CC0',*ms('TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness','AO']))
conc=pbr('Structural cast, original Concrete040',*ms('TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness','AO']))
bed=pbr('Recessed bed, Concrete040 original',*ms('TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness','AO']),fac=.71)
asp=pbr('Dark street inspection context, Asphalt033',*[D/'stage-asphalt'/('Asphalt033_2K-PNG_'+f+'.png') for f in ['Color','NormalGL','Roughness','AmbientOcclusion']],nscale=.75)
clay=basic('Unified matte clay: no textures, no normal maps',(.44,.43,.41),.82)
wire=basic('Wireframe dark',(.022,.029,.032),.68);mat0=basic('Grade context matte',(.22,.22,.23),.84)
def rotate(v):return (float(v[0]),float(-v[2]),float(v[1]))
def center(t):
 a=max(0,min(1,(t-.25)/3.5));return .5*a**3*(a*(6*a-15)+10),.5/3.5*30*a*a*(a-1)**2
def sweep(v):
 x,y,z=v;t=-z;c,l=center(t);inv=1./math.sqrt(1.+l*l);return [c+x*inv,y,-t+x*l*inv]
def geom(name,source,pos=(0,0,0),swept=False):
 data=json.loads((E/source).read_text());group=[]
 for role,s in enumerate(data):
  path=s['material'].lower();material=stone if 'limestone' in path else bed if 'joint' in path else conc
  vs=[rotate(sweep(v) if swept else v) for v in s['p']]
  tri=np.asarray(s['i'],int).reshape(-1,3)[:,[0,2,1]]
  me=bpy.data.meshes.new(name+str(role));me.from_pydata(vs,[],tri.tolist());me.update()
  uv=me.uv_layers.new(name='Native registered UV');native_uv=np.asarray(s['uv']);normal=np.asarray([rotate(v) for v in s['n']]);ids=np.empty(len(me.loops),dtype=np.int32);me.loops.foreach_get('vertex_index',ids);xy=native_uv[ids].copy();xy[:,1]=1-xy[:,1];uv.data.foreach_set('uv',xy.astype('float32').reshape(-1))
  if not swept:
   for poly in me.polygons:poly.use_smooth=True
   me.normals_split_custom_set([tuple(q) for q in normal[ids]])
  obj=bpy.data.objects.new(name+str(role),me);sc.collection.objects.link(obj);obj.location=pos;me.materials.append(material);group.append(obj)
 return group
real=geom('Positive cut ', 'curb004-Near-native.json');flat=geom('Matched uncut contour ', 'curb004-Near-blind-flat-control.json');other=[]
other.extend(geom('Terminal 1 original recovered straight ','straight-Near.json',(0,-4,0)))
other.extend(geom('Terminal 2 original recovered straight ','straight-Near.json',(.5,4,0)))
other.extend(geom('Threshold front ', 'original-threshold-near.json',(0,-4,0)))
other.extend(geom('Threshold rear ', 'original-threshold-near.json',(.5,4,0)))
other.extend(geom('Swept diagnostic pavement ', 'original-threshold-near.json',swept=True))
def plane():
 me=bpy.data.meshes.new('Graded asphalt photo-inspection stage');vs=[(-45,-40,-.0003),(45,-40,-.0003),(45,50,-.0003),(-45,50,-.0003)];me.from_pydata(vs,[],[(0,1,2,3)]);me.update();uv=me.uv_layers.new()
 for i,l in enumerate(me.loops):v=vs[l.vertex_index];uv.data[i].uv=(v[0]/2.2,v[1]/2.2)
 o=bpy.data.objects.new('Ground at zero, not game map',me);sc.collection.objects.link(o);o.data.materials.append(asp);return o
ground=plane()
def disk(name,loc,target,watts,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=watts;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=disk('Warm cross street key',(-2.6,.25,2.15),(.36,2.49,.05),620,1.35,(1,.91,.78))
fill=disk('Sky bounce',(1.2,4.9,4.3),(.4,2.5,.09),175,4.1,(.77,.86,1))
cam=bpy.data.cameras.new('Inspection camera');obj=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(obj);sc.camera=obj;cam.clip_start=.018;cam.clip_end=140
def shoot(name,loc,at,lens,kind='actual',members=True,rev=False):
 obj.location=loc;obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens
 for o in real:o.hide_render=kind=='flat'
 for o in flat:o.hide_render=kind!='flat'
 for o in other:o.hide_render=not members
 sc.view_layers[0].material_override=clay if kind in ('clay','flat') else None
 if rev:key.location=(1.0,4.6,1.2);key.rotation_euler=(Vector(at)-key.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(P/(name+'.png'));bpy.ops.render.render(write_still=True)
 print('REAL_SOURCE_RENDER',name,flush=True)
 if rev:key.location=(-2.6,.25,2.15);key.rotation_euler=(Vector((.36,2.49,.05))-key.location).to_track_quat('-Z','Y').to_euler()
# Axes here are Blender X/Y plan, Z height; same lens/camera retained for positive and blind carved-away control.
jobs=[
 ('01-curb-in-street',(-1.65,.92,1.55),(.31,2.42,.065),34,'actual',True,False),
 ('02-carved-heel-finish',(-.295,2.11,.20),(.41,2.54,.053),53,'actual',True,False),
 ('03-carved-heel-clay',(-.295,2.11,.20),(.41,2.54,.053),53,'clay',True,False),
 ('04-same-camera-flat-reject',(-.295,2.11,.20),(.41,2.54,.053),53,'flat',True,False),
 ('05-reverse-raking',(-.28,2.96,.15),(.40,2.53,.049),52,'clay',True,True),
 ('06-original-terminal-and-recess',(-.96,1.02,.34),(.24,2.00,.059),34,'actual',True,False),
 ('07-assembled-scale',(-2.5,-.75,2.55),(.28,2.29,.06),26,'actual',True,False),
 ('08-first-terminal-joint',(-.31,-.29,.25),(.076,.032,.070),45,'actual',True,False),
 ]
wanted=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for j in jobs:
 if not wanted or j[0][:2] in wanted:shoot(*j)
