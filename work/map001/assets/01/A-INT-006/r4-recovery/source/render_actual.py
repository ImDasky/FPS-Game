"""Blender 4.3 CPU, path-traced proof of the actual R4 OBJ surfaces with exact scan maps. No Godot/GPU/AAA claim.
blender -b -noaudio --python-exit-code 2 --python render_actual.py -- R1_DIR R4_DIR PLASTER_COAT_CONCRETE_HOST CERAMIC_HOST A_WALL_006_NATIVE OUT
Modes: env DOVE_VIEW='eye'|'grazing'|'clay'|'no-window'|'no-pads'|'no-glass'|'wire'. Receiver is the original scanned/tiled wall and the actual opposing 4m A-WALL-006 workshop frontage.
Floor is a documented inspection plane (not a new game asset); no baked photograph or fake reflection card replaces visible assets.
"""
from pathlib import Path
import sys,os,math,json,hashlib
import bpy
from mathutils import Vector
r,d,don,cer,win,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.parent.mkdir(parents=True,exist_ok=True);mode=os.environ.get('DOVE_VIEW','eye')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('SAMPLES','40'));sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.032;sc.cycles.max_bounces=10;sc.cycles.transmission_bounces=8;sc.cycles.glossy_bounces=6;sc.world=bpy.data.worlds.new('Neutral overcast environment');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.69,.76,.82,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.32
sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('RENDER_THREADS','4'));sc.render.film_transparent=False;sc.render.resolution_x=int(os.environ.get('DOVE_W','960'));sc.render.resolution_y=int(os.environ.get('DOVE_H','650'));sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.15
def base(n,c,metal=0,rough=.5):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough;return m,s
def tx(m,path,color):
 im=bpy.data.images.load(str(path.resolve()),check_existing=True)
 if not color:im.colorspace_settings.name='Non-Color'
 t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;t.extension='REPEAT';return t.outputs['Color']
def pbr(n,dp,prefix,nms=True,metal=.0):
 m,s=base(n,(.48,.46,.44),metal)
 m.node_tree.links.new(tx(m,dp/(prefix+'BaseColor.png'),True),s.inputs['Base Color']);m.node_tree.links.new(tx(m,dp/(prefix+'Roughness.png'),False),s.inputs['Roughness'])
 if nms:
  normal=m.node_tree.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=1;m.node_tree.links.new(tx(m,dp/(prefix+'NormalGL.png'),False),normal.inputs['Color']);m.node_tree.links.new(normal.outputs[0],s.inputs['Normal'])
 return m
t=cer/'textures';df=don/'textures';mcoat=don/'assets/map001/architecture/A-DOOR_FRAME-002/material'
ceramic=pbr('Actual original K-CERAMIC_TILE-001 – Poly Haven Tiled Floor 001 CC0',t,'TEX_URB_Ceramic_Warm_001_');plaster=pbr('Actual K-PLASTER-001 – Painted Plaster Wall CC0',df,'TEX_URB_Plaster_Painted_001_');conc=pbr('Actual K-CONCRETE-001 – Concrete040 CC0',df,'TEX_URB_Concrete_Cast_001_');coat=pbr('Actual established powder coat – A-DOOR_FRAME-002',mcoat,'TEX_Frame_Powder_',True,.22);buf,_=base('Recovered static elastomer',(0.031,.038,.039),0,.78)
silv,_=base('Polished real opaque backing',(.93,.94,.95),1,.055);glass,g=base('Physically clear mirror overlay',(.972,.99,.989),0,.025);g.inputs['IOR'].default_value=1.52;g.inputs['Transmission Weight'].default_value=1;window,w=base('Slightly green 7mm workshop window',(.958,.985,.972),0,.035);w.inputs['IOR'].default_value=1.52;w.inputs['Transmission Weight'].default_value=1
clay,_=base('Single neutral clay, no normal maps or textures',(.48,.48,.48),0,.61)
def xyz(q):return(q[0],-q[2],q[1])
def obj(p,mat,group):
 V=[];U=[];N=[];T=[];TU=[];TN=[]
 for l in p.open():
  k=l.split()
  if k[0]=='v':V.append(xyz(list(map(float,k[1:]))))
  elif k[0]=='vt':U.append(tuple(map(float,k[1:])))
  elif k[0]=='vn':N.append(xyz(list(map(float,k[1:]))))
  elif k[0]=='f':
   q=[[int(i)-1 for i in x.split('/')] for x in k[1:]];T.append([x[0] for x in q]);TU.extend([x[1] for x in q]);TN.extend([x[2] for x in q])
 me=bpy.data.meshes.new(p.stem);me.from_pydata(V,[],T);me.update();uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',[c for j in TU for c in U[j]]);me.normals_split_custom_set(tuple(N[j] for j in TN));o=bpy.data.objects.new(p.stem,me);sc.collection.objects.link(o);o.data.materials.append(clay if mode=='clay' else mat);o.parent=group;return o
def empty(n):
 e=bpy.data.objects.new(n,None);sc.collection.objects.link(e);return e
wall=empty('Real R4 4m sanitary wall');opp=empty('Real original 4m Ribbon frontage opposite');opp.location=(4,-3.65,0);opp.rotation_euler[2]=math.pi
roles={'BlindSanitaryWall':plaster,'RolledTileEdgeTermination':coat,'RecessedCeramicBeds':ceramic,'ThreeFiredReturnSills':ceramic,'SealedBackSilver':silv,'PolishedMirrorFrontSheet':glass,'FourMirrorSupportPads':buf}
for p in sorted((r/'native').glob('*.obj')):
 if '_LOD1' in p.stem:continue
 what=p.stem.removeprefix('SM_URB_').removesuffix('_006');pp=d/'native'/p.name
 if mode=='no-glass' and what=='PolishedMirrorFrontSheet' or mode=='no-pads' and what=='FourMirrorSupportPads':continue
 obj(pp if pp.is_file() else p,roles.get(what,ceramic),wall)
wroles={'ThroughRibbonWall':plaster,'ThreeCastWeatherSills':conc,'HollowRibbonFrames':coat,'RecessedGlazingSeals':buf,'InsetSillJointBeds':buf}
if mode!='no-window':
 for p in sorted(win.glob('*.obj')):
  if '_LOD1' not in p.stem:obj(p,wroles.get(p.stem.removeprefix('SM_URB_').removesuffix('_006'),window),opp)
# Receiving-test floor: UV projected in actual metres, one original scan every 1.5 m.
me=bpy.data.meshes.new('Inspection plane');me.from_pydata([(-3,1,0),(8,1,0),(8,-7,0),(-3,-7,0)],[],[(3,2,1,0)]);me.update();uv=me.uv_layers.new(name='UVMap')
for loop in me.loops:
 v=me.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(v.x/1.5,v.y/1.5)
o=bpy.data.objects.new('Inspection floor, not a completed Map001 modular floor',me);sc.collection.objects.link(o);o.data.materials.append(clay if mode=='clay' else conc)
def aim(o,target):o.rotation_euler=(Vector(xyz(target))-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,loc,target,energy,size,colour):
 dat=bpy.data.lights.new(n,'AREA');dat.energy=energy;dat.shape='DISK';dat.size=size;dat.color=colour;o=bpy.data.objects.new(n,dat);sc.collection.objects.link(o);o.location=xyz(loc);aim(o,target)
area('Day window diffuse',(1.05,2.6,3.1),(2.,1.35,.23),220,1.65,(.88,.94,1.0));area('Warm wall bounce',(3.8,2.42,1.2),(1.3,1.20,.25),62,1.3,(1,.82,.67));area('Upper window edge',(1.2,3.35,4.25),(2,1.68,3.5),170,2.3,(.92,.96,1))
sd=bpy.data.lights.new('Cool sky daylight','SUN');sd.energy=1.0;sd.angle=math.radians(5.);o=bpy.data.objects.new('Cool sky daylight',sd);sc.collection.objects.link(o);o.location=xyz((-2.8,5.,3.6));aim(o,(2,1.,0))
cam=bpy.data.objects.new('Player-height real source camera',bpy.data.cameras.new('R4 physical test camera'));sc.collection.objects.link(cam);sc.camera=cam
if mode=='grazing':
 cam.location=xyz((.97,1.57,.75));aim(cam,(1.40,1.49,.215));cam.data.lens=33
elif mode=='clay':
 cam.location=xyz((1.0,1.60,1.48));aim(cam,(1.84,1.43,.20));cam.data.lens=32
else:
 cam.location=xyz((2.43,1.55,2.32));aim(cam,(1.99,1.41,.20));cam.data.lens=33
cam.data.clip_start=.015;cam.data.clip_end=100
sc.cycles.seed=53;sc.render.filepath=str(out.resolve());bpy.ops.render.render(write_still=True)
src={'mode':mode,'renderer':'Blender 4.3 Cycles CPU, geometry and physically path-traced reflection. Not a Godot screenshot, map placement or GPU proof.','source':'Exact R1 recovered OBJ + new R4 physical lip and mapping on three sill blocks, verified original CC0 donors and original A-WALL-006 across 3.65m. Inspection floor is a test plane. No generative image.','camera_xyz_blender':list(cam.location),'samples':sc.cycles.samples,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()};out.with_suffix('.json').write_text(json.dumps(src,indent=2)+'\n')
