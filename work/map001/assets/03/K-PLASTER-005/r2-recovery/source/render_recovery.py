"""True photographed and physically subdivided Heathwyn receiving-surface views. Source render in CPU Cycles only. Blackout control is actually a flat no-texture quad, not remapped illumination."""
from pathlib import Path
import bpy,os,sys,hashlib,json
from mathutils import Vector
r=Path(sys.argv[sys.argv.index('--')+1]).resolve();ald=Path(sys.argv[-1]).resolve();P=r/'production';O=r/'previews';O.mkdir(exist_ok=True);sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.adaptive_threshold=.015;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.view_settings.exposure=0.
def simple(name,color,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;return m,b
m,b=simple('Actual finite 2m captured CC0 clay finish',(.4,.35,.33),.8);n=m.node_tree.nodes;l=m.node_tree.links
def tx(name,cs):q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(P/name),check_existing=True);q.image.colorspace_settings.name=cs;q.extension='EXTEND';return q
t=tx('TEX_Heathwyn_Clay.jpg','sRGB');l.new(t.outputs[0],b.inputs['Base Color']);t=tx('TEX_Heathwyn_MicroNormalGL.png','Non-Color');no=n.new('ShaderNodeNormalMap');l.new(t.outputs[0],no.inputs['Color']);l.new(no.outputs[0],b.inputs['Normal']);t=tx('TEX_Heathwyn_ORM.png','Non-Color');sp=n.new('ShaderNodeSeparateColor');l.new(t.outputs[0],sp.inputs[0]);l.new(sp.outputs['Green'],b.inputs['Roughness']);l.new(sp.outputs['Blue'],b.inputs['Metallic'])
clay,_=simple('Identical neutral matte, NO maps or normal manipulation',(.40,.40,.40),.82);seat,_=simple('Neutral diagnostic original supporting architecture, not production art',(.29,.30,.30),.83)
def obj(file,mat):
 bpy.ops.wm.obj_import(filepath=str(file),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.name=file.stem;o.data.materials.clear();o.data.materials.append(mat);return o
skin=[obj(f,m)for f in sorted(P.glob('SM_Heathwyn*Near.obj'))];skin.append(obj(P/'SM_Heathwyn_BrokenOutPerimeter.obj',m))
backs=[]
for f in sorted(ald.glob('*.obj')):
 if '_LOD1' not in f.name:backs.append(obj(f,seat))
def face():
 me=bpy.data.meshes.new('Flat no displacement control');me.from_pydata([(0,-.1392,1.251),(2,-.1392,1.251),(2,-.1392,3),(0,-.1392,3)],[],[(0,1,2,3)]);me.update();o=bpy.data.objects.new('Physical flattening negative; all surface slopes removed',me);s.collection.objects.link(o);me.materials.append(clay);return o
flat=face();flat.hide_render=True
s.world=bpy.data.worlds.new('Exterior overcast ambient beside raking shallow sun');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.68,.75,.85,1);ambient.inputs['Strength'].default_value=.27
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
d=bpy.data.lights.new('Shallow sun along comb incision',type='SUN');d.energy=2.3;d.color=(1.,.95,.87);d.angle=.021;sun=bpy.data.objects.new('Raking comparison 1',d);s.collection.objects.link(sun);sun.location=(-2.,-.74,3.05);aim(sun,(1.,-.142,2.05))
ca=bpy.data.cameras.new('Registered inspection camera');ca.clip_start=.025;cam=bpy.data.objects.new('Actual upper receiver',ca);s.collection.objects.link(cam);s.camera=cam
spec=[('01-player-approach',(.65,-1.76,1.64),(.96,-.140,2.15),31,(750,505),'pbr'),('02-near-raking-surface',(.78,-.58,1.86),(1.15,-.141,1.91),43,(675,465),'pbr'),('03-matched-gray-physical',(.78,-.58,1.86),(1.15,-.141,1.91),43,(675,465),'clay'),('04-matched-flat-no-maps',(.78,-.58,1.86),(1.15,-.141,1.91),43,(675,465),'flat'),('05-alternate-upper-return',(1.55,-.66,1.58),(1.07,-.140,1.32),34,(675,465),'pbr')]
rows=[]
for name,loc,target,fl,xy,g in spec:
 for o in skin:o.hide_render=g=='flat';o.data.materials[0]=m if g=='pbr'else clay
 flat.hide_render=g!='flat';cam.location=loc;aim(cam,target);ca.lens=fl;s.render.resolution_x,s.render.resolution_y=xy;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);p=O/(name+'.png');rows.append({'view':name,'file':p.name,'sha256':sh(p),'bytes':p.stat().st_size,'surface':g,'camera_m':loc,'target_m':target,'lens_mm':fl,'pixels':xy})
 (E:=r/'evidence').joinpath('registered-capture-set.json').write_text(json.dumps({'renderer':'Blender Cycles CPU using actual candidate Godot-ready mesh and actual maps; surrounding original meshes only neutral geometry registration, not their complete original render out. No Godot GPU or gameplay claim.','physical_reference':'Alderwick R2 near original geometry; new surface covers y1.251..3.0m only. No effect on floor or hatches.','views':rows},indent=2)+'\n')
