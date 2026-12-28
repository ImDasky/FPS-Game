"""Photograph native physical geometry at actual first-person close range. Same oblique lens, sun, world exposure, samples, pure matte clay and zero maps. Only the genuine pierced-shell mesh is switched. Not a Godot framebuffer."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];r=Path(args[0]).resolve();old=Path(args[1]).resolve();A='production/Map001/Props/B-TRASH_CAN_DUMPSTER-002/meshes';bpy.ops.wm.read_factory_settings(use_empty=True)
m=bpy.data.materials.new('One mat for both asset variants, zero image nodes');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.39,.39,.39,1);b.inputs['Roughness'].default_value=.72
def imp(p):
 obs=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y');ob=list(set(bpy.data.objects)-obs);assert len(ob)==1 and ob[0].type=='MESH';o=ob[0];o.data.materials.clear();o.data.materials.append(m);return o
for role in ['stone','zinc','rubber','liner','mark']:imp(r/A/('SM_Fenwick_'+role+'_Near.obj'))
orig=imp(old/A/'SM_Fenwick_enamel_Near.obj');new=imp(r/A/'SM_Fenwick_enamel_Near.obj')
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
s=bpy.context.scene;w=bpy.data.worlds.new('Neutral clay booth');s.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.60,.60,.60,1);bg.inputs[1].default_value=.23
for name,pos,energy,size,tr in [('Shallow horizontal skim',(-.46,-.32,.80),13.5,.31,(0,-.225,.734)),('Soft isolated return',(.51,-.161,1.13),4.7,.45,(.01,-.216,.74))]:
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=pos;aim(o,tr)
c=bpy.data.cameras.new('Exact registered punch corner, mm scale');c.clip_start=.002;c.lens=72;o=bpy.data.objects.new('Witness',c);bpy.context.collection.objects.link(o);o.location=(.038,-.371,.759);aim(o,(.002,-.222,.737));s.camera=o;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=58;s.cycles.adaptive_threshold=.014;s.cycles.use_denoising=False;s.cycles.max_bounces=3;s.render.threads_mode='FIXED';s.render.threads=1;s.view_settings.view_transform='AgX';s.render.resolution_x=470;s.render.resolution_y=298;s.render.resolution_percentage=100;out=r/'previews/actual-punch';out.mkdir(exist_ok=True,parents=True)
for name in ['baseline','corrected']:
 orig.hide_render=name!='baseline';new.hide_render=name!='corrected';s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('TRUE_PUNCH_CLAY',name,flush=True)
