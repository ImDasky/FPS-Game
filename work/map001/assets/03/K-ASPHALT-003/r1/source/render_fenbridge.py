"""Actual delivered OBJ topology/registered source material, physical road period. Matched map-free clay and planar negative. CPU Cycles optical proof; no Godot GPU claim."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-1]).resolve();P=r/'production';O=r/'previews'/'registered-source';O.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=112;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.009;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.view_settings.exposure=.4
def material(name,c,rgh):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=rgh;return m,b
def pbr(full=False):
 m,b=material('Registered authentic dry patched road asphalt',(.2,.2,.19),.85);n=m.node_tree.nodes;l=m.node_tree.links;b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=.38
 def tex(name,cs):
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/name),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
 c=tex('road_damaged_diff_1k.jpg','sRGB');l.new(c.outputs[0],b.inputs['Base Color']);nm=tex('road_damaged_nor_gl_1k.jpg'if full else'TEX_Fenbridge_ResidualNormalGL.png','Non-Color');x=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],x.inputs['Color']);l.new(x.outputs[0],b.inputs['Normal']);orm=tex('road_damaged_arm_1k.jpg','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);return m
m=pbr();flatmat=pbr(True);clay,_=material('Neutral actual map-free relief',(.4,.4,.4),.82);side,_=material('Diagnostic receiver only',(.16,.16,.16),.9);bg,_=material('Outside test pad only',(.14,.14,.14),.93)
surfaces=[]
for f in sorted(P.glob('*Near.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];bpy.context.view_layer.update();b=[o.matrix_world@Vector(c)for c in o.bound_box];span=[max(v[i]for v in b)-min(v[i]for v in b)for i in range(3)];assert span[0]>1.099 and span[1]>1.099 and span[2]<.025,(o.name,span)
 o.data.materials.clear();o.data.materials.append(m);surfaces.append(o)
 for sx,sy in [(2.2,0),(0,-2.2),(2.2,-2.2)]:
  c=o.copy();c.data=o.data;c.location=o.location+Vector((sx,sy,0));s.collection.objects.link(c);surfaces.append(c)
def cube(n,loc,dim,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
carrier=cube('Diagnostic support below all relief only',(2.2,-2.2,-.071),(4.4,4.4,.12),side);ground=cube('Neutral external test stage',(2.2,-2.2,-.165),(8.,8.,.05),bg);flat=cube('True plane map-free negative, exact source pad dimensions',(2.2,-2.2,-.0125),(4.4,4.4,.025),clay);flat.hide_render=True
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=.30,location=(1.7,-1.1,.30));sphere=bpy.context.object;sphere.data.materials.append(flatmat);sphere.name='Source material sphere, original full normal in flat fallback';sphere.hide_render=True
for p in sphere.data.polygons:p.use_smooth=True
s.world=bpy.data.worlds.new('Neutral outdoor sky fill');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.83,.87,.95,1);ambient.inputs['Strength'].default_value=.38
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Actual 15 degree shallow raking sun',type='SUN');sd.energy=3.5;sd.color=(1,.96,.89);sd.angle=.028;sun=bpy.data.objects.new('Actual low sun',sd);s.collection.objects.link(sun);sun.location=(-3.2,-2.4,1.4);aim(sun,(2.2,-2.2,0))
ca=bpy.data.cameras.new('Registered actual source views');ca.clip_start=.015;cam=bpy.data.objects.new('Actual source camera',ca);s.collection.objects.link(cam);s.camera=cam
# Actual scar cluster near source col=~0.7 m, depth=~1.75 m. Match close clay + flat exactly.
spec=[
 ('01-actual-player-eye',(2.45,-.2,1.65),(1.9,-2.5,0),35,(760,530),'pbr','sun'),
 ('02-actual-close-scar',(.44,-1.1,.24),(.75,-1.64,0),43,(760,530),'pbr','sun'),
 ('03-matched-real-clay-no-maps',(.44,-1.1,.24),(.75,-1.64,0),43,(760,530),'gray','sun'),
 ('04-matched-flat-negative',(.44,-1.1,.24),(.75,-1.64,0),43,(760,530),'flat','sun'),
 ('05-actual-2x2-repeated-overcast',(2.2,-2.2,6.0),(2.2,-2.2,0),39,(720,650),'pbr','overcast'),
 ('06-material-sphere',(1.28,-.42,.64),(1.7,-1.10,.30),52,(460,460),'sphere','overcast')]
rows=[]
for name,loc,target,lens,pix,style,light in spec:
 for o in surfaces:o.hide_render=style in ('flat','sphere');o.data.materials[0]=clay if style=='gray'else m
 flat.hide_render=style!='flat';sphere.hide_render=style!='sphere';carrier.hide_render=style=='sphere'
 if light=='overcast':sd.energy=.25;sd.angle=.35;ambient.inputs['Strength'].default_value=.85
 else:sd.energy=3.5;sd.angle=.028;ambient.inputs['Strength'].default_value=.38
 cam.location=loc;aim(cam,target);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=89;s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=O/(name+'.jpg');rows.append({'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'camera_m':loc,'target_m':target,'lens_mm':lens,'pixels':pix,'style':style,'lighting':light})
 (r/'evidence/actual-registered-asphalt-render.json').write_text(json.dumps({'renderer':'Actual Cycles CPU source 112 samples, no denoiser installed. Native mesh source OBJ imported and world span checked. No Godot GPU claim.','diagnostic_support':'Four exact 2.2m registered source periods on diagnostic 4.4m stage, repetition intentional. Gray/flat pair same camera and sunlight, both map-free. Source sphere uses flat fallback original tangent (not proof of relief). Source PBR maps unchanged; AO connected in Godot native material, CPU direct geometric shadows/indirect transport, no arbitrary albedo AO multiplication.','views':rows},indent=2)+'\n')
