from pathlib import Path
import bpy, math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];out=root/'previews';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'source'/'B-BENCH-001-Editable.blend'))
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.01;sc.cycles.max_bounces=4;sc.cycles.seed=29
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.35
world=bpy.data.worlds.new('Neutral Studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Strength'].default_value=.32;sc.world=world
def mat(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;return m
floor_mat=mat('Matte gray studio floor',(.16,.17,.18,1),.85);clay=mat('Gray geometry only',(.45,.45,.45,1),.75)
bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.0008));floor=bpy.context.object;floor.data.materials.append(floor_mat)
def area(name,pos,target,power,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=area('Key',(-1.4,-1.35,2.15),(0,0,.43),165,1.3);fill=area('Fill',(1.7,-.7,1.35),(0,0,.43),80,1.6);rim=area('Rim',(.15,1.4,1.65),(0,0,.47),105,1.2)
camd=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.clip_start=.02
near=list(bpy.data.collections['LOD0_EDITABLE_NEAR'].objects);far=list(bpy.data.collections['LOD1_EDITABLE_FAR'].objects)
for o in far:o.hide_render=True
originals={o.name:o.data.materials[0] for o in near}
def shot(name,pos,target,lens,claymode=False,neutral=False,scale=False,farview=False):
 for ob in near:ob.hide_render=farview;ob.data.materials[0]=clay if claymode else originals[ob.name]
 for ob in far:ob.hide_render=not farview
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens
 key.data.energy=100 if neutral else 165;fill.data.energy=100 if neutral else 80;rim.data.energy=45 if neutral else 105
 if scale: ruler.hide_render=False
 else:ruler.hide_render=True
 sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
# exact .85 m witness marker only; not part of asset.
bpy.ops.mesh.primitive_cube_add(size=1,location=(1.08,0,.425));ruler=bpy.context.object;ruler.name='0.85m scale reference only';ruler.dimensions=(.028,.028,.85);ruler.data.materials.append(mat('Scale reference',(.26,.30,.35,1),.65));ruler.hide_render=True
shot('01-benched-beauty',(2.10,-2.80,1.47),(0,0,.44),45)
shot('02-seat-and-grain-close',(1.10,-1.20,1.0),(.45,0,.46),65)
shot('03-neutral-reverse',(-2.20,2.75,1.30),(0,0,.45),45,neutral=True)
shot('04-clay-matched',(2.10,-2.80,1.47),(0,0,.44),45,claymode=True)
shot('05-underside-support',(.85,-1.03,.35),(.43,-.02,.42),62)
for o in near:
 if o.name.startswith('Seat slat 2'):o.location.z+=.016
shot('06-one-slat-raised-wrong',(.85,-1.03,.35),(.43,-.02,.42),62)
for o in near:
 if o.name.startswith('Seat slat 2'):o.location.z-=.016
shot('07-scale-witness',(2.10,-2.80,1.47),(0,0,.44),45,neutral=True,scale=True)
shot('08-10m-near',(6.25,-7.80,1.55),(0,0,.43),36)
shot('09-10m-far',(6.25,-7.80,1.55),(0,0,.43),36,farview=True)
# Actual topology overlay against same view; generated from actual triangulated visible mesh edges.
wire=mat('Topology dark',(.018,.023,.027,1),.85)
for obj in near:
 obj.hide_render=False
 obj.data.materials[0]=clay
 tri=obj.modifiers.new('Review triangulation','TRIANGULATE')
 wf=obj.modifiers.new('Review wire overlay','WIREFRAME');wf.thickness=.00045;wf.use_replace=False;wf.use_even_offset=False;obj.data.materials.append(wire);wf.material_offset=1
for ob in far:ob.hide_render=True
shot('10-topology',(2.1,-2.8,1.47),(0,0,.44),45,claymode=True,neutral=True)
(root/'evidence'/'render-proof.json').write_text(json.dumps({'renderer':'Blender Cycles CPU 96 adaptive raw, no OIDN','actual_source':'B-BENCH-001-Editable.blend','resolution':[960,720],'plates':sorted(p.name for p in out.glob('*.png')),'clay_texture_normal_disabled':True,'ruler_m':.85,'native_godot_pixels':False},indent=2))
