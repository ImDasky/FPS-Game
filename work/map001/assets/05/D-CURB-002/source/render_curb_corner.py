from pathlib import Path
import bpy,math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];out=root/'previews';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'source'/'D-CURB-002-Editable.blend'))
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('neutral exterior bench');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.50,.55,.60,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35;sc.world=world
near=list(bpy.data.collections['LOD0_EDITABLE_NEAR'].objects);far=list(bpy.data.collections['LOD1_EDITABLE_FAR'].objects);orig={o.name:o.data.materials[0] for o in near}
for o in far:o.hide_render=True
def m(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=r;return m
clay=m('Textureless neutral clay',(.44,.44,.44,1),.8);floor=m('Nonasset bench',(.18,.19,.20,1),.83);wire=m('Topology shade',(.018,.018,.02,1),.9)
bpy.ops.mesh.primitive_plane_add(size=20,location=(1,1,-.151));o=bpy.context.object;o.data.materials.append(floor)
bpy.ops.mesh.primitive_cube_add(size=1,location=(-.19,.42,-.05));ruler=bpy.context.object;ruler.dimensions=(.025,.025,.2);ruler.data.materials.append(m('0.2m scale witness',(.28,.31,.35,1),.8));ruler.hide_render=True
sun_data=bpy.data.lights.new('Directional neutral key','SUN');sun_data.energy=2.2;sun_data.angle=.12;sun=bpy.data.objects.new('Directional neutral key',sun_data);sc.collection.objects.link(sun)
camd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.clip_start=.015
def shot(name,pos,target,lens,gray=False,scale=False,az=210,alt=30):
 for o in near:o.data.materials[0]=clay if gray else orig[o.name]
 ruler.hide_render=not scale
 v=Vector((math.cos(math.radians(alt))*math.cos(math.radians(az)),math.cos(math.radians(alt))*math.sin(math.radians(az)),math.sin(math.radians(alt))))
 sun.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens
 sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)

with bpy.data.libraries.load(str(root.parent/'D-CURB-001-R2/source/D-CURB-001-Editable.blend'),link=False) as (fr,to):
 to.collections=['LOD0_EDITABLE_NEAR']
old_col=to.collections[0];sc.collection.children.link(old_col);witness=[]
for obj in old_col.objects:
 obj.hide_render=True
 for n,(loc,rot) in enumerate([((0,-4,0),0),((2,2,0),-math.pi/2)]):
  clone=obj.copy();clone.data=obj.data;sc.collection.objects.link(clone);clone.location=loc;clone.rotation_euler.z=rot;clone.hide_render=True;witness.append(clone)
shot('01-curve-beauty',(-1.6,-1.0,1.3),(1,1,.02),45)
shot('02-reverse-neutral',(3.0,3.8,1.2),(1,1,.02),47,az=30)
shot('03-real-radial-joint',(-.18,1.63,.35),(.60,1.39,.045),55,az=160,alt=16)
shot('04-real-radial-joint-clay',(-.18,1.63,.35),(.60,1.39,.045),55,gray=True,az=160,alt=16)
for o in near:
 if o.name.startswith('Original curved limestone wedge 1'):o.location.z+=.012
shot('05-lifted-wedge-negative',(-.18,1.63,.35),(.60,1.39,.045),55,gray=True,az=160,alt=16)
for o in near:
 if o.name.startswith('Original curved limestone wedge 1'):o.location.z-=.012
shot('06-scale-20cm',(-.65,.30,.58),(.18,.45,-.01),49,scale=True)
for w in witness:w.hide_render=False
shot('07-exact-straight-mate-assembly',(-3.3,-3.9,2.7),(1,1,.02),34)
for w in witness:w.hide_render=True
for o in near:
 o.data.materials[0]=clay;o.data.materials.append(wire);tri=o.modifiers.new('review tri','TRIANGULATE');wf=o.modifiers.new('actual wire','WIREFRAME');wf.thickness=.0028;wf.use_replace=False;wf.material_offset=1
shot('08-legible-topology',(-1.4,1.15,1.1),(.75,1.0,.02),48,gray=True)
(root/'evidence'/'standalone-render-proof.json').write_text(json.dumps({'source':'D-CURB-002 editable near, original straight visual only as witness','renderer':'actual CPU Cycles96 raw','images':sorted(p.name for p in out.glob('*.png')),'scope':'original game visual-only curved connector, no real construction/collision or native graphics'},indent=2))
