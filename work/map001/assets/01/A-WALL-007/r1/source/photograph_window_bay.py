"""Photograph the actual newly built twin-sash wall and real existing Rowan floor/Merrin ceiling in Blender.
No produced concept or substitute mesh. Other assembled objects reuse same source/selected donated production models."""
from pathlib import Path
import sys,os,math,hashlib,json
import numpy as np
import bpy
from mathutils import Vector
assetroot,original,rt,floor,ceiling,sidewalk,out=map(Path,sys.argv[sys.argv.index('--')+1:]);mode=os.environ.get('RIDGE_VIEW','street')
assert hashlib.sha256(original.read_bytes()).hexdigest()=='5360eb05cb6b6b59caa439c8fbed8889a33887d131c0e4755c4ab3951ec193b3'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('RIDGE_SAMPLES','78'));sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.026;sc.cycles.max_bounces=7;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.resolution_x=900;sc.render.resolution_y=572;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Cool ambient, not full-frame gray relight');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.70,.82,1.,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.28
lib=original.read_text();exec(lib[lib.index('def base('):lib.index("t=cer/'textures'")]);exec(lib[lib.index('clay,_=base'):lib.index("wall=empty('Original Alderwick")])
cast=pbr('CC0 original Concrete040',rt/'textures','TEX_URB_Concrete_Cast_001_');paint=pbr('Original painted plaster',rt/'textures','TEX_URB_Plaster_Painted_001_');powd=pbr('Original muted sage powder coat',rt/'assets/map001/architecture/A-DOOR_FRAME-002/material','TEX_Frame_Powder_')
# Match the native donor's subtle peel rather than injecting arbitrary exaggerated normal strength.
for z in powd.node_tree.nodes:
 if z.type=='NORMAL_MAP':z.inputs['Strength'].default_value=.125
seal,_=base('Original static buffer rubber',(.026,.032,.030),0,.78);glass,bs=base('Clear iron-tinted residential glass',(.70,.84,.805),0.,.095)
nt=glass.node_tree;tra=nt.nodes.new('ShaderNodeBsdfTransparent');tra.inputs[0].default_value=(.985,.991,.990,1)
gg=nt.nodes.new('ShaderNodeBsdfGlossy');gg.inputs['Color'].default_value=(.81,.90,.89,1);gg.inputs['Roughness'].default_value=.095
fr=nt.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.49;mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(fr.outputs[0],mix.inputs[0]);nt.links.new(tra.outputs[0],mix.inputs[1]);nt.links.new(gg.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
role_mats={'PiercedRenderedShell':paint,'TwinWeatherSills':cast,'OffsetWeatherHeads':paint,'TwinRebatedLiners':powd,'SetbackSashLeaves':powd,'FourRebatedWeathergaskets':seal,'FourRealPaneLights':glass}
win=empty('Original 4m Ridgemere seam, both complete openable-looking static lights');hashes={}
for k,material in role_mats.items():
 f=assetroot/'native'/('SM_URB_Ridgemere'+k+'_007.obj');o=obj(f,material,win);hashes[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
 # Clay-only: make panes entirely absent for explicit sight of two actual openings. Other views retain all four panes.
 if mode=='clay' and k=='FourRealPaneLights':o.hide_render=True
def instance(group,loc,ang,name):
 target=empty(name);target.location=xyz(loc);target.rotation_euler[2]=ang
 for k in list(group.children):
  z=k.copy();sc.collection.objects.link(z);z.parent=target
 return target
for loc,ang,lab in [((4,0,-4),math.pi,'Back wall'),((0,0,-4),-math.pi/2,'Left return'),((4,0,0),math.pi/2,'Right return'),((-4,0,0),0,'Actual adjoining bay')]:instance(win,loc,ang,lab)
# Original building ceiling 4x4 (Merrin) spans the interior between the four receiving bays.
ceil=empty('Original stood-up Merrin 4m ceiling');ceil.location=xyz((0,3,-4))
cm={'ServiceCeilingSubstrate':cast,'CeilingPerimeterSeat':powd,'SteppedDoubleSoffitFields':paint,'PiercedCentralServiceCassette':paint,'SpunServiceSocketReturn':powd}
for k,m in cm.items():obj(ceiling/('SM_URB_'+k+'_002.obj'),m,ceil)
# Rowan: exact decoded near Godot geometry and genuine registered 2K CC0 board texels. Reuse 4 instanced physical 2m bays.
raw=floor/'checks/baked-arrays';v=np.fromfile(raw/'Near.xyz','<f4').reshape(-1,3);nn=np.fromfile(raw/'Near.norm','<f4').reshape(-1,3);uv=np.fromfile(raw/'Near.uv0','<f4').reshape(-1,2);ii=np.fromfile(raw/'Near.indices','<i4').reshape(-1,3)[:,[0,2,1]]
pv=v[:,[0,2,1]].copy();pv[:,1]*=-1.;pn=nn[:,[0,2,1]].copy();pn[:,1]*=-1.;me=bpy.data.meshes.new('Existing 391 actual native wood staves');me.from_pydata(pv.tolist(),[],ii.tolist());me.update();me.polygons.foreach_set('use_smooth',[True]*len(ii));me.normals_split_custom_set_from_vertices(pn.tolist());layer=me.uv_layers.new(name='Registered floor stock');layer.data.foreach_set('uv',uv[ii.ravel()].ravel())
wood,s=base('Actual registered Poly Haven Rectangular Parquet',(.21,.11,.05),0.,.5);stock=floor/'stock';link=wood.node_tree.links.new;link(tx(wood,next(stock.glob('*diff*2k.jpg')),True),s.inputs['Base Color']);arm=tx(wood,next(stock.glob('*arm*2k.jpg')),False);sep=wood.node_tree.nodes.new('ShaderNodeSeparateColor');link(arm,sep.inputs[0]);link(sep.outputs[1],s.inputs['Roughness']);me.materials.append(clay if mode=='clay' else wood)
for x in [0,2.]:
 for z in [-4.,-2.]:
  o=bpy.data.objects.new('Original 2m floor receiver',me);sc.collection.objects.link(o);o.location=xyz((x,0,z))
# Original 4m sidewalk receiver, snug outside the facade (same registration as Sablewick).
before=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(sidewalk.resolve()));walkobs=[x for x in set(sc.objects)-before if x.type=='MESH'];deck=empty('Original D-SIDEWALK-001 real precast grade');deck.location=xyz((0,-.1,.050));deck.rotation_euler.z=-math.pi/2
for o in walkobs:
 o.parent=deck
 for i in range(len(o.data.materials)):o.data.materials[i]=cast
 if len(o.data.materials)==0:o.data.materials.append(clay if mode=='clay' else cast);o.data.materials.append(clay if mode=='clay' else cast)
instance(deck,(-4,-.10,.05),-math.pi/2,'Original neighboring sidewalk')
def aim(o,t):o.rotation_euler=(Vector(xyz(t))-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,l,t,pwr,size,h,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=pwr;d.shape='RECTANGLE';d.size=size;d.size_y=h;d.color=c;o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=xyz(l);aim(o,t)
area('Outdoor daylight soft sky',(3.1,3.58,2.85),(1.62,1.3,.12),195,2.4,2.3,(.84,.91,1.));area('Pavement returned component',(.65,.97,1.90),(1.69,1.65,.15),24,1.7,1.,(1.,.84,.69));area('Interior warm lamp bounce only',(3.1,2.35,-2.67),(.80,1.3,-1.8),67,.86,.8,(1.,.74,.51))
sun=bpy.data.lights.new('Actual low street sun','SUN');sun.energy=1.74;sun.angle=math.radians(2.1);sun.color=(1.,.89,.76);o=bpy.data.objects.new('Forward left sun',sun);sc.collection.objects.link(o);o.location=xyz((-.52,3.35,2.09));aim(o,(1.8,1.4,.12))
cam=bpy.data.objects.new('Proof camera at actual distances',bpy.data.cameras.new('Actual 4m bay'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.015
loc,tar,mm={'street':((.68,1.60,2.10),(1.99,1.63,.12),32),'both':((2.03,1.61,2.24),(1.95,1.62,.12),35),'recess':((.79,1.44,.557),(1.23,1.39,.127),40),'sill':((1.91,.748,.487),(1.39,.916,.285),43),'interior':((2.54,1.54,-1.76),(1.95,1.61,.12),33),'clay':((.79,1.44,.557),(1.23,1.39,.127),40),'wire':((1.82,1.43,.756),(1.37,1.17,.141),37)}[mode];cam.location=xyz(loc);aim(cam,tar);cam.data.lens=mm
dest=out/(mode+'.png');sc.cycles.seed=427;sc.render.filepath=str(dest.resolve());bpy.ops.render.render(write_still=True)
dest.with_suffix('.json').write_text(json.dumps({'asset':'A-WALL-007 Ridgemere R1 original','view':mode,'renderer':'Actual editable/native OBJ geometry, original project stock and physical scale in Blender Cycles CPU. Shader correspondence is not a claim of GPU/native image parity. No game match, full-map performance or art grade claimed.','seven_original_part_meshes':hashes,'genuine_receivers':['A-CEILING-002 Merrin 4m','A-FLOOR-001 Rowan four native near floor bays','D-SIDEWALK-001 original 4m'],'camera_m':loc,'target_m':tar,'focal_length_mm':mm,'samples':sc.cycles.samples,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()},indent=2)+'\n')
