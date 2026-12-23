"""Actual Blender visual of exact original G160 metal and newly modeled detached host."""
from pathlib import Path
import bpy,math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];bpy.ops.wm.open_mainfile(filepath=str(root/'source/D-GRATE-001-Editable-Host-and-Original-Metal.blend'));sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.seed=31;sc.cycles.max_bounces=3;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX'
art=[o for o in sc.objects if o.type=='MESH'];host=next(o for o in art if 'New 0.300' in o.name);body=next(o for o in art if 'Dual bank' in o.name);ring=next(o for o in art if 'ring' in o.name.lower());orig={o.name:list(o.data.materials) for o in art}
def mat(name,c,r):m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;return m
clay=mat('neutral no maps',(.44,.44,.44,1),.83);back=mat('Diagnostic stage beneath receiver',(.18,.19,.21,1),.84)
bpy.ops.mesh.primitive_plane_add(size=20,location=(.15,2,-.158));floor=bpy.context.object;floor.data.materials.append(back)
world=bpy.data.worlds.new('neutral environmental fill');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Strength'].default_value=.22;sc.world=world
bd=bpy.data.lights.new('directional inspection','SUN');bd.energy=2.3;bd.angle=math.radians(4);sun=bpy.data.objects.new('directional inspection',bd);sc.collection.objects.link(sun)
cd=bpy.data.cameras.new('review camera');cam=bpy.data.objects.new('review camera',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.clip_start=.01
orig_body=body.location.copy()
def shot(name,loc,target,lens,gray=False,alt=24,az=155,raised=False):
 body.location=orig_body+Vector((0,0,.026 if raised else 0))
 for o in art:
  for i,v in enumerate(orig[o.name]):o.data.materials[i]=clay if gray else v
 direction=Vector((math.cos(math.radians(alt))*math.cos(math.radians(az)),math.cos(math.radians(alt))*math.sin(math.radians(az)),math.sin(math.radians(alt))))
 sun.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler();cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens
 sc.render.filepath=str(root/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
bpy.ops.mesh.primitive_cube_add(size=1,location=(-.13,1.80,-.058));marker=bpy.context.object;marker.name='0.20 metre diagnostic scale marker';marker.dimensions=(.022,.022,.20);marker.data.materials.append(back)
shot('07-scale-20cm',(-.60,1.13,.68),(.15,1.92,-.05),44)
marker.hide_render=True
wire=mat('Topology shaded edges',(.019,.02,.025,1),.85)
for o in art:
 o.data.materials.append(wire);tri=o.modifiers.new('Review triangle edge mesh','TRIANGULATE');w=o.modifiers.new('Bounded exact wire','WIREFRAME');w.thickness=.00040;w.use_even_offset=False;w.use_replace=False;w.material_offset=len(orig[o.name])
shot('08-topology',(.50,1.35,.60),(.15,2,-.01),48,gray=True)
(root/'evidence/scale-topology-proof.json').write_text(json.dumps({'source':'exact existing metal GLB and new separate authored host; diagnostic ground only','renderer':'Blender CPU Cycles raw96','scope':'visual-only; no production shader, navigation, gameplay or load assurance','images':sorted(p.name for p in (root/'previews').glob('*.png'))},indent=2))
