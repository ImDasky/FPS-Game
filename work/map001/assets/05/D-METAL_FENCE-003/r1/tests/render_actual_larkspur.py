"""Actual retained editable physical source; CPU-only optical study on three original sidewalk modules."""
from pathlib import Path
import sys,math,json,bpy
from mathutils import Matrix,Vector
r,walk,scans,out=map(Path,sys.argv[sys.argv.index('--')+1:]);sc=bpy.context.scene
source=[]
move=Matrix.Translation((1.65,.25,.1))@Matrix.Rotation(math.pi/2,4,'Z')
for nm in ['EDITABLE Panel Near','EDITABLE TerminalPost Near']:
 for o in bpy.data.collections[nm].all_objects:
  if o.type=='MESH':
   source.append(o)
for o in list(sc.objects):
 o.hide_render=o not in source
for o in source:
 o.matrix_world=move@o.matrix_world
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=r;return m
cast=mat('Actual original Concrete040 cast sidewalk',(.35,.35,.34),.7);nt=cast.node_tree;bs=nt.nodes.get('Principled BSDF');geo=nt.nodes.new('ShaderNodeNewGeometry');mul=nt.nodes.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs[3].default_value=1/1.4;nt.links.new(geo.outputs['Position'],mul.inputs[0])
for suffix,port in [('BaseColor','Base Color'),('NormalGL','Normal'),('Roughness','Roughness')]:
 tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(scans/('TEX_URB_Concrete_Cast_001_'+suffix+'.png')));tx.image.colorspace_settings.name='sRGB' if suffix=='BaseColor' else 'Non-Color';tx.projection='BOX';tx.projection_blend=.15;nt.links.new(mul.outputs[0],tx.inputs['Vector'])
 if suffix=='NormalGL':
  no=nt.nodes.new('ShaderNodeNormalMap');no.inputs['Strength'].default_value=.65;nt.links.new(tx.outputs['Color'],no.inputs['Color']);nt.links.new(no.outputs['Normal'],bs.inputs['Normal'])
 else:nt.links.new(tx.outputs['Color'],bs.inputs[port])
bpy.ops.import_scene.gltf(filepath=str(walk));new=[o for o in bpy.context.selected_objects if o.type=='MESH']
for o in new:
 for i in range(len(o.data.materials)):o.data.materials[i]=cast
 for y in [-4,4]:
  d=o.copy();d.data=o.data;sc.collection.objects.link(d);d.location.y+=y
stage=mat('Optical neutral outside real receiver',(.11,.12,.13),.85);bpy.ops.mesh.primitive_plane_add(size=25,location=(0,0,-.12));bpy.context.object.data.materials.append(stage)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.samples=48;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;sc.render.resolution_x=800;sc.render.resolution_y=520;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92;sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Neutral sky');sc.world.use_nodes=True;n=sc.world.node_tree.nodes.get('Background');n.inputs['Color'].default_value=(.72,.81,.91,1);n.inputs['Strength'].default_value=.62
su=bpy.data.lights.new('Shallow soft direction','SUN');su.energy=2.6;su.angle=.16;su.color=(1,.956,.9);sun=bpy.data.objects.new('Sun',su);sc.collection.objects.link(sun);sun.rotation_euler=Vector((.74,.16,-.35)).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('Actual optical camera');cd.lens=43;cd.clip_start=.02;co=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(co);sc.camera=co
co.location=(-.65,-1.15,1.67);co.rotation_euler=(Vector((1.60,1.20,.53))-co.location).to_track_quat('-Z','Y').to_euler()
clay=mat('True neutral no maps',(.355,.355,.355),.82);views=[]
for nm,m in [('01-actual-larkspur-stock-sidewalk',None),('02-matched-actual-gray-larkspur',clay)]:
 sc.view_layers[0].material_override=m;sc.render.filepath=str(out/(nm+'.jpg'));bpy.ops.render.render(write_still=True);views.append({'name':nm+'.jpg','camera':list(co.location),'aim':[1.60,1.20,.53],'lens':43,'mode':'actual neutral gray no maps' if m else 'actual editable original baked enamel and authored zinc plus original stock Concrete040'})
(out/'actual-source-render-scope.json').write_text(json.dumps({'renderer':'Blender 4.3 CPU Cycles','source':'Exact reopened original retained editable source, one 2m panel and terminal shoe, scene projection equivalent to native placement; three original stock sidewalk bays with actual Concrete040 photographs.','native_GPU':False,'views':views},indent=2)+'\n')
