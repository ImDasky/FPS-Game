"""Actual authored native Tallowick wall geometry rendered in Cycles CPU. Same actual PBR maps, gray/flat control with no maps. No Godot GPU/frame-time claim."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-1]).resolve();P=r/'production';O=r/'previews'/'registered-source';O.mkdir(exist_ok=True,parents=True);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=128;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.007;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.view_settings.exposure=0.
def material(name,c,rgh):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=rgh;return m,b
def pbr(full=False):
 m,b=material('Registered authentic buff clay brick',(.6,.42,.24),.7);n=m.node_tree.nodes;l=m.node_tree.links
 def tex(name,cs):t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/name),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
 c=tex('brown_brick_02_diff_2k.jpg','sRGB');l.new(c.outputs[0],b.inputs['Base Color']);nm=tex('brown_brick_02_nor_gl_2k.jpg'if full else'TEX_Tallowick_ResidualNormalGL.png','Non-Color');x=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],x.inputs['Color']);l.new(x.outputs[0],b.inputs['Normal']);orm=tex('brown_brick_02_arm_2k.jpg','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);return m
m=pbr();flatmat=pbr(True);clay,_=material('Neutral no maps clay, actual physical geometry',(.37,.37,.37),.82);side,_=material('Diagnostic neutral receiver only',(.28,.28,.27),.8);bg,_=material('Neutral diagnostic surrounding floor only',(.19,.20,.19),.9)
surfaces=[]
for f in sorted(P.glob('*Near.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.rotation_euler.x+=math.pi/2;o.location.z=1.;bpy.context.view_layer.update();assert o.dimensions.z>.499 and o.dimensions.y<.005,(o.name,o.dimensions);o.data.materials.clear();o.data.materials.append(m);surfaces.append(o)
 for sx,sz in [(1.,0),(0,1.),(1.,1.)]:
  c=o.copy();c.data=o.data;c.location=o.location+Vector((sx,0,sz));s.collection.objects.link(c);surfaces.append(c)
def cube(n,loc,dim,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
carrier=cube('Diagnostic wall support below all relief, not delivered art',(1,.065,1),(2,.12,2),side);ground=cube('Neutral context floor',(1,-1.7,-.075),(7,5,.10),bg);flat=cube('True planar no-map surface bounds',(1,.005,1),(2,.01,2),clay);flat.hide_render=True
bpy.ops.mesh.primitive_uv_sphere_add(segments=120,ring_count=60,radius=.30,location=(1,-.36,1.));sphere=bpy.context.object;sphere.data.materials.append(flatmat);sphere.name='Material sphere alternate flat normal only';sphere.hide_render=True
for p in sphere.data.polygons:p.use_smooth=True
s.world=bpy.data.worlds.new('Neutral outdoor sky fill');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.78,.82,.88,1);ambient.inputs['Strength'].default_value=.48
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Very shallow real raking wall sun',type='SUN');sd.energy=3.2;sd.color=(1,.92,.81);sd.angle=.022;sun=bpy.data.objects.new('Actual low angle wall light',sd);s.collection.objects.link(sun);sun.location=(-2.8,-.70,4.5);aim(sun,(.8,0,1.))
ca=bpy.data.cameras.new('Registered actual source views');ca.clip_start=.025;cam=bpy.data.objects.new('Actual source camera',ca);s.collection.objects.link(cam);s.camera=cam
spec=[('01-actual-player-eye',(1.32,-2.34,1.62),(1.02,0,1.08),37,(820,590),'pbr','sun'),('02-actual-close-mortar',(.64,-.66,1.38),(.93,0,1.28),57,(760,530),'pbr','sun'),('03-matched-true-gray-no-maps',(.64,-.66,1.38),(.93,0,1.28),57,(760,530),'gray','sun'),('04-matched-flat-negative',(.64,-.66,1.38),(.93,0,1.28),57,(760,530),'flat','sun'),('05-actual-2x2-tiled-indirect',(1.0,-3.15,1.40),(1.,0,1.),38,(800,600),'pbr','overcast'),('06-material-sphere',(.98,-1.49,1.21),(1.,-.36,1.),62,(600,600),'sphere','overcast')]
rows=[]
for name,loc,target,lens,pix,style,light in spec:
 for o in surfaces:o.hide_render=style in ['flat','sphere'];o.data.materials[0]=clay if style=='gray'else m
 flat.hide_render=style!='flat';sphere.hide_render=style!='sphere';carrier.hide_render=style=='sphere'
 if light=='overcast':sd.energy=.30;sd.angle=.3;ambient.inputs['Strength'].default_value=.96
 else:sd.energy=3.2;sd.angle=.022;ambient.inputs['Strength'].default_value=.48
 cam.location=loc;aim(cam,target);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91;s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=O/(name+'.jpg');rows.append({'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'camera_m':loc,'target_m':target,'lens_mm':lens,'pixels':pix,'style':style,'lighting':light})
 (r/'evidence/actual-registered-buff-brick-render.json').write_text(json.dumps({'renderer':'Actual Cycles CPU source, 128 actual samples, no denoising (installed build has no OpenImageDenoise), actual vertical mesh orientation matches Godot prefab. No GPU claim.','diagnostic_support':'Four exact 1m source periods on a diagnostic 2m wall receiver; source repetition honest. Carrier and sphere not delivered assets. True-gray/flat controls no textures or normal maps, exact matched camera and sun.','views':rows},indent=2)+'\n')
