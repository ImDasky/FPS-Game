"""Inspect the exact editable runtime OBJ + its original four PBR maps. Blender Cycles CPU, not a Godot GPU capture."""
from pathlib import Path
import bpy,os,sys,math
from mathutils import Vector
p=Path(__file__).resolve().parents[1];a=p/'project/Map001/Props/B-MAILBOX-001';v=sys.argv[-1];q=os.environ.get('FEN_QUICK')=='1';ev=p/'proof'/('quick' if q else 'plates');ev.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=str(a/'meshes'/('SM_Fenside_47_'+('Far' if v=='lod' else 'Near')+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
obj=next(x for x in bpy.context.scene.objects if x.type=='MESH')
assert len(obj.data.polygons)==(2324 if v=='lod' else 5428)
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
m=mat('Independent exact paint and hardware atlas',(1,1,1),1);bs=m.node_tree.nodes.get('Principled BSDF')
for ch in ['BaseColor','NormalGL','Roughness','Metallic']:
 im=bpy.data.images.load(str(a/'textures'/('Fenside47_'+ch+'.png')));im.colorspace_settings.name='sRGB' if ch=='BaseColor' else 'Non-Color'
 t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im
 if ch=='NormalGL':
  n=m.node_tree.nodes.new('ShaderNodeNormalMap');m.node_tree.links.new(t.outputs['Color'],n.inputs['Color']);m.node_tree.links.new(n.outputs['Normal'],bs.inputs['Normal'])
 else:m.node_tree.links.new(t.outputs['Color'],bs.inputs['Base Color' if ch=='BaseColor' else ch])
obj.data.materials.clear();obj.data.materials.append(m)
wallmat=mat('Wall witness medium light plaster',(.24,.225,.190),.80)
bpy.ops.mesh.primitive_plane_add(size=5,location=(0,.00001,.18),rotation=(math.pi/2,0,0));wall=bpy.context.object;wall.data.materials.append(wallmat)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=152 if v=='beauty' else 68;s.cycles.adaptive_threshold=.020 if v=='beauty' else .030;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=2;s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=768 if v=='beauty' else 620;s.render.resolution_y=768 if v=='beauty' else 620;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Covered entrance world fill');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.62,.72,.80,1);bg.inputs['Strength'].default_value=.18
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def area(name,pos,target,w,h,energy,col):
 d=bpy.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.size=w;d.size_y=h;d.energy=energy;d.color=col
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=pos;point(o,target)
area('overcast entrance window',(-.65,-.6,1.04),(0,-.03,.18),.54,.83,41,(1,.93,.80))
area('reflected cooling sidewalk',(.71,-.45,.23),(0,-.09,.18),.27,.43,15,(.73,.86,1))
area('low soft door bounce',(-.1,-.72,.08),(0,-.1,.14),.72,.29,3.1,(.94,.96,1))
cam=bpy.data.cameras.new('Map001 metric inspection');co=bpy.data.objects.new('inspection camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.005;cam.sensor_width=36
def setcam(x,t,l):co.location=x;point(co,t);cam.lens=l
setcam((.35,-.87,.425),(0,-.073,.185),64)
if v=='alternate':setcam((-.36,-.76,.342),(0,-.065,.185),57)
if v=='neutral':setcam((.015,-.92,.247),(0,-.075,.185),63)
if v=='slot-detail':setcam((-.165,-.53,.315),(0,-.108,.300),76)
if v in ['clay','blocked','wire','scale']:
 cl=mat('Neutral clay inspection',(.35,.36,.34),.67);obj.data.materials.clear();obj.data.materials.append(cl);setcam((-.20,-.62,.32),(0,-.089,.241),53)
 if v=='blocked':
  # Deliberately fill across the actual aperture in front of its inner throat. Never part of shipped geometry.
  bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.124,.300));box=bpy.context.object;box.dimensions=(.273,.002,.028);box.data.materials.append(cl)
 if v=='wire':
  dark=mat('Source edge overlay',(.03,.035,.032),.65);ws=obj.copy();ws.data=obj.data.copy();s.collection.objects.link(ws);ws.data.materials.clear();ws.data.materials.append(dark);ws.modifiers.new('Actual triangle edges','WIREFRAME').thickness=.00030
 if v=='scale':
  setcam((.07,-.98,.34),(0,-.06,.184),66);dk=mat('ruler ink',(.04,.06,.05),.7);lt=mat('ruler base',(.66,.61,.48),.69)
  def box(c,di,ma):bpy.ops.mesh.primitive_cube_add(size=1,location=c);ob=bpy.context.object;ob.dimensions=di;ob.data.materials.append(ma)
  box((-.215,-.010,.131),(.011,.003,.20),lt)
  for k in range(21):box((-.215,-.012,.031+.01*k),(.009 if k%5==0 else .005,.001,.0008),dk)
if v=='lod':setcam((.55,-1.60,.48),(0,-.066,.18),61)
if v=='receiver':
 import json,hashlib
 # Optional recovered original Map001 held V7 wall, never repackaged in this prop.
 source=Path(os.environ['FEN_WALL_GLB']);assert hashlib.sha256(source.read_bytes()).hexdigest()=='a0ef4b6164abb71fbfda1ff5ad2b001dda9bae8e232fff389a51b9a0f7766b0b'
 d=json.loads((p/'proof/wall-fit.json').read_text())['locations'][0];assert d['scope_gate_spread_under_2mm']
 bpy.ops.import_scene.gltf(filepath=str(source),import_pack_images=True);wr=[a for a in bpy.context.selected_objects if a.parent is None];assert len(wr)==1
 wr[0].location+=Vector((-.75,d['reference_seat_metres'],-1.22));wall.hide_render=True
 setcam((.25,-.98,.325),(0,-.073,.21),57);s.cycles.samples=72
if q:s.cycles.samples=7;s.render.resolution_percentage=48
s.render.filepath=str(ev/(v+'.png'));bpy.ops.render.render(write_still=True)
