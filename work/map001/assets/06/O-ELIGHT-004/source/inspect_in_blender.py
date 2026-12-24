"""Render ACTUAL exported mesh. Companion staging ONLY (no native Godot pixels).
Use: blender -b --factory-startup -t 2 -P source/inspect_in_blender.py
No external textures or downloaded data. Does not generate audio.
"""
import bpy, math, os, runpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene; world=bpy.data.worlds.new("Neutral inspection dome"); scene.world=world
world.use_nodes=True; bg=world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.73,.78,.82,1);bg.inputs[1].default_value=.4
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=112; scene.cycles.use_denoising=False; scene.cycles.use_adaptive_sampling=True; scene.cycles.adaptive_threshold=.014
scene.cycles.max_bounces=5; scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'; scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
def place_g(v):return Vector((v[0],-v[2],v[1]))
def aim(ob,at):
    ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
def mesh_mat(name,col,rough,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*col,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal;return m
def cube(name,center,size,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=place_g(center));o=bpy.context.object;o.name=name;o.scale=(size[0],size[2],size[1]);o.data.materials.append(m);return o
def lamp(name,typ,pt,at,power,col,size):
    l=bpy.data.lights.new(name,typ);o=bpy.data.objects.new(name,l);scene.collection.objects.link(o);o.location=place_g(pt);aim(o,place_g(at));l.energy=power;l.color=col
    if typ=='AREA':l.shape='DISK'; l.size=size
    if typ=='SPOT':l.spot_size=math.radians(92);l.spot_blend=.68; l.shadow_soft_size=.025
    return o
def camera(pt,at,mm,w,h):
    cam.location=place_g(pt);aim(cam,place_g(at));cam.data.lens=mm;cam.data.clip_start=.01;scene.render.resolution_x=w;scene.render.resolution_y=h
def render(name):
    scene.render.filepath=str(root/'previews'/name);bpy.ops.render.render(write_still=True)
setup=runpy.run_path(str(root/'source/build_courtyard_path.py'),run_name='courtyard_path_source')
auth_mats=[mesh_mat(label,rgb,rough,met) for label,rgb,met,rough in setup['mats']]
for label,part in setup['parts'].items():
 bpy.ops.wm.obj_import(filepath=str(root/'production'/'meshes'/(label.lower()+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
 ob=bpy.context.selected_objects[0];ob.data.materials.clear();ob.data.materials.append(auth_mats[part[0]])
 if label.startswith('07_'):
    n=auth_mats[part[0]].node_tree.nodes.get('Principled BSDF')
    n.inputs['Emission Color'].default_value=(.31,.27,.19,1);n.inputs['Emission Strength'].default_value=1.0
fixture=[o for o in scene.objects if o.type=='MESH'];assert len(fixture)==9
cd=bpy.data.cameras.new('Inspection camera');cam=bpy.data.objects.new('Inspection camera',cd);scene.collection.objects.link(cam);scene.camera=cam
pavemat=mesh_mat('Neutral paving receiver diagnostic',(.34,.35,.34),.87)
floor=cube('Pavement test receiving plane',(0,-.06,.60),(3.5,.12,3.5),pavemat)
key=lamp('Neutral inspection key','AREA',(-.64,.95,.75),(0,.37,0),33,(1,.95,.89),.55)
fill=lamp('Grazing review edge','AREA',(.50,.50,-.43),(0,.42,0),12,(.83,.90,1),.36)
camera((.61,.64,1.24),(0,.35,0),43,760,650)
render('R2-01-beauty-Blender.png')
camera((.38,.41,.74),(0,.615,.03),54,760,500)
render('R2-02-shield-recess-Blender.png')
key.hide_render=True;fill.hide_render=True;bg.inputs[1].default_value=.17
wash=lamp('Blender-only pavement pool proxy','SPOT',(0,.612,.109),(0,.212,.538),5,(1,.909,.77),0)
wash.data.spot_size=math.radians(74);wash.data.spot_blend=.78
camera((.92,1.55,2.0),(0,.41,.35),25,672,480)
render('R2-03-receiver-on-Blender.png')
wash.hide_render=True
render('R2-04-receiver-off-Blender.png')
print('Actual delivered nine source mesh parts and local Blender proxy illumination. No native pixels, map or target performance claim.')
