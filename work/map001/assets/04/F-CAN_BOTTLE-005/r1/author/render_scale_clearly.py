"""Actual source gross scale witness: original true gray shell and separate 10x20mm physically modeled reference blocks in front, no material claim."""
from pathlib import Path
from mathutils import Vector
import bpy
p=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(p/'author/Dunmere_EDITABLE.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.cycles.use_denoising=False;s.render.resolution_x=820;s.render.resolution_y=560;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('neutral studio actual scale');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.82,.84,.87,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.72
def mat(n,c):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.78;return m
gray=mat('actual source clay',(.35,.35,.35));black=mat('reference black',(.022,.022,.022));white=mat('reference white',(.92,.92,.92))
for k in ['Near','Far','SmoothNear','SmoothFar']:
 o=bpy.data.objects['Dunmere_'+k];o.hide_render=k!='Near';o.hide_viewport=False;o.data.materials.clear();o.data.materials.append(gray)
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,-.00003));bpy.context.object.data.materials.append(gray)
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.10+(i+.5)*.02,.09,.002));o=bpy.context.object;o.scale=(.02,.012,.004);o.data.materials.append(white if i%2==0 else black)
def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='SUN',location=(-.55,.47,.27));o=bpy.context.object;o.data.energy=2.1;o.data.angle=.12;look(o,(0,0,.015))
bpy.ops.object.camera_add(location=(.08,.46,.29));o=bpy.context.object;o.data.lens=54;look(o,(0,.035,.015));s.camera=o
s.render.filepath=str(p/'proof/visual/scale-clearly.jpg');bpy.ops.render.render(write_still=True)
