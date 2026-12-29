"""Matched actual R2/R2.1 physical and PBR comparison from source meshes with exact same original real maps. One corrected 0.5m cell in actual wall, other original tile instances unchanged. No Godot GPU or generated image claim."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-3]).resolve();R1=Path(sys.argv[-2]).resolve();R2=Path(sys.argv[-1]).resolve();P=r/'production';D=R1/'production';O=r/'previews'/'actual-matched';O.mkdir(exist_ok=True,parents=True);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=128;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.006;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.view_settings.exposure=0.
def material(name,c,rgh):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=rgh;return m,b
m,b=material('Original exact shared buff-clay PBR',(.6,.42,.24),.7);n=m.node_tree.nodes;l=m.node_tree.links
def tex(name,cs):t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(D/name),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
c=tex('brown_brick_02_diff_2k.jpg','sRGB');l.new(c.outputs[0],b.inputs['Base Color']);nm=tex('TEX_Tallowick_ResidualNormalGL.png','Non-Color');x=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],x.inputs['Color']);l.new(x.outputs[0],b.inputs['Normal']);orm=tex('brown_brick_02_arm_2k.jpg','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness'])
clay,_=material('Neutral no maps material',(.37,.37,.37),.82);side,_=material('Diagnostic receiver',(.28,.28,.27),.8);bg,_=material('Neutral diagnostic floor',(.19,.20,.19),.9)
surfaces=[];old_cell=None;revised=None
def import_wall(f):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.rotation_euler.x+=math.pi/2;o.location.z=1.;bpy.context.view_layer.update();assert o.dimensions.z>.499 and o.dimensions.y<.005;o.data.materials.clear();o.data.materials.append(m);return o
for f in sorted(D.glob('*Near.obj')):
 o=import_wall(f);surfaces.append(o)
 for sx,sz in [(1.,0.),(0.,1.),(1.,1.)]:
  c=o.copy();c.data=o.data;c.location=o.location+Vector((sx,0,sz));s.collection.objects.link(c);surfaces.append(c)
  if f.name=='SM_Tallowick_BuffBrick_1_1_Near.obj' and (sx,sz)==(0.,1.):old_cell=c
assert old_cell is not None
reference=import_wall(R2/'production/SM_Tallowick_BuffBrick_1_1_Near_LipR2.obj');reference.location.z+=1.;surfaces.append(reference);revised=import_wall(P/'SM_Tallowick_BuffBrick_1_1_Near_LipR21.obj');revised.location.z+=1.;surfaces.append(revised)
def cube(n,loc,dim,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
carrier=cube('Diagnostic wall support behind physical surface',(1,.065,1),(2,.12,2),side);ground=cube('Neutral context floor',(1,-1.7,-.075),(7,5,.10),bg)
s.world=bpy.data.worlds.new('Neutral outdoor sky fill');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.78,.82,.88,1);ambient.inputs['Strength'].default_value=.48
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Actual same low-angle light',type='SUN');sd.energy=3.2;sd.color=(1,.92,.81);sd.angle=.022;sun=bpy.data.objects.new('Actual low angle wall light',sd);s.collection.objects.link(sun);sun.location=(-2.8,-.70,4.5);aim(sun,(.8,0,1.));ca=bpy.data.cameras.new('Actual matched source camera');ca.clip_start=.015;cam=bpy.data.objects.new('Matched source camera',ca);s.collection.objects.link(cam);s.camera=cam
# Same original archive broad close camera match, plus a controlled tight view fully inside corrected cell. Both matched pairs use exactly same lighting and samples.
shots=[('01-original-broad-pbr-r2','R2','pbr',(.64,-.66,1.38),(.93,0,1.28),57,(720,500),.48),('02-optimized-broad-pbr-r21','R21','pbr',(.64,-.66,1.38),(.93,0,1.28),57,(720,500),.48),('03-focused-gray-r2','R2','gray',(.67,-.48,1.38),(.77,0,1.26),60,(720,500),.28),('04-focused-gray-r21','R21','gray',(.67,-.48,1.38),(.77,0,1.26),60,(720,500),.28),('05-focused-pbr-r2','R2','pbr',(.67,-.48,1.38),(.77,0,1.26),60,(720,500),.28),('06-focused-pbr-r21','R21','pbr',(.67,-.48,1.38),(.77,0,1.26),60,(720,500),.28)]
rows=[]
for name,rev,kind,pos,target,lens,pix,fill in shots:
 for ob in surfaces:ob.hide_render=False;ob.data.materials[0]=clay if kind=='gray'else m
 old_cell.hide_render=True;reference.hide_render=rev=='R21';revised.hide_render=rev=='R2';ambient.inputs['Strength'].default_value=fill;cam.location=pos;aim(cam,target);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=89;s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=O/(name+'.jpg');rows.append({'path':p.relative_to(r).as_posix(),'revision':rev,'style':kind,'camera':pos,'target':target,'lens_mm':lens,'pixels':pix,'same_ambient':fill,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
 (r/'evidence/actual-r21-matched-render-register.json').write_text(json.dumps({'scope':'Actual matched Cycles CPU 128 samples no denoiser; original exact R1 PBR shared, actual R2 accepted scoped baseline and R2.1 optimized source geometry; same 0.5m cell swap only, other source bodies exact. Original broad camera retained, controlled focus view entirely on corrected local cell. Both revisions same lighting/camera/maps for each pair; gray no textures or normal maps. No full quality grade or native GPU.','views':rows},indent=2)+'\n')
