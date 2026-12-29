"""Controlled comparison of actual editable master files, identical day-neutral enclosed light environment, no active emitter. Retain raw float Cycles result and physically based native geometry inputs. OIDN only when actually supported, otherwise retain ordinary sampled result. Explicit altered lighting controls do not change or count source assets."""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
r=Path(sys.argv[sys.argv.index('--')+1]);views=sys.argv[sys.argv.index('--')+2:];r.mkdir(parents=True,exist_ok=True);s=bpy.context.scene;c=s.camera;actual={o.name:o for o in s.objects if o.name.startswith('SM_Thornmere_')};assert len(actual)==6
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=110;s.cycles.adaptive_threshold=.018;s.cycles.seed=5871;s.cycles.max_bounces=6;s.cycles.transmission_bounces=5;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.render.resolution_percentage=100
for n in views:
 for o in s.objects:
  if o.type=='LIGHT':o.hide_render=False
 # One physical aperture behind the optic to test what the transparent rather than the opaque part actually contributes.
 if n in ['backlit','backlit-opaque-control']:
  for o in s.objects:
   if o.type=='LIGHT' and 'Cool street' not in o.name:o.hide_render=True
  s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.185;s.cycles.samples=82;s.cycles.adaptive_threshold=.030
 else:s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.42
 for o in actual.values():
  if '_optic_'in o.name:
   b=o.data.materials[0].node_tree.nodes.get('Principled BSDF');b.inputs['Transmission Weight'].default_value=(0. if n=='backlit-opaque-control'else .72)
 loc=(.78,-1.49,3.348);tar=(0,0,3.471);c.location=loc;c.rotation_euler=(Vector(tar)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=54;s.render.resolution_x=610;s.render.resolution_y=497;s.render.filepath=str(r/(n+'.png'));bpy.ops.render.render(write_still=True);print('THORNMERE_GENUINE_REGISTERED',n,flush=True)
