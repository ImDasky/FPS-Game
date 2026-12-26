"""Actual matched T0 source Cycles verification of exact Godot GLB, no image synthesis."""
import bpy,sys,math,os,json,hashlib,time
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
O=root/'render';O.mkdir(exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
g=root/'receiver/A10/art/kit/industrial_storage_bay_a10/IndustrialStorageBayA10.glb'
assert hashlib.sha256(g.read_bytes()).hexdigest()=='7424a3b5078f6abfef4011405ecf16879aa1d858114335564b5481e98c350146'
bpy.ops.import_scene.gltf(filepath=str(g),merge_vertices=False)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert len(meshes)==2
def GD(t):return (t[0],-t[2],t[1])
# Evaluate true imported transform before detaching source hierarchy.
from mathutils import Matrix
for ob in meshes:
 m=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=m
 ob.location.x-=.648
 oo=ob.copy();oo.data=ob.data;bpy.context.collection.objects.link(oo);oo.location.x+=1.296
# Native room body sizes and positions repeated explicitly and later cross-checked.
def mat(name,c,rough,metal=0.):
 m=bpy.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
floor_m=mat('Cool ground | support only',(.23,.25,.24),.82)
paint=mat('Quiet wall, neutral key | support only',(.47,.49,.43),.7)
plinth=mat('Ground return | support only',(.23,.24,.23),.81)
clay=mat('Neutral clay | physical form check',(.47,.47,.47),.57)
wire=mat('Topology | dark support',(.045,.06,.06),.77)
def rect(name,size,pos,matl):
 bpy.ops.mesh.primitive_cube_add(size=1,location=GD(pos));ob=bpy.context.object;ob.name=name
 ob.dimensions=(size[0],size[2],size[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);ob.data.materials.append(matl);return ob
rect('Floor',(5.8,.12,3.3),(0,-.06,.05),floor_m)
rect('Rear wall',(5.8,2.35,.12),(0,1.175,-.72),paint)
rect('Rear upstand',(5.8,.145,.053),(0,.0725,-.635),plinth)
rect('Aisle return',(2.95,1.95,.12),(0,.975,1.069),paint)
scene=bpy.context.scene
world=bpy.data.worlds.new('Neutral cool overcast');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.53,.62,.7,1);world.node_tree.nodes['Background'].inputs[1].default_value=.28
def area(name,point,target,power,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=GD(point);o.rotation_euler=(Vector(GD(target))-o.location).to_track_quat('-Z','Y').to_euler();return o
area('Aperture from bay entrance',(-2.65,3.05,2.1),(-.5,1,0),305,1.65,(1,.90,.77))
area('Faint skylight at far end',(2.25,3.20,.28),(.75,1.15,0),170,1.25,(.77,.88,1))
area('High subtle ambient fill',(-.30,3.6,-.05),(.2,.5,.1),110,1.45,(.91,.94,1))
camdata=bpy.data.cameras.new('1.55m witness');camdata.clip_start=.025
cam=bpy.data.objects.new('Eye',camdata);bpy.context.collection.objects.link(cam);scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=192;scene.cycles.use_denoising=False;scene.cycles.seed=43
scene.render.threads_mode='FIXED';scene.render.threads=2
scene.render.resolution_x=820;scene.render.resolution_y=600;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.film_transparent=False
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
figures=[
 ('A-fitting-eye',(-2.22,1.55,.666),(-.21,1.01,-.015),26,False),
 ('B-opposite-entry',(2.35,1.55,.66),(.33,1.01,-.025),28,False),
 ('C-ledge-rake',(-1.19,1.03,.615),(-.84,.92,.02),44,False),
 ('D-clay-seat',(-1.19,1.03,.615),(-.84,.92,.02),44,True),
 ('E-neutral-scale',(-2.5,1.55,.74),(-.12,.93,-.03),26,True)
]
# Coverage images not game/GPU captures. Inspect actual transmitted skin/roughness in B/C.
notes=[]
for name,eye,target,mm,isclay in figures:
 cam.location=GD(eye);camdata.lens=mm;cam.rotation_euler=(Vector(GD(target))-cam.location).to_track_quat('-Z','Y').to_euler()
 bpy.context.view_layer.material_override=clay if isclay else None
 scene.render.filepath=str(O/(name+'.png'))
 if not Path(scene.render.filepath).exists():
  t=time.time();bpy.ops.render.render(write_still=True);elapsed=time.time()-t
 else:elapsed=None
 notes.append({'name':name,'eye_godot_m':eye,'target_godot_m':target,'lens_mm':mm,'clay':isclay,'elapsed':elapsed,'sha256':hashlib.sha256(Path(scene.render.filepath).read_bytes()).hexdigest()})
 (O/'render-evidence.json').write_text(json.dumps({'scope':'Exact recovered GLB plus four new paired-room fixture shapes, imported into Blender Cycles CPU. Not Godot graphics or GPU testing.','sha256_glb':hashlib.sha256(g.read_bytes()).hexdigest(),'views':notes},indent=2))
