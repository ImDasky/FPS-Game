"""Additional checks in memory only. Track the wet seam, two glass spans and the exit sightline."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
s=bpy.context.scene
s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.resolution_percentage=100;s.cycles.use_denoising=True
def frame(key):
 s.render.filepath=str(P/'plates'/(key+'.png'));bpy.ops.render.render(write_still=True)
s.render.resolution_x=1056;s.render.resolution_y=660;s.cycles.samples=12
s.camera=s.objects['Mill view / fixture']
lens=s.objects['service.Frosted lens']
lamp=lens.data.materials[0];off=lamp.copy();lens.data.materials[0]=off
bs=off.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Strength'].default_value=0
s.objects['Entry.001'].hide_render=True
frame('fixture-off')
lens.data.materials[0]=lamp;s.objects['Entry.001'].hide_render=False
s.render.resolution_x=576;s.render.resolution_y=360;s.cycles.samples=5
cam=s.camera
for i in range(9):
 t=(i-4)/4
 for k,eye,target,f in [
  ('joint',(4820+t*361,-3125+192*t,324),(4800,-3404,-23),44),
  ('glass',(5980+t*1820,-1210,3670),(5980+720*t,1250,4100),39),
  ('exit',(5553,2490+1830*t,1580),(5800,-5400,1370),26)]:
  cam.data.lens=f;cam.location=Vector(eye)*.001;cam.rotation_euler=(Vector(target)*.001-cam.location).to_track_quat('-Z','Y').to_euler()
  frame(k+'-'+str(i))
