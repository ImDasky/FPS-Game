"""Actual original authored zinc material renders; controlled all-metal/nonmetal negatives."""
from pathlib import Path
import bpy,math,json
from mathutils import Vector
p=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.use_denoising=False;sc.cycles.seed=40;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX'
mat=bpy.data.materials.new('Original weathered zinc metric PBR');mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n['Principled BSDF'];metal_link=None
for role,target,col in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('Metallic','Metallic','Non-Color'),('NormalGL','Normal','Non-Color')]:
 tex=n.new('ShaderNodeTexImage');tex.name=role;tex.image=bpy.data.images.load(str(p/'maps'/f'TEX_URB_Zinc_Weathered_001_{role}.png'));tex.image.colorspace_settings.name=col;tex.extension='REPEAT'
 if role=='NormalGL':nm=n.new('ShaderNodeNormalMap');l.new(tex.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
 else:l.new(tex.outputs['Color'],bs.inputs[target])
 if role=='Metallic':metal_link=tex
# One metre sheet in XY, UV aligned exactly. 2x2 repeated actual material tiles.
objs=[]
for j in range(2):
 for i in range(2):
  bpy.ops.mesh.primitive_plane_add(size=1,location=(i+.5,j+.5,0));o=bpy.context.object;o.data.materials.append(mat);objs.append(o)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.46,location=(.5,.5,.46));sphere=bpy.context.object;sphere.data.materials.append(mat)
for poly in sphere.data.polygons:poly.use_smooth=True
# Real authored bent edge display witness separate from material tile, no exaggerated micron displacement.
verts=[(x,y,z) for y in [0,.24] for x,z in [(0,0),(.18,0),(.198,.005),(.208,.018),(.210,.035),(.210,.16)]];faces=[(i,i+1,i+7,i+6) for i in range(5)];m=bpy.data.meshes.new('Authored folded visual sheet');m.from_pydata(verts,[],faces);m.update();uv=m.uv_layers.new(name='Metric UV')
for po in m.polygons:
 for li in po.loop_indices:
  co=m.vertices[m.loops[li].vertex_index].co;uv.data[li].uv=(co.x+co.z,co.y)
fold=bpy.data.objects.new('Illustrative folded edge, not a technical sheet design',m);sc.collection.objects.link(fold);m.materials.append(mat);sol=fold.modifiers.new('Visible authored thickness','SOLIDIFY');sol.thickness=.0012;bev=fold.modifiers.new('Small soft edge','BEVEL');bev.width=.0003;bev.segments=2
art=objs+[sphere,fold]
world=bpy.data.worlds.new('Controlled reflection environment');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.58,.64,.7,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.25;sc.world=world
# Broad rectangular area creates real reflected bands, not baked highlights.
def area(name,loc,target,power,sx,sy):d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=sx;d.size_y=sy;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=area('Rectangular reflected key',(-.3,.3,1.9),(.5,.5,0),260,1.5,.34);fill=area('Broad reflected fill',(1.5,1.3,1.5),(.5,.5,0),150,1.2,.9)
cd=bpy.data.cameras.new('Inspection');cam=bpy.data.objects.new('Inspection',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.clip_start=.005
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'source/Zinc_Weathered_001-Editable-Material.blend'))
def shot(name,show,loc,target,lens,metal=None,key_pos=None,key_target=(.5,.5,0),key_power=260):
 for o in art:o.hide_render=o not in show
 if bs.inputs['Metallic'].is_linked:l.remove(bs.inputs['Metallic'].links[0])
 if metal is None:l.new(metal_link.outputs['Color'],bs.inputs['Metallic'])
 else:bs.inputs['Metallic'].default_value=metal
 key.location=key_pos or (-.3,.3,1.9);key.rotation_euler=(Vector(key_target)-key.location).to_track_quat('-Z','Y').to_euler();key.data.energy=key_power
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
 sc.render.filepath=str(p/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
shot('01-sphere-neutral',[sphere],(1.55,-1.25,1.20),(.5,.5,.46),59)
shot('02-four-tile',[*objs],(1.0,-2.1,3.5),(1,1,0),44,key_pos=(.4,1,2.2),key_target=(1,1,0),key_power=460)
shot('03-detail-true-metal-mask',[objs[0]],(.18,.2,.28),(.12,.28,0),65,key_pos=(-.15,.18,.65),key_target=(.12,.28,0),key_power=46)
shot('04-detail-all-metal-negative',[objs[0]],(.18,.2,.28),(.12,.28,0),65,metal=1,key_pos=(-.15,.18,.65),key_target=(.12,.28,0),key_power=46)
shot('05-detail-all-dielectric-negative',[objs[0]],(.18,.2,.28),(.12,.28,0),65,metal=0,key_pos=(-.15,.18,.65),key_target=(.12,.28,0),key_power=46)
shot('06-detail-reverse-reflection',[objs[0]],(.18,.2,.28),(.12,.28,0),65,key_pos=(.35,.38,.65),key_target=(.12,.28,0),key_power=46)
shot('07-folded-edge',[fold],(.44,-.38,.35),(.16,.12,.05),65,key_pos=(-.12,.15,.65),key_target=(.16,.12,.05),key_power=70)
(p/'evidence/render-proof.json').write_text(json.dumps({'source':'actual original authored maps, real 1m UV plane and shader metallic masks; detached folded sheet geometry witness; wrong controls same roughness/base','renderer':'Blender CPU Cycles raw96','scope':'no actual Godot rendered material/real material spec','frames':sorted(f.name for f in (p/'previews').glob('*.png'))},indent=2))
