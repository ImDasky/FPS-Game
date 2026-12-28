import bpy
from pathlib import Path
import tempfile
out=Path(tempfile.mkdtemp(prefix="overcourt-cpu-axis-"))
from mathutils import Vector
s=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s.world.use_nodes=True;nt=s.world.node_tree;n=nt.nodes.new('ShaderNodeTexCoord');z=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(n.outputs['Normal'],z.inputs[0]);n=nt.nodes.new('ShaderNodeMath');n.operation='MULTIPLY_ADD';nt.links.new(z.outputs['Z'],n.inputs[0]);n.inputs[1].default_value=.5;n.inputs[2].default_value=.5;nt.links.new(n.outputs[0],nt.nodes['Background'].inputs['Color']);nt.nodes['Background'].inputs['Strength'].default_value=1
c=bpy.data.cameras.new('probe');o=bpy.data.objects.new('probe',c);s.collection.objects.link(o);s.camera=o;c.lens=100
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=4;s.cycles.use_denoising=False;s.render.resolution_x=5;s.render.resolution_y=5;s.render.resolution_percentage=100;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32';s.render.threads_mode='FIXED';s.render.threads=1
for i,v in enumerate([(0,0,1),(0,0,-1),(1,0,0)]):
 o.rotation_euler=Vector(v).to_track_quat('-Z','Y').to_euler();f=str(out/('overcourt-sky-orient'+str(i)+'.exr'));s.render.filepath=f;bpy.ops.render.render(write_still=True);im=bpy.data.images.load(f);print('SKY_NORMAL_ORIENTATION',v,[im.pixels[48],im.pixels[49],im.pixels[50]])
