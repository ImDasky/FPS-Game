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
setup=runpy.run_path(str(root/'source/build_bulkhead.py'),run_name='service_bulkhead_source')
auth_mats=[mesh_mat(label,rgb,rough,met) for label,rgb,met,rough in setup['mats']]
for label,part in setup['parts'].items():
    bpy.ops.wm.obj_import(filepath=str(root/'production'/'meshes'/(label.lower()+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
    ob=bpy.context.selected_objects[0]
    ob.data.materials.clear();ob.data.materials.append(auth_mats[part[0]])
    ob.location.z+=2.25
    if label.startswith('05_'):
        auth_mats[part[0]].node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(.31,.30,.25,1)
        auth_mats[part[0]].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=1.0
fixture=[o for o in scene.objects if o.type=='MESH'];assert len(fixture)==7
cd=bpy.data.cameras.new('Inspection camera');cam=bpy.data.objects.new('Inspection camera',cd);scene.collection.objects.link(cam);scene.camera=cam
wallmat=mesh_mat('Neutral service plaster diagnostic',(.38,.386,.369),.84)
deckmat=mesh_mat('Neutral landing diagnostic',(.33,.335,.318),.87)
wall=cube('Wall plane',(0,1.5,-.05),(3.6,3,.10),wallmat)
deck=cube('Landing receiver',(0,.02,1.1),(2.15,.16,2.2),deckmat)
key=lamp('Inspection softbox','AREA',(-.34,2.42,.8),(0,2.25,.06),10,(1,.955,.9),.45)
fill=lamp('Grazing inspection fill','AREA',(.45,2.0,.12),(0,2.25,.06),5,(.84,.90,1),.19)
camera((.43,2.20,.84),(0,2.25,.046),55,760,570)
if os.environ.get('RECEIVER_ONLY')!='1':
    render('R2-01-beauty-Blender.png')
camera((.65,2.29,.37),(.00,2.25,.035),48,720,500)
if os.environ.get('RECEIVER_ONLY')!='1':
    render('R2-02-side-profile-Blender.png')
key.hide_render=True;fill.hide_render=True
bg.inputs[1].default_value=.16
wash=lamp('Blender-only proxy of native landing spot','SPOT',(0,2.213,.120),(0,1.413,.72),18,(.975,.951,.893),0)
wash.data.spot_size=math.radians(98)
camera((1.18,1.55,3.75),(0,1.07,.55),16,672,480)
render('R2-03-receiver-on-Blender.png')
wash.hide_render=True
render('R2-04-receiver-off-Blender.png')
print('Actual delivered OBJ geometry rendered in Blender; spot power/tones are Blender-only, no engine claim.')
