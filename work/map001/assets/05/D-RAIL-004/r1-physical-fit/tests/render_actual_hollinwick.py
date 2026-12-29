"""Actual emitted native meshes and actual original source PBR on exact stock sidewalk receiver; not generated concepts or GPU."""
from pathlib import Path
import bpy,math,sys,json
from mathutils import Matrix,Vector
r,foundation,out=map(Path,sys.argv[sys.argv.index('--')+1:]);sc=bpy.context.scene
for o in list(sc.objects):o.hide_render=True
for o in list(sc.objects):
 if o.type=='MESH':o.hide_set(True)
materials={n:bpy.data.materials[n]for n in ['TubeZinc','CastFittingZinc','HardwareZinc']}
def import_mesh(path):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(path.resolve()),import_pack_images=False);return [o for o in bpy.data.objects if o not in old and o.type=='MESH']
def place_meshes(parts,move):
 result=[]
 for o in parts:
  ob=o.copy();ob.data=o.data;sc.collection.objects.link(ob);ob.matrix_world=move@ob.matrix_world;ob.hide_render=False;ob.hide_set(False);result.append(ob)
 return result
move=Matrix.Translation((1.65,.25,.1))@Matrix.Rotation(math.pi/2,4,'Z')
bodies={}
for T in ['Near','Far']:
 current=[]
 for part in ['Panel','Terminal','StartCaps']:
  base=import_mesh(r/'production'/('Hollinwick'+part+'-'+T+'.glb'))
  for o in base:
   role=next(q for q in materials if o.name.startswith(q))
   for i in range(len(o.data.materials)):o.data.materials[i]=materials[role]
   o.hide_render=True;o.hide_set(True)
  if part=='Panel':
   for x in [0.,2.]:current+=place_meshes(base,move@Matrix.Translation((x,0,0)))
  elif part=='Terminal':current+=place_meshes(base,move@Matrix.Translation((4.,0,0)))
  else:current+=place_meshes(base,move)
 bodies[T]=current
def simple(n,c,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=rough;return m
cast=simple('Original shared stock Concrete040',(.35,.35,.34),.78);nt=cast.node_tree;bs=nt.nodes.get('Principled BSDF');geo=nt.nodes.new('ShaderNodeNewGeometry');mul=nt.nodes.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs[3].default_value=1/1.4;nt.links.new(geo.outputs['Position'],mul.inputs[0])
for suffix,port in [('BaseColor','Base Color'),('NormalGL','Normal'),('Roughness','Roughness')]:
 tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str((foundation/'textures'/('TEX_URB_Concrete_Cast_001_'+suffix+'.png')).resolve()));tx.image.colorspace_settings.name='sRGB'if suffix=='BaseColor'else'Non-Color';tx.projection='BOX';tx.projection_blend=.15;nt.links.new(mul.outputs[0],tx.inputs['Vector'])
 if suffix=='NormalGL':
  n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.65;nt.links.new(tx.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],bs.inputs['Normal'])
 else:nt.links.new(tx.outputs['Color'],bs.inputs[port])
walk=import_mesh(foundation/'D-SIDEWALK-001-Near.glb');receivers=[]
for o in walk:
 for i in range(len(o.data.materials)):o.data.materials[i]=cast
 o.hide_render=True
for y in [-4,0,4]:receivers+=place_meshes(walk,Matrix.Translation((0,y,0)))
stage=simple('Neutral review plane outside actual stock receiver bounds',(.082,.092,.102),.92);bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.12));bpy.context.object.data.materials.append(stage)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.samples=64;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.resolution_x=920;sc.render.resolution_y=620;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92;sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Neutral daylight reflection sky');sc.world.use_nodes=True;n=sc.world.node_tree.nodes.get('Background');n.inputs['Color'].default_value=(.70,.78,.88,1);n.inputs['Strength'].default_value=.52
sun=bpy.data.lights.new('Soft raking sun','SUN');sun.energy=2.6;sun.angle=.11;sun.color=(1.,.958,.91);ob=bpy.data.objects.new('Sun',sun);sc.collection.objects.link(ob);ob.rotation_euler=Vector((.66,.42,-.40)).to_track_quat('-Z','Y').to_euler()
# Neutral bright area soft daytime sky reflection panel (not geometry or map prop) for brushed metal response, unchanged all views.
sky=bpy.data.lights.new('Broad exterior reflected daylight','AREA');sky.energy=240.;sky.shape='DISK';sky.size=5.;sky.color=(.85,.90,1.);o=bpy.data.objects.new('Soft sky card light',sky);sc.collection.objects.link(o);o.location=(-1.5,3.,4.);o.rotation_euler=(Vector((1.65,2.,.6))-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Actual proof viewpoint');cam.clip_start=.02;cam.clip_end=80.;co=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_width=36.
clay=simple('Clay no maps',(.355,.355,.355),.8);wire=simple('Actual triangle topology',(.4,.41,.42),.8);n=wire.node_tree.nodes;L=wire.node_tree.links;w=n.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.75;mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.4,.41,.42,1);mix.inputs[2].default_value=(.02,.025,.03,1);L.new(w.outputs[0],mix.inputs[0]);L.new(mix.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
views=[
 ('01-actual-assembled-double-tube',(-1.0,-1.6,1.65),(1.65,2.0,.55),35,'Near',None),
 ('02-actual-reverse-assembled',(3.9,5.6,1.62),(1.65,2.2,.59),35,'Near',None),
 ('03-actual-saddle-socket-close',(0.91,1.54,1.17),(1.65,2.25,.96),66,'Near',None),
 ('04-matched-saddle-gray-no-maps',(0.91,1.54,1.17),(1.65,2.25,.96),66,'Near',clay),
 ('05-actual-drilled-flange-foot-close',(1.02,1.72,.38),(1.65,2.25,.14),62,'Near',None),
 ('06-matched-far-assembled',(-1.0,-1.6,1.65),(1.65,2.0,.55),35,'Far',None),
 ('07-actual-native-wire',(0.45,1.2,1.62),(1.65,2.25,.66),52,'Near',wire)]
meta=[]
for nm,pos,aim,lens,T,mode in views:
 for tier,items in bodies.items():
  for o in items:o.hide_render=tier!=T
 sc.view_layers[0].material_override=mode;co.location=pos;co.rotation_euler=(Vector(aim)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;sc.render.filepath=str(out/(nm+'.jpg'));bpy.ops.render.render(write_still=True);meta.append({'file':nm+'.jpg','actual_camera':pos,'aim':aim,'lens':lens,'true_native_tier':T,'material_mode':mode.name if mode else'original authored zinc and actual original Concrete040'});print('HOLLINWICK_ACTUAL',nm,flush=True)
(out/'actual-render-scope.json').write_text(json.dumps({'renderer':'Blender 4.3 Cycles CPU; real emitted native GLBs with actual registered authored zinc material and exact existing real stock sidewalk bodies. Two actual panel instances, one actual matching terminal, one actual start cap pair. Neutral outside stage and lighting only, no real map or native Godot GPU claim.','frames':meta},indent=2)+'\n')
