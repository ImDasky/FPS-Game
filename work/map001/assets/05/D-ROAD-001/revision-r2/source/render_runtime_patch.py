from pathlib import Path
import bpy,math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];out=root/'previews';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'source/D-ROAD-001-Editable.blend'))
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=128;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.use_denoising=False;sc.cycles.seed=35;sc.cycles.max_bounces=2;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX'
obj=bpy.data.objects['Road_Near'];obj.hide_render=False
for o in sc.objects:
 if o.type=='MESH' and o!=obj:o.hide_render=True
original=list(obj.data.materials)
clay=bpy.data.materials.new('Gray no maps');clay.use_nodes=True;bs=clay.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.44,.44,.44,1);bs.inputs['Roughness'].default_value=.85
world=bpy.data.worlds.new('Controlled fill');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Strength'].default_value=.12;sc.world=world
sd=bpy.data.lights.new('Actual shallow key','SUN');sd.energy=2.1;sd.angle=math.radians(2);sun=bpy.data.objects.new('Actual shallow key',sd);sc.collection.objects.link(sun)
camd=bpy.data.cameras.new('Matched camera');cam=bpy.data.objects.new('Matched camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.clip_start=.01
heights=[v.co.z for v in obj.data.vertices]
def shot(n,pos,target,lens,gray,flat=False,alt=10,az=0):
 for i,m in enumerate(original):obj.data.materials[i]=clay if gray else m
 if flat:
  for v in obj.data.vertices:v.co.z=0
  obj.data.update()
 else:
  for v,z in zip(obj.data.vertices,heights):v.co.z=z
  obj.data.update()
 v=Vector((math.cos(math.radians(alt))*math.cos(math.radians(az)),math.cos(math.radians(alt))*math.sin(math.radians(az)),math.sin(math.radians(alt))));sun.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens
 sc.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True);print('READY',n,flush=True)
shot('01-runtime-real-grazing',(1.51,2.78,.105),(1.7,3.0,0),61,True,False,10)
shot('02-runtime-flat-grazing',(1.51,2.78,.105),(1.7,3.0,0),61,True,True,10)
shot('03-runtime-real-reverse',(1.51,2.78,.105),(1.7,3.0,0),61,True,False,16,180)
shot('04-runtime-flat-reverse',(1.51,2.78,.105),(1.7,3.0,0),61,True,True,16,180)
shot('05-runtime-material-grazing',(1.51,2.78,.105),(1.7,3.0,0),61,False,False,15,30)
shot('06-runtime-eye',(1.4,1.2,1.55),(1.7,3.0,0),48,False,False,23,30)
(root/'evidence/visual-proof.json').write_text(json.dumps({'actual_source':'D-ROAD-001-R2 actual near mesh patch, replacing original runtime triangles','renderer':'Blender Cycles CPU 128 raw','images':sorted(p.name for p in out.glob('*.png')),'scope':'true/flat/opposed actual near mesh, not isolated microcoupon. No Godot shaded pixels.'},indent=2))
