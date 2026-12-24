"""True Cycles views of the serialized native-import OBJ and its authored PBR textures."""
import bpy,sys,os,math
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
base=Path(__file__).resolve().parent.parent;asset=base/'project/Map001/Props/C-PLATE_CUP_BOTTLE-001'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; view=args[0] if args else 'beauty'
quick=os.getenv('MUG_QUICK')=='1';version=os.getenv('MUG_REVISION','r3')
ev=base/'proof'/version;ev.mkdir(exist_ok=True)
source=asset/'meshes'/('SM_RookMug_Far.obj' if view=='lod' else 'SM_RookMug_Near.obj')
bpy.ops.wm.obj_import(filepath=str(source),forward_axis='NEGATIVE_Z',up_axis='Y')
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH');assert sum(len(p.vertices)-2 for p in obj.data.polygons)== (1952 if view=='lod' else 7328)
def mat(name,col,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=r;return m
finish=mat('Rook slip glaze',(1,1,1),1.);nodes=finish.node_tree.nodes;links=finish.node_tree.links;bs=nodes.get('Principled BSDF')
for kind in ['BaseColor','Roughness','NormalGL']:
 tex=nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str(asset/'textures'/('RookMug_'+kind+'.png')));im.colorspace_settings.name='sRGB' if kind=='BaseColor' else 'Non-Color';tex.image=im
 if kind=='BaseColor':links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 elif kind=='Roughness':links.new(tex.outputs['Color'],bs.inputs['Roughness'])
 else:
  n=nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=1;links.new(tex.outputs['Color'],n.inputs['Color']);links.new(n.outputs['Normal'],bs.inputs['Normal'])
obj.data.materials.clear();obj.data.materials.append(finish)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=64 if view in ['beauty','material-close'] else 34;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.035;scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2;scene.render.threads_mode='FIXED';scene.render.threads=2
scene.render.resolution_x=780 if view=='beauty' else 620;scene.render.resolution_y=640 if view=='beauty' else 520;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.world=bpy.data.worlds.new('Studio neutral fill');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.65,.70,.75,1);bg.inputs['Strength'].default_value=.19
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
bpy.ops.mesh.primitive_plane_add(size=4,location=(0,0,-.00005));desk=bpy.context.object;desk.name='Neutral tabletop evidence fixture';desk.data.materials.append(mat('Quiet graphite counter',(.14,.15,.14),.72))
def area(name,pos,targ,power,sx,sy,col):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.color=col;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(targ)-o.location).to_track_quat('-Z','Y').to_euler()
area('long high window',(-.16,.13,.26),(0,0,.04),2.55,.115,.190,(1,.94,.83));area('side edge sweep',(.15,-.14,.18),(0,0,.05),2.0,.064,.150,(.81,.90,1));area('soft front fill',(.055,.21,.12),(0,0,.04),.55,.19,.15,(1,.98,.95))
cam=bpy.data.cameras.new('document camera');cam.sensor_width=36;cam.clip_start=.003;o=bpy.data.objects.new('document camera',cam);scene.collection.objects.link(o);scene.camera=o
def position(xyz,target,lens):o.location=xyz;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens
position((.045,.212,.138),(.015,0,.042),60)
if view=='presentation':
 # Same actual beauty camera and shader; resolve path noise at source. No image denoiser
 # is compiled into this build, and independent plates remain available unfiltered.
 scene.render.resolution_x=780;scene.render.resolution_y=640;scene.cycles.samples=240;scene.cycles.adaptive_threshold=.012
elif view=='alternate':position((-.08,-.18,.157),(.011,0,.047),51)
elif view=='neutral':position((.022,.235,.10),(.015,0,.045),60)
elif view=='material-close':position((.081,.128,.103),(.022,.012,.060),58)
elif view=='foot-graze':
 # Original imported-basis sidewall/heel-cutoff check; not an underbody close-up.
 desk.hide_render=True;obj.rotation_euler[0]=math.radians(70);obj.location.z=.046
 position((.036,.130,.092),(0,0,.045),73);scene.cycles.samples=128
elif view=='foot-surface':
 # Apply in world space after, rather than replacing, the OBJ import basis.
 # Tilt the negative-Z sole *toward* +Y; preserve measured geometry/UV/lighting.
 from mathutils import Matrix
 obj.matrix_world=Matrix.Translation((0,0,.046)) @ Matrix.Rotation(math.radians(96),4,'X') @ obj.matrix_world
 desk.hide_render=True
 position((.020,.146,.080),(0,0,.046),67);scene.cycles.samples=128
elif view=='mark-detail':
 position((.025,.133,.077),(0,.0375,.046),70);scene.cycles.samples=128
elif view=='underside':
 # Expose the native foot ring without retouching the surface; this pose is diagnostic.
 desk.hide_render=True;obj.rotation_euler[0]=math.radians(-81);obj.location.z=.042
 position((-.035,.215,.12),(.014,0,.050),57)
elif view in ['clay','negative','wire','scale']:
 clay=mat('Neutral clay',(.43,.44,.43),.68);obj.data.materials.clear();obj.data.materials.append(clay)
 position((-.015,.205,.143),(.014,0,.044),58)
 if view=='negative':
  # Same actual near vessel, same camera. Capped top and solid-filled handle are deliberate invalid controls only.
  bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.0358,depth=.001,location=(0,0,.0835));bpy.context.object.data.materials.append(clay)
  bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=16,location=(.052,0,.046));block=bpy.context.object;block.scale=(.016,.0021,.025);block.data.materials.append(clay)
 elif view=='wire':
  ink=mat('native topology lines',(.018,.023,.024),.76);w=obj.copy();w.data=obj.data.copy();scene.collection.objects.link(w);w.data.materials.clear();w.data.materials.append(ink);w.modifiers.new('mesh lines','WIREFRAME').thickness=.000168
 elif view=='scale':
  marker=mat('dark gauge',(.025,.032,.025),.78);strip=mat('gauge',(.64,.65,.62),.71)
  position((-.028,.243,.16),(.01,0,.041),55)
  def box(name,xyz,size,material):bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);b=bpy.context.object;b.name=name;b.dimensions=size;b.data.materials.append(material)
  box('separate 50 mm gauge',(-.058,0,.025),(.007,.001,.05),strip)
  for i in range(11):box('5mm gauge tick',(-.058,.0007,i*.005),(.005 if i%2==0 else .003,.0006,.00035),marker)
elif view=='lod':position((.08,.34,.19),(.013,0,.04),47)
if os.getenv('MUG_EVIDENCE_SOURCE'):
 # Optional paired old/new texture control on the unchanged production mesh.
 # Neither the object's coordinates, its renderer, its camera nor lighting changes.
 old=Path(os.environ['MUG_EVIDENCE_SOURCE'])
 for tx in finish.node_tree.nodes:
  if tx.type=='TEX_IMAGE':tx.image.filepath=str(old/Path(tx.image.filepath).name);tx.image.reload()
if quick:scene.cycles.samples=6;scene.render.resolution_percentage=45
scene.render.filepath=str(ev/(view+('-quick' if quick else '')+'.png'));bpy.ops.render.render(write_still=True)
