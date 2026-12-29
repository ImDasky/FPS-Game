"""Matched actual R2 standalone material view. Only localized genuine-photo R2.1 revision bound to native-ready material. Inspection plane/sphere not inventory. CPU Cycles."""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
r=Path(sys.argv[-1]).resolve();P=r/'production';O=r/'previews';bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=64;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.009;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX'
m=bpy.data.materials.new('Actual Bramwell R2.1 donor repair PBR');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.8;b.inputs['Metallic'].default_value=0.;b.inputs['Base Color'].default_value=(.3,.3,.3,1);n=m.node_tree.nodes;l=m.node_tree.links
def tex(name,cs):t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/name));t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
l.new(tex('TEX_Bramwell_R21_Albedo.png','sRGB').outputs[0],b.inputs['Base Color']);nm=n.new('ShaderNodeNormalMap');l.new(tex('TEX_Bramwell_R21_NormalGL.png','Non-Color').outputs[0],nm.inputs['Color']);l.new(nm.outputs[0],b.inputs['Normal']);sp=n.new('ShaderNodeSeparateColor');l.new(tex('TEX_Bramwell_R21_ORM.png','Non-Color').outputs[0],sp.inputs[0]);l.new(sp.outputs['Green'],b.inputs['Roughness'])
mesh=bpy.data.meshes.new('Same actual 2x2m tiled R2 inspection plane');mesh.from_pydata([(-.3,.3,0),(-.3,-1.7,0),(1.7,-1.7,0),(1.7,.3,0)],[],[(0,1,2,3)]);mesh.update();uv=mesh.uv_layers.new(name='exact two periods over 2m')
for i,v in enumerate([(0,1),(0,-1),(2,-1),(2,1)]):uv.data[i].uv=v
plane=bpy.data.objects.new('Same standalone tile as R2',mesh);s.collection.objects.link(plane);mesh.materials.append(m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=.36,location=(.7,-.7,.37));sphere=bpy.context.object;sphere.data.materials.append(m)
for p in sphere.data.polygons:p.use_smooth=True
sphere.hide_render=True
s.world=bpy.data.worlds.new('Sky fill');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.69,.75,.85,1);ambient.inputs['Strength'].default_value=.88
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Low-angle sun',type='SUN');sd.color=(1,.93,.82);sd.energy=.3;sd.angle=.3;sun=bpy.data.objects.new('shallow comparison',sd);s.collection.objects.link(sun);sun.location=(-2,1.2,1.04);aim(sun,(.7,-.7,0));ca=bpy.data.cameras.new('Matched R2 camera');ca.clip_start=.025;cam=bpy.data.objects.new('Same camera',ca);s.collection.objects.link(cam);s.camera=cam
rows=[]
for name,loc,target,lens,pix,is_sphere in [
 ('01-actual-two-by-two-tile-indirect',(.5,1.65,1.55),(.75,-.55,0),36,(760,520),False),('02-actual-material-sphere',(.68,.85,.73),(.70,-.70,.37),58,(600,600),True)]:
 plane.hide_render=is_sphere;sphere.hide_render=not is_sphere;cam.location=loc;aim(cam,target);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);p=O/(name+'.png');rows.append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'camera':loc,'target':target,'lens':lens,'pixels':pix})
 (r/'evidence/matched-actual-render-register.json').write_text(json.dumps({'scope':'Same actual R2 material plane/sphere geometry, UV period, camera and sky/sun; changed registered native PBR only. Cycles CPU no GPU screenshots, 64 raw samples.','prior_r2_view':'previews/registered-actual/05-native-material-tile-indirect.png','views':rows},indent=2)+'\n')
