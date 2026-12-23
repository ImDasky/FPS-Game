from pathlib import Path
import bpy,math
from mathutils import Vector
root=Path(__file__).resolve().parents[1];bpy.ops.wm.open_mainfile(filepath=str(root/'source'/'D-ROAD-001-Editable.blend'))
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=128;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=1000;sc.render.resolution_y=750;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Neutral daylight');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.6,.62,.65,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.42;sc.world=world
near=bpy.data.objects['Road_Near'];near.hide_render=False
b=bpy.data.objects.new('Linked road segment B',near.data);sc.collection.objects.link(b);b.location=(0,4,0)
for n in ['Road_Far','Road height coupon 1.33mm pitch']:bpy.data.objects[n].hide_render=True
# Neutral receiving studio under the road only; not a shipped sidewalk asset or gameplay map.
bpy.ops.mesh.primitive_plane_add(size=24,location=(4,4,-.05));g=bpy.context.object;g.name='Non-asset receiving scale surface'
m=bpy.data.materials.new('Neutral study ground');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.24,.25,.26,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85;g.data.materials.append(m)
sd=bpy.data.lights.new('Neutral sun','SUN');sd.energy=2.6;sd.angle=.08;sun=bpy.data.objects.new('Neutral sun',sd);sc.collection.objects.link(sun);sun.rotation_euler=Vector((-.6,-.2,-.72)).to_track_quat('-Z','Y').to_euler()
camd=bpy.data.cameras.new('Overview');cam=bpy.data.objects.new('Overview',camd);sc.collection.objects.link(cam);sc.camera=cam;cam.location=(13,-5,7.8);cam.rotation_euler=(Vector((4,4,0))-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=38
sc.render.filepath=str(root/'previews'/'10-assembled-material-overview.png');bpy.ops.render.render(write_still=True)
