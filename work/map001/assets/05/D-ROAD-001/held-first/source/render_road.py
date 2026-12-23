from pathlib import Path
import bpy,json,math
from mathutils import Vector
root=Path(__file__).resolve().parents[1];out=root/'previews';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'source'/'D-ROAD-001-Editable.blend'))
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=128;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;sc.cycles.seed=35
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.25
world=bpy.data.worlds.new('Neutral outdoor');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.48,.52,.57,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.3;sc.world=world
near=bpy.data.objects['Road_Near'];far=bpy.data.objects['Road_Far'];coupon=bpy.data.objects['Road height coupon 1.33mm pitch']
mat=near.data.materials[0];wrong=mat.copy();wrong.name='NEGATIVE local-reset same source'
nodes=wrong.node_tree.nodes;links=wrong.node_tree.links
uv=nodes.new('ShaderNodeTexCoord')
# Use authored local metric UV; second bay is deliberately restarted at phase 0 instead of .6 after 4m.
for t in [n for n in nodes if n.bl_idname=='ShaderNodeTexImage']:
 for link in list(t.inputs['Vector'].links):links.remove(link)
 links.new(uv.outputs['UV'],t.inputs['Vector'])
b=bpy.data.objects.new('Road_B_exact',near.data.copy());sc.collection.objects.link(b);b.location=(0,4,0)
bfar=bpy.data.objects.new('Road_B_far_exact',far.data.copy());sc.collection.objects.link(bfar);bfar.location=(0,4,0)
for o in (far,bfar,coupon):o.hide_render=True
clay=bpy.data.materials.new('Neutral gray no maps');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.42,.42,1);clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
bpy.ops.mesh.primitive_plane_add(size=.4,location=(.8,.8,0));couponflat=bpy.context.object;couponflat.name='Coupon flat negative';couponflat.data.materials.append(clay);couponflat.hide_render=True
camd=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.clip_start=.015
sun_data=bpy.data.lights.new('Directional sun','SUN');sun_data.energy=2.4;sun_data.angle=math.radians(4);sun=bpy.data.objects.new('Directional sun',sun_data);sc.collection.objects.link(sun)
def sun_angle(alt,az):
 v=Vector((math.cos(math.radians(alt))*math.cos(math.radians(az)),math.cos(math.radians(alt))*math.sin(math.radians(az)),math.sin(math.radians(alt))))
 sun.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
def shot(name,loc,target,lens,show,alt=24,az=30,negative=False,gap=False,amb=.3):
 for o in (near,far,b,bfar,coupon,couponflat):o.hide_render=o not in show
 b.data.materials[0]=wrong if negative else mat;b.location=(0,4.02 if gap else 4,0)
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens
 sun_angle(alt,az);world.node_tree.nodes['Background'].inputs['Strength'].default_value=amb
 sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
shot('01-assembled-world-eye',(4.0,1.1,1.55),(4,4.4,0),42,[near,b])
shot('02-assembled-world-grazing',(2.2,3.05,.22),(3.9,4.05,0),55,[near,b],alt=13,az=90)
shot('03-local-uv-reset-negative',(2.2,3.05,.22),(3.9,4.05,0),55,[near,b],alt=13,az=90,negative=True)
shot('04-20mm-gap-negative',(2.2,3.05,.22),(3.9,4.05,0),55,[near,b],alt=13,az=90,gap=True)
shot('05-mixed-lod-eye',(4.0,1.1,1.55),(4,4.4,0),42,[near,bfar])
shot('06-coupon-physical-clay',(.6,.47,.25),(.8,.8,0),58,[coupon],alt=17,az=110,amb=.1)
shot('07-coupon-flat-clay',(.6,.47,.25),(.8,.8,0),58,[couponflat],alt=17,az=110,amb=.1)
# Actual no-texture neutral near module and topology at an overview. Far matching is 20m renderer configuration, not proof of Godot transition.
near.data.materials[0]=clay
shot('08-single-module-neutral',(9,-5,8),(4,2,0),44,[near],alt=35)
wire=bpy.data.materials.new('Dark wire');wire.use_nodes=True;wire.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.015,.015,.02,1)
near.data.materials.append(wire)
tri=near.modifiers.new('actual triangulation','TRIANGULATE')
wf=near.modifiers.new('actual topology','WIREFRAME');wf.thickness=.006;wf.use_replace=False;wf.material_offset=1
shot('09-actual-topology',(9,-5,8),(4,2,0),44,[near],alt=35)
(root/'evidence'/'render-proof.json').write_text(json.dumps({'renderer':'Blender CPU raw128 adaptive','resolution':[960,720],'source':'exact D-ROAD-001-Editable.blend','notes':'world continuous Blender position mapping, physically identical B-only local UV reset/wrong gap control. Not rendered Godot. Coupon actual 1.333mm separately, not shipped as full road microgeometry.','images':sorted(p.name for p in out.glob('*.png'))},indent=2))
