"""Blender CPU rendering of ten actual native Godot ArrayMesh panels and the source maps
that independently matched all 42 actual texture readbacks. No claim of Godot-rendered pixels."""
import sys,json,math,hashlib,os
from pathlib import Path
import numpy as np,bpy
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];host=Path(A[0]).resolve();out=Path(A[1]).resolve();out.mkdir(exist_ok=True,parents=True);cap=host/'native-material-panels';w=json.loads((cap/'panels.json').read_text());assert w['native_reopened_mesh_materials']==10
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=56;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.022;s.cycles.seed=20551;s.cycles.max_bounces=4
s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=1536;s.render.resolution_y=660;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Neutral reflectance studio / dark graphic surround');world.use_nodes=True;s.world=world
ns=world.node_tree.nodes;ln=world.node_tree.links
studio=ns.get('Background');studio.inputs[0].default_value=(.62,.64,.69,1);studio.inputs[1].default_value=.47
paper=ns.new('ShaderNodeBackground');paper.inputs[0].default_value=(.035,.044,.056,1);paper.inputs[1].default_value=.75
lp=ns.new('ShaderNodeLightPath');mix=ns.new('ShaderNodeMixShader');ln.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);ln.new(studio.outputs[0],mix.inputs[1]);ln.new(paper.outputs[0],mix.inputs[2]);ln.new(mix.outputs[0],ns.get('World Output').inputs[0])
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,watt,size,sz,target):
 d=bpy.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.size=size;d.size_y=sz;d.energy=watt;obj=bpy.data.objects.new(name,d);s.collection.objects.link(obj);obj.location=loc;aim(obj,target);return obj
key=area('Upper softbox',(-1.75,-2.75,2.8),245.,4.0,1.9,(0,0,0));fill=area('Broad lower fill',(2.05,-3.1,.85),145,2.3,3,(0,0,0));edge=area('Right return white card',(4.1,-.88,.15),185,1,3,(0,0,0));d=bpy.data.lights.new('Directional grazing source','SUN');d.energy=.9;d.angle=math.radians(4);sun=bpy.data.objects.new('Directional grazing source',d);s.collection.objects.link(sun);sun.location=(-.55,-.56,.70);aim(sun,(0,0,0))
def emission(name,col,v):
 m=bpy.data.materials.new(name);m.use_nodes=True;ns=m.node_tree.nodes;ln=m.node_tree.links;sh=ns.new('ShaderNodeEmission');sh.inputs[0].default_value=(*col,1);sh.inputs[1].default_value=v;ln.new(sh.outputs[0],ns.get('Material Output').inputs[0]);return m
white=emission('Panel annotation / white',(.88,.92,.97),1.7);muted=emission('Panel annotation / grey',(.39,.50,.61),1.5)
def label(label,x,z,size,col):
 cr=bpy.data.curves.new(label,'FONT');cr.body=label;cr.size=size;cr.align_x='CENTER';cr.align_y='CENTER';ob=bpy.data.objects.new(label,cr);s.collection.objects.link(ob);ob.rotation_euler=(math.pi/2,0,0);ob.location=(x,.012,z);cr.materials.append(col)
def move(a):return np.column_stack([a[:,0],-a[:,2],a[:,1]])
casts=[]
for j in w['panels']:
 id=j['id']
 def read(k,dt,c):return np.fromfile(cap/(id+'-'+k),dtype=dt).reshape(-1,c)
 xyz=move(read('pos.f32','<f4',3));vv=move(read('norm.f32','<f4',3));uv=read('uv.f32','<f4',2).copy();uv[:,1]=1-uv[:,1];tri=read('tri.i32','<i4',3).copy()
 cr=np.cross(xyz[tri[:,1]]-xyz[tri[:,0]],xyz[tri[:,2]]-xyz[tri[:,0]]);neg=np.einsum('ij,ij->i',cr,vv[tri].mean(axis=1))<0;tri[neg]=tri[neg][:,::-1]
 me=bpy.data.meshes.new(id+' genuine native vertices');me.from_pydata(xyz.tolist(),[],tri.tolist());me.update();me.polygons.foreach_set('use_smooth',np.ones(len(tri),'?'));me.update();layer=me.uv_layers.new(name='RegisteredUV');l=tri.ravel();layer.data.foreach_set('uv',uv[l].ravel());me.normals_split_custom_set(vv[l].tolist());me.update()
 n=np.empty(len(l)*3,'f');me.corner_normals.foreach_get('vector',n);n=n.reshape(-1,3);delta=np.linalg.norm(vv[l]-n,axis=1);assert delta.max()<.003
 mat=bpy.data.materials.new('Original '+id);mat.use_nodes=True;ns=mat.node_tree.nodes;ln=mat.node_tree.links;bs=ns.get('Principled BSDF');bs.inputs['Specular IOR Level'].default_value=j['native_specular'];bs.inputs['Metallic'].default_value=j['native_metallic']
 def tex(role,space):
  n=ns.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(host/'textures'/j['map'][role]),check_existing=True);n.image.colorspace_settings.name=space;n.interpolation='Linear';n.extension='REPEAT';return n.outputs['Color']
 ln.new(tex('BaseColor','sRGB'),bs.inputs['Base Color']);ln.new(tex('Roughness','Non-Color'),bs.inputs['Roughness'])
 if 'Metallic' in j['map']:ln.new(tex('Metallic','Non-Color'),bs.inputs['Metallic'])
 normal=ns.new('ShaderNodeNormalMap');normal.space='TANGENT';normal.uv_map='RegisteredUV';normal.inputs['Strength'].default_value=j['native_normal_scale'];ln.new(tex('NormalGL','Non-Color'),normal.inputs['Color']);ln.new(normal.outputs['Normal'],bs.inputs['Normal'])
 # Do not bake AO into direct pigment: it was separately validated on the native material.
 me.materials.append(mat);o=bpy.data.objects.new(id,me);s.collection.objects.link(o);x,z,jd=j['display_center'];o.location=(x,-jd,z);o.scale=(j['display_scale'],)*3
 label(j['name'],x,z-.357,.054,white);label(id+'  /  '+str(round(1000*j['source_width_m']))+' mm sample',x,z-.418,.031,muted)
 casts.append({'id':id,'triangles':len(tri),'corners':len(l),'maximum_native_vs_CPU_loop_vector_delta':float(delta.max()),'native_material':j['native_mat']})
label('Map 001  /  Ten recovered materials',0,.929,.108,white)
label('Original source pixels on Godot inspection geometry',0,.816,.044,muted)
label('Blender Cycles CPU proof  /  panels enlarged individually  /  not a gameplay screenshot',0,-.989,.032,muted)
cam=bpy.data.cameras.new('Material contact sheet');cam.type='ORTHO';cam.ortho_scale=5.48;ob=bpy.data.objects.new('Material contact sheet',cam);s.collection.objects.link(ob);ob.location=(0,-4.1,-.006);aim(ob,(0,0,-.006));s.camera=ob
p=out/'Ten-original-materials-native-source.png';s.render.filepath=str(p);bpy.ops.render.render(write_still=True);r={'native_geometry':w['source'],'png':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'resolution':[1536,660],'source_renderer':'Blender 4.3.2 Cycles CPU neutral studio from Godot arrays; actual compiled resource/42 texture identity preceding native test. No native GPU framebuffer.','source_transfer':casts};(out/'actual-gallery-frame.json').write_text(json.dumps(r,indent=2)+'\n');print('gallery',p.stat().st_size,r['sha256'],flush=True)
