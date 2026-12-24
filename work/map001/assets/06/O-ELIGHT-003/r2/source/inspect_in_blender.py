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
setup=runpy.run_path(str(root/'source/build_storefront_shield.py'),run_name='storefront_source')
auth_mats=[mesh_mat(label,rgb,rough,met) for label,rgb,met,rough in setup['mats']]
for label,part in setup['parts'].items():
    bpy.ops.wm.obj_import(filepath=str(root/'production'/'meshes'/(label.lower()+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
    ob=bpy.context.selected_objects[0];ob.data.materials.clear();ob.data.materials.append(auth_mats[part[0]])
    ob.location.z+=3
    if label.startswith('07_'):
        n=auth_mats[part[0]].node_tree.nodes.get('Principled BSDF')
        n.inputs['Emission Color'].default_value=(.40,.35,.27,1);n.inputs['Emission Strength'].default_value=1.0
fixture=[o for o in scene.objects if o.type=='MESH'];assert len(fixture)==8
cd=bpy.data.cameras.new('Inspection camera');cam=bpy.data.objects.new('Inspection camera',cd);scene.collection.objects.link(cam);scene.camera=cam
wallmat=mesh_mat('Neutral facade plane',(.46,.447,.408),.86)
deckmat=mesh_mat('Neutral sidewalk plane',(.31,.32,.31),.87)
wall=cube('Wall plane',(0,1.9,-.05),(4.8,3.8,.10),wallmat)
deck=cube('Sidewalk receiver',(0,-.03,1.75),(4.5,.16,3.5),deckmat)
key=lamp('Neutral exterior inspection key','AREA',(-.63,3.0,1.2),(0,3,.24),32,(1,.955,.9),.70)
fill=lamp('Grazing inspection fill','AREA',(.55,2.63,.32),(0,3,.27),12,(.83,.90,1),.28)
camera((.67,2.72,1.16),(0,3.01,.277),47,820,570)
if os.environ.get('ALTERNATE_ONLY')!='1':
    render('R2-01-beauty-Blender.png')
camera((.80,2.69,.79),(.0,3.01,.268),39,760,500)
render('R2-02-underside-Blender.png')
if os.environ.get('ALTERNATE_ONLY')=='1':
    raise SystemExit(0)
key.hide_render=True;fill.hide_render=True
bg.inputs[1].default_value=.20
wash=lamp('Blender-only proxy of native sidewalk spot','SPOT',(0,2.885,.421),(0,1.885,.612),66,(1,.939,.824),0)
wash.data.spot_size=math.radians(84)
camera((1.32,1.55,4.35),(0,1.5,.55),17,672,480)
render('R2-03-receiver-on-Blender.png')
wash.hide_render=True
render('R2-04-receiver-off-Blender.png')
print('Actual original delivered OBJ geometry rendered in Blender. Native pixel/GPU approval remains unverified.')
