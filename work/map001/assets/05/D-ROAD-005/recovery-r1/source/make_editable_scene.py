"""Write a complete editable scene from actual game meshes with all original authorized donor PBR maps packed, including the 16-bit source height. Blender glTF import, no third-party code/auto-executing assets, no screenshots substituted."""
from pathlib import Path
import numpy as np,sys,bpy,json,hashlib
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];prod,stock,out=map(Path,args)
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(n,scalar=False):
 im=bpy.data.images.get(n) or bpy.data.images.load(str(stock/n));im.name=n
 if scalar:im.colorspace_settings.name='Non-Color'
 if not im.packed_file:im.pack()
 return im
asphalt=['Asphalt033_2K-PNG_'+s+'.png'for s in ['Color','NormalGL','Roughness','AmbientOcclusion']]
concrete=['TEX_URB_Concrete_Cast_001_'+s+'.png' for s in ['BaseColor','NormalGL','Roughness','AO']]
mats={}
for role,items in [('Asphalt',asphalt),('AsphaltDetail',asphalt),('CastFace',concrete),('DarkBed',asphalt)]:
 m=bpy.data.materials.new('Wickmarsh | '+role);m.use_nodes=True;nodes=m.node_tree.nodes;l=m.node_tree.links;bs=nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=0
 t=nodes.new('ShaderNodeTexCoord')
 if role in ('Asphalt','AsphaltDetail'):
  w=nodes.new('ShaderNodeSeparateXYZ');l.new(t.outputs['Generated'] if False else nodes.new('ShaderNodeNewGeometry').outputs['Position'],w.inputs[0]);mx=nodes.new('ShaderNodeMath');mx.operation='MULTIPLY';mx.inputs[1].default_value=.4;my=nodes.new('ShaderNodeMath');my.operation='MULTIPLY';my.inputs[1].default_value=.4;l.new(w.outputs['X'],mx.inputs[0]);l.new(w.outputs['Y'],my.inputs[0]);c=nodes.new('ShaderNodeCombineXYZ');l.new(mx.outputs[0],c.inputs[0]);l.new(my.outputs[0],c.inputs[1]);coords=c.outputs[0]
 else:coords=t.outputs['UV']
 ts=[]
 for i,fn in enumerate(items):
  tex=nodes.new('ShaderNodeTexImage');tex.label=('Base photograph','Normal OpenGL','Original roughness','AO')[i];tex.image=load(fn,i>0);l.new(coords,tex.inputs['Vector']);ts.append(tex)
 if role=='DarkBed':
  mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;l.new(ts[0].outputs['Color'],mix.inputs[1]);mix.inputs[2].default_value=(.71,.69,.65,1);l.new(mix.outputs[0],bs.inputs['Base Color'])
 else:l.new(ts[0].outputs[0],bs.inputs['Base Color'])
 l.new(ts[2].outputs['Color'],bs.inputs['Roughness']);n=nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.72 if role in ['CastFace','DarkBed'] else .75;l.new(ts[1].outputs[0],n.inputs['Color']);l.new(n.outputs[0],bs.inputs['Normal'])
 # Preserve the scanned ambient occlusion node as a separately inspectable map (Cycles physically lights the beauty view).
 mats[role]=m
height=load('original-concrete-height.png',True);height.use_fake_user=True
for tier in ['Near','Far']:
 co=bpy.data.collections.new('Playable origin | '+tier);bpy.context.scene.collection.children.link(co);old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(prod/f'Wickmarsh-{tier}.glb'),import_pack_images=False);incoming=set(bpy.data.objects)-old
 for ob in incoming:
  if ob.type!='MESH':
   for c in list(ob.users_collection):c.objects.unlink(ob)
   bpy.data.objects.remove(ob,do_unlink=True);continue
  for slot in ob.material_slots:
   role=slot.material.name.split('.')[0] if slot.material else '';assert role in mats,role;slot.material=mats[role]
  for c in list(ob.users_collection):c.objects.unlink(ob)
  co.objects.link(ob);ob.name=f'{tier} | '+ob.name.split('.')[0];ob.data.name=ob.name;ob.hide_render=(tier=='Far');ob.hide_set(tier=='Far')
 bpy.context.view_layer.update()
for k,y in [('Entrance | grid',0),('Exit | grid',4)]:
 ob=bpy.data.objects.new(k,None);bpy.context.scene.collection.objects.link(ob);ob.location=(4,y,0);ob.empty_display_size=.2
for m in list(bpy.data.materials):
 if not m.users:bpy.data.materials.remove(m)
for im in bpy.data.images:
 if im.packed_file:im.filepath='//source-registered/'+im.name
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene['asset_id']='D-ROAD-005';bpy.context.scene['authoring_scope']='New original Wickmarsh Lane recovery R1, not an old master. 8×4 m road, bounded .60 m registered cast gutter, Near and Far. Native files define gameplay.';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=False);print('WICKMARSH_EDITABLE',out.stat().st_size)
