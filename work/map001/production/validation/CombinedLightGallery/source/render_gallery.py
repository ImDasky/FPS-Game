"""Actual pinned OBJ gallery visual companion. Loads exact native material assignments
from the project's TSCNs; Blender lights are staging proxies only, not Godot pixels."""
import bpy,math,os,json,re
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;world=bpy.data.worlds.new('Shared inspection ambient');scene.world=world
world.use_nodes=True;bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.76,.80,.86,1);bg.inputs[1].default_value=.21
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=96;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.023
scene.cycles.max_bounces=5;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
def place(v):return Vector((v[0],-v[2],v[1]))
def summ(a,b):return tuple(x+y for x,y in zip(a,b))
def aim(obj,goal):obj.rotation_euler=(place(goal)-obj.location).to_track_quat('-Z','Y').to_euler()
def srgb(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def material(n,c,r,m=0,e=None):
    mat=bpy.data.materials.new(n);mat.use_nodes=True;principled=mat.node_tree.nodes.get('Principled BSDF')
    principled.inputs['Base Color'].default_value=(*c,1)
    principled.inputs['Roughness'].default_value=r;principled.inputs['Metallic'].default_value=m
    if e:
        principled.inputs['Emission Color'].default_value=(*e,1)
        principled.inputs['Emission Strength'].default_value=1
    return mat
neutral=material('Fixed plain receiving plane',(.36,.35,.329),.84)
def cube(n,pos,dim):
    bpy.ops.mesh.primitive_cube_add(size=1,location=place(pos));o=bpy.context.object;o.name=n;o.scale=(dim[0],dim[2],dim[1]);o.data.materials.append(neutral);return o
def fields(block):
    return {k:v for k,v in [line.strip().split(' = ',1) for line in block.splitlines() if ' = ' in line]}
def col(s):
    a=[float(x) for x in re.search(r'Color\(([^)]+)',s).group(1).split(',')];return tuple(srgb(x) for x in a[:3])
def parse_scene(p,aid,location):
    t=p.read_text();refs={}
    for filepath,k in re.findall(r'\[ext_resource type="ArrayMesh" path="([^"]+)" id="([^"]+)"\]',t):refs[k]=filepath
    mats={}
    for a,block in re.findall(r'\[sub_resource type="StandardMaterial3D" id="([^"]+)"\]([^\[]+)',t):
        v=fields(block);mats[a]=material(aid+'|'+v.get('resource_name',a),col(v['albedo_color']),float(v.get('roughness','1')),float(v.get('metallic','0')),col(v['emission']) if 'emission' in v else None)
    objs=[]
    for name,block in re.findall(r'\[node name="([^"]+)" type="MeshInstance3D" parent="\."\]([^\[]+)',t):
        v=fields(block);rid=re.search(r'ExtResource\("([^"]+)',v['mesh']).group(1);mid=re.search(r'SubResource\("([^"]+)',v['material_override']).group(1)
        bpy.ops.wm.obj_import(filepath=str(p.parent/refs[rid]),forward_axis='NEGATIVE_Z',up_axis='Y')
        obj=bpy.context.selected_objects[0];obj.name=aid+'|'+name
        obj.location+=place(location);obj.data.materials.clear();obj.data.materials.append(mats[mid]);objs.append(obj)
    return objs
def proxy(n,point,direction,power,col,angle):
    l=bpy.data.lights.new(n,'SPOT');o=bpy.data.objects.new(n,l);scene.collection.objects.link(o);o.location=place(point)
    aim(o,summ(point,direction))
    l.energy=power;l.color=col;l.spot_size=math.radians(angle*2);l.spot_blend=.78;l.shadow_soft_size=.025;return o
poses=json.loads((root/'evidence/gallery-poses.json').read_text())
shape={'O-ILIGHT-001':'task_pendant_shape.tscn','O-ILIGHT-002':'service_bulkhead_shape.tscn','O-ILIGHT-003':'tile_louver_shape.tscn','O-ELIGHT-003':'storefront_shield_shape.tscn'}
proxy_params=[
 [((-.232,-.293,0),(0,-1,.2493),15,(1,.928,.834),46),((.232,-.293,0),(0,-1,.2493),15,(1,.928,.834),46)],
 [((0,-.037,.120),(0,-.8,.6),18,(.975,.951,.893),49)],
 [((0,-.062,0),(0,-1,0),72,(.971,.963,.901),64)],
 [((0,-.115,.421),(0,-1,.1908),66,(1,.939,.824),42)]
]
alllights=[];nparts=0
for i,c in enumerate(poses):
    origin=c['pos'];mount=summ(origin,c['mount']);aid=c['aid']
    shape_path=root/'host'/'library'/aid/shape[aid]
    actual=parse_scene(shape_path,aid,mount);nparts+=len(actual)
    cube(aid+' floor',summ(origin,(0,.05 if i==1 else (0 if i==3 else -.05),1.0)),(4.8,.10,4.8))
    cube(aid+' receiver wall',summ(origin,(0,1.9 if i==3 else 1.35,c['wall_z'])),(4.8,3.8 if i==3 else 2.7,.1))
    if c['ceil']:cube(aid+' ceiling seat',summ(origin,(0,2.75,.8)),(4.8,.1,4.8))
    if c.get('top'):cube(aid+' counter',summ(origin,(0,.8275,.29)),(1.85,.065,.92))
    for point,di,power,colour,ang in proxy_params[i]:
        alllights.append(proxy(aid+' staged proxy',summ(mount,point),di,power,colour,ang))
assert nparts==36 and len(alllights)==5
cd=bpy.data.cameras.new('Gallery inspection');cam=bpy.data.objects.new('Gallery inspection',cd);scene.collection.objects.link(cam);scene.camera=cam
scene.render.resolution_x=540;scene.render.resolution_y=378
for i,c in enumerate(poses):
    point=summ(c['pos'],c['camera']);cam.location=place(point)
    # Actual native camera pose equivalent direction from the stored eye Euler, via
    # yaw/pitch conversion; Blender optics chosen for matching visible field scope.
    yaw=c['rot'][1];pitch=c['rot'][0]
    aim(cam,summ(point,(-math.sin(yaw)*math.cos(pitch),math.sin(pitch),-math.cos(yaw)*math.cos(pitch))))
    cam.data.lens=22 if i==0 else 17
    cam.data.clip_start=.02
    for label,on in [('on',True),('off',False)]:
        for lamp in alllights:lamp.hide_render=not on
        scene.render.filepath=str(root/'previews'/f'{i+1:02d}-{c["aid"]}-{label}.png');bpy.ops.render.render(write_still=True)
print('Done actual 36 source mesh parts, 4 fixed gallery cell cameras, 5 Blender-only proxy spots. No native graphical claims.')
