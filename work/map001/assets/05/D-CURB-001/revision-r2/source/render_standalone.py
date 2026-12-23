from pathlib import Path
import bpy,math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];out=root/'previews';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'source'/'D-CURB-001-Editable.blend'))
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('neutral exterior bench');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.50,.55,.60,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35;sc.world=world
near=list(bpy.data.collections['LOD0_EDITABLE_NEAR'].objects);far=list(bpy.data.collections['LOD1_EDITABLE_FAR'].objects);orig={o.name:o.data.materials[0] for o in near}
for o in far:o.hide_render=True
def m(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=r;return m
clay=m('Textureless neutral clay',(.44,.44,.44,1),.8);floor=m('Nonasset bench',(.18,.19,.20,1),.83);wire=m('Topology shade',(.018,.018,.02,1),.9)
bpy.ops.mesh.primitive_plane_add(size=20,location=(0,2,-.151));o=bpy.context.object;o.data.materials.append(floor)
bpy.ops.mesh.primitive_cube_add(size=1,location=(-.19,.42,-.05));ruler=bpy.context.object;ruler.dimensions=(.025,.025,.2);ruler.data.materials.append(m('0.2m scale witness',(.28,.31,.35,1),.8));ruler.hide_render=True
sun_data=bpy.data.lights.new('Directional neutral key','SUN');sun_data.energy=2.2;sun_data.angle=.12;sun=bpy.data.objects.new('Directional neutral key',sun_data);sc.collection.objects.link(sun)
camd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.clip_start=.015
def shot(name,pos,target,lens,gray=False,scale=False,az=210,alt=30):
 for o in near:o.data.materials[0]=clay if gray else orig[o.name]
 ruler.hide_render=not scale
 v=Vector((math.cos(math.radians(alt))*math.cos(math.radians(az)),math.cos(math.radians(alt))*math.sin(math.radians(az)),math.sin(math.radians(alt))))
 sun.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens
 sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
shot('01-curb-beauty',(-2.1,-2.4,1.55),(.1,2,.03),42)
shot('02-curb-reverse',(1.5,5.8,1.3),(.1,2,.02),40,az=30)
shot('03-close-real-joint',(-.62,1.47,.32),(.1,2,.08),52,az=150,alt=16)
shot('04-close-clay',(-.62,1.47,.32),(.1,2,.08),52,gray=True,az=150,alt=16)
shot('05-scale-20cm',(-1.0,.6,.6),(.05,.7,-.01),48,scale=True)
for o in near:
 o.data.materials[0]=clay;o.data.materials.append(wire);tri=o.modifiers.new('review tri','TRIANGULATE');wf=o.modifiers.new('actual wire','WIREFRAME');wf.thickness=.0012;wf.use_replace=False;wf.material_offset=1
shot('06-topology',(-1.35,1.3,1.15),(.1,2,.0),42,gray=True)
(root/'evidence'/'standalone-render-proof.json').write_text(json.dumps({'actual_source':'D-CURB-001-Editable.blend R2','renderer':'Blender Cycles CPU96 raw','images':sorted(p.name for p in out.glob('*.png')),'scale_marker_m':.2,'native_graphical_pixels':False},indent=2))
