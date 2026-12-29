"""Actual source gray diagnostic: camera target pinned from independent saved triangle max seam difference station (52.846,9.4,-18.501 mm native; Blender (x,-z,y)). Matched actual seam and exactly same-crush seamless control. No texture, no normal maps."""
from pathlib import Path
from mathutils import Vector
import bpy
p=Path(__file__).resolve().parents[1];bpy.ops.wm.open_mainfile(filepath=str(p/'author/Alderkin_EDITABLE.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=False;s.cycles.seed=43;s.render.resolution_x=820;s.render.resolution_y=570;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('low neutral fill real seam diagnostic');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.83,.85,.87,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.22
m=bpy.data.materials.new('true gray without maps');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.37,.37,.37,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.78
obs={k:bpy.data.objects['Alderkin_'+k] for k in ('Near','Far','SmoothNear','SmoothFar','SeamlessNear')}
for o in obs.values():o.hide_viewport=False;o.data.materials.clear();o.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,-.00003));bpy.context.object.data.materials.append(m)
def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
# Tangential physical raking relative to the measured folded flank.
bpy.ops.object.light_add(type='SUN',location=(.12,-.16,.04));sun=bpy.context.object;sun.data.energy=3.0;sun.data.angle=.045;look(sun,(.052846,.018501,.0094))
bpy.ops.object.camera_add(location=(.12,.047,.034));cam=bpy.context.object;cam.data.lens=88;cam.data.clip_start=.001;look(cam,(.052846,.018501,.011));s.camera=cam
for name,k in [('registered-seam-gray','Near'),('registered-seam-only-negative','SeamlessNear')]:
 for i,o in obs.items():o.hide_render=i!=k
 s.render.filepath=str(p/'proof/visual'/(name+'.jpg'));bpy.ops.render.render(write_still=True)
