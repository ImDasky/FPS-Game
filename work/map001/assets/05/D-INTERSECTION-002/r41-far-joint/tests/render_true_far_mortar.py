"""Actual Far-only crossing mesh optical test at intended distant view angle; CPU render, no GPU timing or hardware claims."""
import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector
output=Path(sys.argv[-1]);output.parent.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
for o in bpy.data.objects:
 if o.type=='MESH':o.hide_render=o.name.startswith('Near');o.hide_set(o.name.startswith('Near'))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4;s.cycles.max_bounces=4;s.render.resolution_x=900;s.render.resolution_y=590;s.render.resolution_percentage=100;s.render.filepath=str(output);s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Neutral distant-source sky');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.42,.49,.58,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
su=bpy.data.lights.new('Raking same light','SUN');su.energy=2.5;su.angle=math.radians(2.);o=bpy.data.objects.new('Sun',su);s.collection.objects.link(o);o.rotation_euler=Vector((.46,-.86,-.25)).to_track_quat('-Z','Y').to_euler()
ca=bpy.data.cameras.new('Actual far test 24m');c=bpy.data.objects.new('Far camera',ca);s.collection.objects.link(c);s.camera=c;c.location=(0.,-27.,7.0);look=Vector((4.8,-5.1,0.));c.rotation_euler=(look-c.location).to_track_quat('-Z','Y').to_euler();ca.lens=48
bpy.ops.render.render(write_still=True)
output.with_suffix('.camera.json').write_text(json.dumps({'selection':'Far only, exact authored original asset meshes; no substitute representation','distance_to_target_m':(look-c.location).length,'camera':list(c.location),'target':list(look),'focal_mm':48,'renderer':'Blender Cycles CPU, same parameters and actual source: not native GPU performance.'},indent=2)+'\n')
