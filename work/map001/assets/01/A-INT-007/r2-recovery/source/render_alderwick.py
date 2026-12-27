"""Cycles CPU evidence of the original Alderwick native meter meshes and their authentic scan UVs.
No concept images, substitute pixel painting or native hardware assertions. Blender can rebuild the panels
directly from their committed native OBJ. Modes closed/open/rake/clay/section share the same near meshes."""
from pathlib import Path
import sys,os,math,json,hashlib
import bpy
from mathutils import Vector
d,don,cer,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.parent.mkdir(parents=True,exist_ok=True);mode=os.environ.get('ALDER_VIEW','closed')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('SAMPLES','60'));sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.032;sc.cycles.max_bounces=5
sc.world=bpy.data.worlds.new('Daylight inspection');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.72,.78,.82,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.26
sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('RENDER_THREADS','3'));sc.render.resolution_x=int(os.environ.get('ALDER_W','760'));sc.render.resolution_y=int(os.environ.get('ALDER_H','520'));sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.05
if mode in ('clay','flat','reverse','rake'):sc.render.resolution_x=760;sc.render.resolution_y=520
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
clay,_=base('Single neutral clay, no normal maps or textures',(.48,.48,.48),0,.61)
wire,wbs=base('Actual topology: sub-pixel native triangle edges',(.64,.68,.72),0,.8)
w=wire.node_tree.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs['Size'].default_value=.43
mix=wire.node_tree.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.62,.66,.70,1);mix.inputs[2].default_value=(.03,.043,.057,1);wire.node_tree.links.new(w.outputs[0],mix.inputs[0]);wire.node_tree.links.new(mix.outputs[0],wbs.inputs['Base Color'])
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
 me=bpy.data.meshes.new(p.stem);me.from_pydata(V,[],T);me.update();uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',[c for j in TU for c in U[j]]);me.normals_split_custom_set(tuple(N[j] for j in TN));o=bpy.data.objects.new(p.stem,me);sc.collection.objects.link(o);o.data.materials.append(wire if mode=='wire' else clay if mode in ('clay','flat','reverse') else mat);o.parent=group;return o
def empty(n):
 e=bpy.data.objects.new(n,None);sc.collection.objects.link(e);return e
wall=empty('Original Alderwick stepped service partition');panel=empty('Actual removable 9-tile carrier group')
roles={'SteppedBlindPartition':plaster,'FourIsolatedSeats':buf,'HemmedLiftoutCarrier':coat,'DrawnReceiverAndLedge':coat}
moving=['HemmedLiftoutCarrier','CarrierMortar','NineCarrierTiles'];SHA={}
for f in sorted((d/'native').glob('*.obj')):
 if '_LOD1' in f.stem:continue
 what=f.stem.removeprefix('SM_URB_Alderwick').removesuffix('_007')
 o=obj(f,roles.get(what,ceramic),panel if what in moving else wall);SHA[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
if mode=='open':
 # Only three original components moved together; no replacement ‘open’ artwork. Pose outside the recess exposes
 # the actually modeled closed rear metal receiver, not a passage into the next building.
 panel.location=xyz((.68,0,.238))
if mode=='assembled':
 # Two aligned real instances and one actual 90-degree return. Copy object transforms, not source meshes.
 for i,(x,z,ang) in enumerate([(2,0,0),(4,-.134,math.pi/2)]):
  assembly=empty('Real neighboring module '+str(i+2));assembly.location=xyz((x,0,z));assembly.rotation_euler[2]=ang
  for o in list(wall.children)+list(panel.children):
   copy=o.copy();sc.collection.objects.link(copy);copy.parent=assembly
if mode=='flat':
 # Explicit rejected control. Replace only the wainscot geometry by a solid color plane; preserve camera, crop,
 # floor, sun, surroundings and real plaster. Never used in any production/native file.
 for o in list(wall.children)+list(panel.children):
  if 'SteppedBlindPartition' not in o.name:o.hide_render=True
 dm=bpy.data.meshes.new('Rejected flat surface');dm.from_pydata([xyz(v) for v in [(0,.02,.1486),(2,.02,.1486),(2,1.251,.1486),(0,1.251,.1486)]],[],[(0,1,2,3)]);dm.update()
 co=bpy.data.objects.new('Flat gray plane NEGATIVE CONTROL ONLY',dm);sc.collection.objects.link(co);co.data.materials.append(clay)
# Receiving-test floor: UV projected in actual metres, one original scan every 1.5 m.
me=bpy.data.meshes.new('Inspection plane');me.from_pydata([(-3,1,0),(8,1,0),(8,-7,0),(-3,-7,0)],[],[(3,2,1,0)]);me.update();uv=me.uv_layers.new(name='UVMap')
for loop in me.loops:
 v=me.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(v.x/1.5,v.y/1.5)
o=bpy.data.objects.new('Inspection floor, not a completed Map001 modular floor',me);sc.collection.objects.link(o);o.data.materials.append(clay if mode in ('clay','wire','reverse','flat') else conc)
def aim(o,target):o.rotation_euler=(Vector(xyz(target))-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,loc,target,energy,size,colour):
 dat=bpy.data.lights.new(n,'AREA');dat.energy=energy;dat.shape='DISK';dat.size=size;dat.color=colour;o=bpy.data.objects.new(n,dat);sc.collection.objects.link(o);o.location=xyz(loc);aim(o,target)
if mode=='neutral':
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
 area('Neutral broad 5600K inspection',(1.1,2.55,2.85),(1.,.90,.13),145.,2.3,(1.,1.,1.))
else:
 area('Day window grazing',(1.8,2.62,1.55),(.80,.68,.15),77.,1.05,(.91,.96,1.0))
 area('Warm plaster bounce',(-.72,1.91,1.46),(.70,1.05,.13),28.,1.55,(1.,.89,.79))
 sd=bpy.data.lights.new('Directional inspection light','SUN');sd.energy=1.24;sd.angle=math.radians(3.);o=bpy.data.objects.new('Directional sun for real relief',sd);sc.collection.objects.link(o);o.location=xyz((3.3,2.46,1.35) if mode!='reverse' else (-1.9,1.85,1.20));aim(o,(.70,.62,.13))
cam=bpy.data.objects.new('Physical eye',bpy.data.cameras.new('Alderwick independent proof camera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.012
if mode in ('rake','clay','reverse','flat'):cam.location=xyz((.30,1.29,.65));aim(cam,(.87,.984,.145));cam.data.lens=40
elif mode=='assembled':cam.location=xyz((.35,1.55,2.65));aim(cam,(2.06,.97,.14));cam.data.lens=28
elif mode=='section':cam.location=xyz((.20,.30,.43));aim(cam,(.74,.20,.145));cam.data.lens=38
else:cam.location=xyz((.37,1.51,1.66));aim(cam,(1.0,.75,.135));cam.data.lens=32
sc.cycles.seed=73;sc.render.filepath=str(out.resolve());bpy.ops.render.render(write_still=True)
out.with_suffix('.json').write_text(json.dumps({'asset':'A-INT-007 R2 recovery','mode':mode,'renderer':'Blender 4.3 CPU path trace; no native Godot pixels, game performance/placement or full visual approval claim.','original_inputs':SHA,'moving_nodes':moving,'camera_blender':list(cam.location),'panel_translation_blender':list(panel.location),'samples':sc.cycles.samples,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2)+'\n')
