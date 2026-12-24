"""Actual native-authored diagnostic dimensions/materials and the source profile
multiplier in a matched Blender display-exposure stage. Not Godot pixels or
Godot filmic transform; the two renderers are not assumed equivalent."""
import bpy,math,json
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1];d=json.loads((root/'evidence/fixture-geometry.json').read_text())
p=root/'production/ENV_URB_InteriorExposure_001.tres'
profile=float([s.split('=')[1] for s in p.read_text().splitlines() if s.startswith('tonemap_exposure')][0]);assert profile>0
def convert(p):return Vector((p[0],-p[2],p[1]))
def lin(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=112;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.023;s.cycles.max_bounces=4
s.render.resolution_x=900;s.render.resolution_y=600;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
# Room is entirely closed in this diagnostic; lighting comes from two explicit
# broad point sources. Not converting Godot energy into physical watts.
world=bpy.data.worlds.new('Constant receiving world');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.2,.23,.29,1);world.node_tree.nodes['Background'].inputs[1].default_value=.11
ms={}
for n,m in d['materials'].items():
 a=bpy.data.materials.new(n);a.use_nodes=True;b=a.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*[lin(x) for x in m['color']],1);b.inputs['Roughness'].default_value=m['rough'];b.inputs['Metallic'].default_value=m['metal'];ms[n]=a
for n,point,size,mat in d['boxes']:
 bpy.ops.mesh.primitive_cube_add(size=1,location=convert(point));o=bpy.context.object;o.name=n;o.scale=(size[0],size[2],size[1]);o.data.materials.append(ms[mat])
for l in d['lights']:
 data=bpy.data.lights.new(l['name'],'POINT');data.energy=l['proxy_watt'];data.shadow_soft_size=l['proxy_radius'];data.color=tuple(l['color'])
 obj=bpy.data.objects.new(l['name'],data);obj.location=convert(l['point']);s.collection.objects.link(obj)
ca=bpy.data.cameras.new('Eye155');cam=bpy.data.objects.new('Eye155',ca);s.collection.objects.link(cam);s.camera=cam;cam.location=convert(d['camera']['point']);cam.rotation_euler=(convert(d['camera']['look'])-cam.location).to_track_quat('-Z','Y').to_euler()
ca.sensor_fit='VERTICAL';ca.sensor_height=24;ca.lens=12/math.tan(math.radians(52/2));ca.clip_end=90
s.view_settings.exposure=0.0
bpy.ops.render.render()
result=bpy.data.images['Render Result']
for name,mult in [('R1-01-host-default.png',1.0),('R1-02-source-exposure.png',profile),('R1-03-overexposed-negative.png',2.4)]:
 s.view_settings.exposure=math.log2(mult);result.save_render(str(root/'previews'/name),scene=s)
print('Actual authored diagnostic sources; Blender AgX matched exposure multiplier. No Godot-rendered pixels or native brightness claims.')
