"""Actual Blender Cycles CPU source visual witness, registered real native atlas/meshes, separate gray and geometrically flat controls. No Godot GPU screenshot claim."""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
r=Path(sys.argv[-1]).resolve();P=r/'production';O=r/'previews'/'actual';O.mkdir(exist_ok=True,parents=True);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=72;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.007;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX'
def mat(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;return m,b
def photo(nm):
 m,b=mat('Actual registered Bexley fine cast faces',(.35,.35,.35),.8);n=m.node_tree.nodes;l=m.node_tree.links;b.inputs['Metallic'].default_value=0;b.inputs['Specular IOR Level'].default_value=.41
 def t(name,cs):q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(P/('TEX_Bexley_CastAtlas_'+name+'.png')),check_existing=True);q.image.colorspace_settings.name=cs;q.extension='EXTEND';return q
 l.new(t('Albedo','sRGB').outputs[0],b.inputs['Base Color']);ns=n.new('ShaderNodeNormalMap');l.new(t(nm,'Non-Color').outputs[0],ns.inputs['Color']);l.new(ns.outputs[0],b.inputs['Normal']);sep=n.new('ShaderNodeSeparateColor');l.new(t('ORM','Non-Color').outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);return m
m=photo('ResidualNormalGL');flat_pbr=photo('NormalGL');gray,_=mat('Pure neutral gray no textures or any normal maps',(.42,.42,.42),.83);support,_=mat('Nonproduction neutral receiving wall and dark joint backing',(.13,.14,.15),.83)
panels=[];front=[]
for f in sorted(P.glob('*.obj')):
 if '_Far' in f.stem:continue
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 ob=bpy.context.selected_objects[0];ob.name=f.stem;ob.data.materials.clear();ob.data.materials.append(m);i=int(f.stem.split('_')[3]);ob.location.x=i*.808;panels.append(ob)
 if '_Near' in f.stem:front.append(ob)
def cube(name,loc,dims,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
wall=cube('Diagnostic original plane behind actual cast swatches',(.804,.09,.8),(1.608,.18,1.6),support)
floor=cube('Diagnostic context floor',(.804,-.4,-.065),(5,4,.1),support)
# Matched real plane control only replaces actual face mesh and keeps camera, light, neutral material and all supporting body intact.
planes=[]
for k in range(2):
 x=k*.808;z=.03;v=[(x,-z,0),(x+.8,-z,0),(x+.8,-z,1.6),(x,-z,1.6)];mesh=bpy.data.meshes.new('Actual flat negative');mesh.from_pydata(v,[],[(0,1,2,3)]);mesh.update();ob=bpy.data.objects.new('Truly flat no-map control',mesh);s.collection.objects.link(ob);mesh.materials.append(gray);ob.hide_render=True;planes.append(ob)
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=.36,location=(.8,-.55,.6));sphere=bpy.context.object;sphere.data.materials.append(flat_pbr);sphere.hide_render=True
# A full-normal atlas sample of A only, tightly restricted padded region; other panel is deliberately separately UV mapped.
for loop in sphere.data.uv_layers.active.data:
 loop.uv.x=(16+992*loop.uv.x)/2048;loop.uv.y=(16+2016*loop.uv.y)/2048
for poly in sphere.data.polygons:poly.use_smooth=True
s.world=bpy.data.worlds.new('Neutral outdoor shade');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.70,.76,.87,1);ambient.inputs['Strength'].default_value=.34
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Grazing direct sun',type='SUN');sd.color=(1,.94,.85);sd.energy=2.6;sd.angle=.022;sun=bpy.data.objects.new('True shallow wall grazing',sd);s.collection.objects.link(sun);sun.location=(-2.5,-1.0,2.5);aim(sun,(.8,-.03,1.0));ca=bpy.data.cameras.new('Registered view');ca.clip_start=.014;cam=bpy.data.objects.new('Actual source inspection',ca);s.collection.objects.link(cam);s.camera=cam
spec=[
 ('01-actual-paired-player-height',(.29,-2.25,1.64),(.81,-.03,.85),37,(760,520),'pbr','sun'),
 ('02-actual-close-cast-air-pores',(.92,-.38,1.16),(1.15,-.03,1.19),48,(710,490),'pbr','sun'),
 ('03-matched-neutral-gray-physical',(.92,-.38,1.16),(1.15,-.03,1.19),48,(710,490),'gray','sun'),
 ('04-matched-actual-triangle-faces',(.92,-.38,1.16),(1.15,-.03,1.19),48,(710,490),'faces','sun'),
 ('05-matched-truly-flat-no-maps',(.92,-.38,1.16),(1.15,-.03,1.19),48,(710,490),'flat','sun'),
 ('06-paired-joint-indirect',(.67,-.89,1.34),(.80,-.03,1.21),43,(720,510),'pbr','cloud'),
 ('07-material-sphere-neutral',(.8,-1.85,.98),(.8,-.55,.60),52,(580,580),'sphere','cloud'),
 ('08-alternate-low-light',(1.85,-1.3,1.61),(.88,-.03,1.09),44,(710,490),'pbr','low')]
rows=[]
for name,loc,targ,lens,pix,style,light in spec:
 for ob in panels:
  is_front=ob in front;ob.hide_render=(style=='sphere')or(style=='flat' and is_front);ob.data.materials[0]=m if style=='pbr'else gray
  if is_front:
   for poly in ob.data.polygons:poly.use_smooth=style!='faces'
 for ob in planes:ob.hide_render=style!='flat'
 sphere.hide_render=style!='sphere';wall.hide_render=style=='sphere';floor.hide_render=style=='sphere'
 if light=='sun':sd.energy=2.6;sd.angle=.022;ambient.inputs['Strength'].default_value=.34
 elif light=='cloud':sd.energy=.32;sd.angle=.32;ambient.inputs['Strength'].default_value=.90
 else:sd.energy=.45;sd.angle=.08;ambient.inputs['Strength'].default_value=.19
 cam.location=loc;aim(cam,targ);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);p=O/(name+'.png');rows.append({'file':p.relative_to(r).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'camera':loc,'target':targ,'lens':lens,'style':style,'lighting':light})
 (r/'evidence/actual-render-register.json').write_text(json.dumps({'renderer':'Blender 4.3.2 Cycles CPU actual native-ready mesh/actual registered 2K atlas, 72 samples no denoiser. Gray disables maps, faces additionally disables smooth shading, flat swaps real front with planar control. Not Godot GPU. Diagnostic support separate and not shipped architecture.','views':rows},indent=2)+'\n')
