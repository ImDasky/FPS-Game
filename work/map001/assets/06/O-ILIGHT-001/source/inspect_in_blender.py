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
setup=runpy.run_path(str(root/'source/build_pendant.py'),run_name='pendant_source')
auth_mats=[mesh_mat(label,rgb,rough,met) for label,rgb,met,rough in setup['mats']]
# Canonical source emits explicit editable .obj topology and native StandardMaterial3D.
# Load the same vertices, normals and UVs; the scene generator supplies the identical
# base/roughness/metallic mixture, then Blender's own pipeline provides the display.
for label,part in setup['parts'].items():
    bpy.ops.wm.obj_import(filepath=str(root/'production'/'meshes'/(label.lower()+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
    ob=bpy.context.selected_objects[0]
    ob.data.materials.clear();ob.data.materials.append(auth_mats[part[0]])
    ob.location.z+=2.7
fixture=[o for o in scene.objects if o.type=='MESH'];assert len(fixture)==11
cd=bpy.data.cameras.new('InspectionCamera');cam=bpy.data.objects.new('InspectionCamera',cd);scene.collection.objects.link(cam);scene.camera=cam
for e in bpy.data.materials:
    if e.name.startswith('opal prismatic lens') and e.use_nodes:
        msh=e.node_tree.nodes.get('Principled BSDF')
        if msh:
            msh.inputs['Emission Color'].default_value=(.53,.48,.38,1); msh.inputs['Emission Strength'].default_value=1.8
wallmat=mesh_mat('Control wall',(.40,.41,.39),.84)
deskmat=mesh_mat('Control counter',(.36,.35,.32),.79)
edge=mesh_mat('Control base',(.10,.125,.12),.66)
rear=cube('Controlled matte vertical plane',(0,1.35,-.61),(5,2.7,.1),wallmat)
floor=cube('Controlled matte floor',(0,-.05,.4),(5,.10,5),wallmat)
desk=cube('Control worktop',(0,.8275,.29),(1.85,.065,.92),deskmat)
# Same fixed ceiling underside as the native test, not a hidden mounting packer.
ceiling=cube('Planar ceiling contact receiver',(0,2.75,.40),(5,.10,5),wallmat)
# Dedicated macro shows true physical seat versus the same assembly translated down
# by 5 mm. The lens is kept emissive in the lighting ON/OFF diagnostic by design.
ceiling_key=lamp('Ceiling contact inspection key','AREA',(.55,2.64,.22),(.36,2.699,0),2.0,(.92,.95,1),.12)
floor.hide_render=True;desk.hide_render=True
camera((.393,2.652,.128),(.360,2.685,0),54,720,420)
render('R3-04-ceiling-seated.png')
for ob in fixture:ob.location.z-=.005
render('R3-05-ceiling-float-negative.png')
for ob in fixture:ob.location.z+=.005
ceiling_key.hide_render=True
if os.environ.get('PENDANT_CONTACT_ONLY')=='1':
    raise SystemExit(0)
# First render the mesh at usable review size. No texture or feature is painted into pixels.
floor.hide_render=True;desk.hide_render=True
area1=lamp('Inspection key','AREA',(-.55,2.26,1.50),(0,2.46,0),32,(1,.93,.82),1.06)
area2=lamp('Inspection edge','AREA',(.48,2.62,-.05),(0,2.42,.01),12,(.79,.875,1),.53)
camera((.76,2.13,1.16),(.03,2.52,0),41,880,495)
render('R3-01-mesh-three-quarter.png')
if os.environ.get('PENDANT_HERO_ONLY')=='1':
    raise SystemExit(0)
# Fixed receiving view, fixed colour transform/world/non-practical light. These spot levels
# express Blender-only staging; they are deliberately NOT identified with Godot energy.
area1.hide_render=True;area2.hide_render=True;floor.hide_render=False;desk.hide_render=False
bg.inputs[1].default_value=.16
work_sources=[]
for i,x in enumerate([-.232,.232]):
    p=(x,2.407,0); goal=(x,1.407,math.tan(math.radians(14)))
    work_sources.append(lamp('Blender proxy of native spot '+str(i),'SPOT',p,goal,15,(1,.928,.834),0))
camera((1.46,1.55,2.6),(-.02,1.71,-.06),28,672,480)
render('R3-02-receiver-on-Blender.png')
for light in work_sources:light.hide_render=True
render('R3-03-receiver-off-Blender.png')
print("Renders saved. Renderer=Cycles CPU. Source imports exact production editable OBJ components; matched receiver on/off proxy has no Godot photometric equivalence.")
