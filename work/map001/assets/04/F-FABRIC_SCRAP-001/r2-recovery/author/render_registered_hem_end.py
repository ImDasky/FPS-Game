"""Actual source close grazing view of exposed torn side where continuous underturned hem layers are visible. Matched real gray flat control. True source geometry, not generated imagery."""
from pathlib import Path
from mathutils import Vector
import bpy
p=Path(__file__).resolve().parents[1];bpy.ops.wm.open_mainfile(filepath=str(p/'author/Larkwell_EDITABLE.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=False;s.cycles.seed=43;s.render.resolution_x=820;s.render.resolution_y=570;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('neutral low fill geometry diagnostic');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.80,.83,.88,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.36
m=bpy.data.materials.new('actual gray material no maps');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.37,.37,.37,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.78
obs={k:bpy.data.objects['Larkwell_'+k]for k in ('Near','Far','SmoothNear','SmoothFar')}
for o in obs.values():o.hide_viewport=False;o.data.materials.clear();o.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,-.000025));bpy.context.object.data.materials.append(m)
def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='SUN',location=(-.4,.30,.12));sun=bpy.context.object;sun.data.energy=2.20;sun.data.angle=.055;look(sun,(-.101,.068,.002))
bpy.ops.object.camera_add(location=(-.139,.064,.0064));cam=bpy.context.object;cam.data.lens=87;cam.data.clip_start=.0002;look(cam,(-.102,.0665,.0014));s.camera=cam
for name,k in [('registered-hem-end-gray','Near'),('registered-hem-end-flat-control','SmoothNear')]:
 for i,o in obs.items():o.hide_render=i!=k
 s.render.filepath=str(p/'proof/visual'/(name+'.jpg'));bpy.ops.render.render(write_still=True)
