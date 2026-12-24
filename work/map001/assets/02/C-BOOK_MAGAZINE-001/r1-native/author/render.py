"""Real Blender CPU proof: Studio opens the exact Native Wavefront, original atlas, chosen tier."""
from pathlib import Path
import bpy,math,sys,os
from mathutils import Vector
base=Path(__file__).resolve().parents[1];a=base/'project/Map001/Props/C-BOOK_MAGAZINE-001';view=sys.argv[-1];quick=os.getenv('BOOK_QUICK')=='1';out=base/'proof'/('quick' if quick else 'plates');out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.obj_import(filepath=str(a/'meshes'/('SM_Basin_Register_'+('Far' if view=='lod' else 'Near')+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
book=next(t for t in bpy.context.scene.objects if t.type=='MESH');import json
source=json.loads((base/'proof/geometry.json').read_text());assert len(book.data.polygons)==source['Far' if view=='lod' else 'Near']['tris']
def mat(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m
m=mat('Original bookcloth, paper and marker',(1,1,1),1);t=m.node_tree;b=t.nodes.get('Principled BSDF')
for ch in ['BaseColor','NormalGL','Roughness']:
 im=bpy.data.images.load(str(a/'textures'/('BasinRegister_'+ch+'.png')));im.colorspace_settings.name='sRGB' if ch=='BaseColor' else 'Non-Color';tx=t.nodes.new('ShaderNodeTexImage');tx.image=im
 if ch=='NormalGL':
  no=t.nodes.new('ShaderNodeNormalMap');t.links.new(tx.outputs['Color'],no.inputs['Color']);t.links.new(no.outputs['Normal'],b.inputs['Normal'])
 else:t.links.new(tx.outputs['Color'],b.inputs['Base Color' if ch=='BaseColor' else 'Roughness'])
book.data.materials.clear();book.data.materials.append(m)
deskmat=mat('Neutral textured-free measurement desk',(.155,.148,.13),.72);bpy.ops.mesh.primitive_plane_add(size=4,location=(0,0,-.00004));desk=bpy.context.object;desk.data.materials.append(deskmat)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=128 if view=='beauty' else 64;s.cycles.adaptive_threshold=.018 if view=='beauty' else .031;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=2;s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=820 if view=='beauty' else 650;s.render.resolution_y=710 if view=='beauty' else 550;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Window fill');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.67,.74,.79,1);bg.inputs['Strength'].default_value=.19
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,xyz,target,watts,wh,color):
 d=bpy.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.size,d.size_y=wh;d.energy=watts;d.color=color;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=xyz;aim(o,target)
area('library window',(-.24,.10,.48),(0,0,.012),10.5,(.28,.47),(1,.94,.81));area('cool return',(.34,-.21,.23),(0,0,.015),5.2,(.14,.30),(.78,.87,1));area('soft lower fill',(-.12,-.38,.215),(0,-.05,.02),2.6,(.42,.20),(.96,.94,.88))
c=bpy.data.cameras.new('near-first-person asset plate');cam=bpy.data.objects.new('document camera',c);s.collection.objects.link(cam);s.camera=cam;c.sensor_width=36;c.clip_start=.002
def place(pos,target,lens):cam.location=pos;aim(cam,target);c.lens=lens
place((.136,-.292,.323),(0,.008,.012),54)
if view=='alternate':place((-.205,.282,.176),(-.007,.008,.014),50)
elif view=='neutral':place((.014,-.210,.385),(0,.008,.012),55)
elif view in ['cloth','cloth-flat']:
 place((.013,-.047,.077),(-.009,.017,.0274),70)
 s.cycles.samples=160;s.cycles.adaptive_threshold=.011
 if view=='cloth-flat':
  # Same original ink/cloth base colour, viewpoint and illumination; proof-only flat normals
  # and constant .66 roughness isolate which cues the actual textile/print maps contribute.
  for inp in ['Normal','Roughness']:
   for edge in list(b.inputs[inp].links):t.links.remove(edge)
  b.inputs['Roughness'].default_value=.66
elif view=='edge':place((.126,-.19,.054),(.015,-.094,.0145),68)
elif view=='spine':place((-.138,.202,.062),(-.050,.092,.014),61)
elif view in ['clay','false-solid','wire','scale']:
 cl=mat('Textureless neutral clay',(.40,.40,.375),.65);book.data.materials.clear();book.data.materials.append(cl);place((-.158,.238,.075),(-.014,.08,.016),55)
 if view=='false-solid':
  # Proof-only false solid spine. Actual source unchanged.
  bpy.ops.mesh.primitive_cube_add(size=1,location=(-.071,-.0004,.0135));bp=bpy.context.object;bp.dimensions=(.0087,.2098,.0187);bp.data.materials.append(cl)
 if view=='wire':
  ink=mat('Source topology lines',(.025,.03,.029),.72);wire=book.copy();wire.data=book.data.copy();s.collection.objects.link(wire);wire.data.materials.clear();wire.data.materials.append(ink);wire.modifiers.new('Source topology','WIREFRAME').thickness=.000135
 if view=='scale':
  place((.110,-.338,.31),(-.004,.007,.012),51);body=mat('metric scale',(.6,.58,.51),.62);ink=mat('metric scale ticks',(.045,.046,.038),.72)
  def cub(xyz,dim,mm):bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.dimensions=dim;o.data.materials.append(mm)
  cub((.100,-.012,.001),(.009,.100,.002),body)
  for k in range(11):cub((.102,-.062+k*.010,.0021),(.007 if k%5==0 else .004,.00065,.0003),ink)
elif view=='lod':place((.18,-.47,.33),(0,.01,.013),45)
if quick:s.cycles.samples=7;s.render.resolution_percentage=48
s.render.filepath=str(out/(view+'.png'));bpy.ops.render.render(write_still=True)
