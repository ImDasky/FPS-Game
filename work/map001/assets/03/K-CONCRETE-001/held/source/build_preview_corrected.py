from pathlib import Path
import bpy, math, json, numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[1]; out=root/'native-preview-corrected'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=3;sc.cycles.seed=17
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=768;sc.render.resolution_y=576;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Controlled studio');world.use_nodes=True;sc.world=world
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.18,0.18,0.18,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.28
def plain(name,color=(.48,.48,.48,1),r=.72):
 m=bpy.data.materials.new(name);m.diffuse_color=color;m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=color;bs.inputs['Roughness'].default_value=r;return m
mat=plain('MAT_URB_Concrete_BoardForm_001');n=mat.node_tree.nodes;links=mat.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0;bs.inputs['IOR'].default_value=1.48
for role,target,space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 t=n.new('ShaderNodeTexImage');t.name=role;t.image=bpy.data.images.load(str(root/'production'/'textures'/f'TEX_URB_Concrete_BoardForm_001_{role}.png'));t.image.colorspace_settings.name=space;t.extension='REPEAT'
 if role=='NormalGL':
  q=n.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=1;links.new(t.outputs['Color'],q.inputs['Color']);links.new(q.outputs['Normal'],bs.inputs['Normal'])
 else:links.new(t.outputs['Color'],bs.inputs[target])
clay=plain('Neutral clay - maps disabled',(.48,.48,.48,1),.8)
h=np.load(root/'source/height-grid.npy')
def make_wall(name,position,displace=True):
 if displace:
  s=201;vs=[(2*i/200,-.008*(float(h[j,i])-.5),2*j/200) for j in range(s) for i in range(s)]
  faces=[(j*s+i,j*s+i+1,(j+1)*s+i+1,(j+1)*s+i) for j in range(200) for i in range(200)]
 else:vs=[(0,0,0),(2,0,0),(2,0,2),(0,0,2)];faces=[(0,1,2,3)]
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],faces);mesh.update();uv=mesh.uv_layers.new(name='2m tile')
 for loop in mesh.loops:
  co=mesh.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(co.x/2,co.z/2)
 for poly in mesh.polygons:poly.use_smooth=displace
 obj=bpy.data.objects.new(name,mesh);sc.collection.objects.link(obj);obj.location=position;obj.data.materials.append(mat)
 return obj
wallA=make_wall('physical specimen 2m A',(0,0,0))
wallB=bpy.data.objects.new('linked exact repeat B',wallA.data);sc.collection.objects.link(wallB);wallB.location=(2,0,0)
flat=make_wall('flat no-relief control',(0,0,0),False)
flatB=bpy.data.objects.new('flat periodic repeat B',flat.data);sc.collection.objects.link(flatB);flatB.location=(2,0,0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.65,location=(1,0,1.0))
sphere=bpy.context.object;sphere.name='PBR sphere response'
sphere.data.materials.append(mat)
for p in sphere.data.polygons:p.use_smooth=True
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.02))
floor=bpy.context.object;floor.name='Neutral floor';floor.data.materials.append(plain('Neutral floor',(.16,.16,.16,1),.85))
def area(name,pos,target,power,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=area('Key',(1,-3.5,3.7),(1,0,1.2),750,3)
fill=area('Fill',(3.2,-2.5,2.7),(1,0,1.2),300,3)
camd=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.clip_start=.02;camd.clip_end=100
def look(pos,target,lens):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens
def show(names):
 for o in (wallA,wallB,flat,flatB,sphere):o.hide_render=o.name not in names
def render(name,pos,target,lens,visible,keys=(750,300),strength=.28,surf=mat,rake=False):
 show(visible);wallA.data.materials[0]=surf;flat.data.materials[0]=surf;sphere.data.materials[0]=surf
 key.data.energy=keys[0];fill.data.energy=keys[1];world.node_tree.nodes['Background'].inputs['Strength'].default_value=strength
 key.location=(-2.3,-.36,2.65) if rake else (1,-3.5,3.7);key.data.size=.65 if rake else 3;key.rotation_euler=(Vector((1,0,1.2))-key.location).to_track_quat('-Z','Y').to_euler()
 look(pos,target,lens);sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
 print('READY',name,flush=True)
wa=wallA.name;wb=wallB.name;fl=flat.name;fb=flatB.name;sp=sphere.name
sc.view_settings.exposure=-.5
# Front-on and oblique are actual authored metre tile geometry.
render('01-beauty-tiling',(3.2,-5.4,2.25),(2,0,1.1),40,{fl,fb},(330,120),.23)
render('02-sphere-neutral',(1.5,-2.9,1.6),(1,0,1),46,{sp},(330,120),.23)
render('03-flat-neutral',(1,-3.3,1.25),(1,0,1),54,{fl},(330,120),.23)
render('04-close-bright',(.48,-1.3,1.5),(.9,0,1.4),60,{fl},(700,200),.4)
render('05-close-low',(.48,-1.3,1.5),(.9,0,1.4),60,{fl},(95,20),.08)
# These are the identical camera/light match where texture/normal are fully disabled.
render('06-close-clay-physical',(.42,-.95,1.5),(.9,0,1.4),55,{wa},(225,10),.07,clay,True)
render('07-close-clay-flat-control',(.42,-.95,1.5),(.9,0,1.4),55,{fl},(225,10),.07,clay,True)
show({fl,fb});wallA.data.materials[0]=clay;flat.data.materials[0]=mat;sphere.data.materials[0]=mat
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source'/'K-CONCRETE-001-Editable-Corrected.blend'))
receipt={'renderer':'Blender 4.3.2 Cycles CPU, 96 raw samples, fixed seed','tile_size_metres':[2,2],'surface_geometry':'clay-only 201×201 physical grid per tile, 8 mm authored displacement span, not measured vendor depth; runtime material on plane, no double use of broad normal and displaced grooves','vertex_count':len(wallA.data.vertices),'polygons':len(wallA.data.polygons),'depth_range_m':[float(-.008*(h.max()-.5)),float(-.008*(h.min()-.5))],'mesh_boundary_height_max_m':max(float(np.max(np.abs(h[:,0]-h[:,-1]))),float(np.max(np.abs(h[0]-h[-1]))))*.008,'screenshots':[p.name for p in sorted(out.glob('*.png'))]}
(root/'evidence'/'blender-corrected-proof.json').write_text(json.dumps(receipt,indent=2));print(receipt,flush=True)
