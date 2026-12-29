"""Create editable whole crossing, native near and far source mesh roles, 4 linked instances per corner, 12 real packed picture maps, and an independently preserved 16-bit photograph. glTF and Blender keep the same finite stone UVs, triplanar world-space slab scan (1.4 m) and UV0 on central road (2.5 m)."""
from pathlib import Path
import bpy,sys,math,json,hashlib
prod,stock,height,out=map(Path,sys.argv[sys.argv.index('--')+1:]);bpy.ops.wm.read_factory_settings(use_empty=True)
def load(file,scalar):
 image=bpy.data.images.get(file.name)or bpy.data.images.load(str(file));image.name=file.name
 if scalar:image.colorspace_settings.name='Non-Color'
 if not image.packed_file:image.pack()
 return image
channels={'Asphalt':['Asphalt033_2K-PNG_'+z+'.png'for z in ('Color','NormalGL','Roughness','AmbientOcclusion')],'Limestone':['TEX_URB_Curb_Limestone_001_'+z+'.png'for z in ('Base','NormalGL','Roughness','AO')],'CastSlab':['TEX_URB_Concrete_Cast_001_'+z+'.png'for z in ('BaseColor','NormalGL','Roughness','AO')]}
mats={}
for role,info in [('Asphalt','Asphalt'),('Limestone','Limestone'),('CastSlab','CastSlab'),('CurbJoint','CastSlab'),('WalkJoint','CastSlab'),('Tactile','CastSlab')]:
 m=bpy.data.materials.new('Henshaw | '+role);m.use_nodes=True;tree=m.node_tree;N=tree.nodes.new;L=tree.links.new;bs=tree.nodes.get('Principled BSDF');tc=N('ShaderNodeTexCoord')
 world=role in ['CastSlab','CurbJoint','WalkJoint','Tactile']
 if world:
  v=N('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[3].default_value=1/1.4;L(N('ShaderNodeNewGeometry').outputs['Position'],v.inputs[0]);uv=v.outputs['Vector']
 else:uv=tc.outputs['UV']
 textures=[]
 for k,fn in enumerate(channels[info]):
  node=N('ShaderNodeTexImage');node.image=load(stock/fn,k>0);node.label=['Base scan','Original GL tangent normal','Intrinsic roughness','Original AO (separate)'][k];L(uv,node.inputs['Vector']);textures.append(node)
  if world:node.projection='BOX';node.projection_blend=.22
  if role=='Limestone':node.extension='EXTEND'
 col=textures[0].outputs['Color']
 if role.endswith('Joint') or role=='Tactile':
  tint=N('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.;tint.inputs[2].default_value=(.58,.42,.21,1) if role=='Tactile' else (.76,.70,.64,1);L(col,tint.inputs[1]);col=tint.outputs[0]
 L(col,bs.inputs['Base Color']);L(textures[2].outputs['Color'],bs.inputs['Roughness']);nm=N('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.75 if role=='Asphalt'else .65;L(textures[1].outputs['Color'],nm.inputs['Color']);L(nm.outputs[0],bs.inputs['Normal']);mats[role]=m
im=load(height,True);im.use_fake_user=True
for tier in ['Near','Far']:
 co=bpy.data.collections.new('Henshaw | '+tier);bpy.context.scene.collection.children.link(co)
 for part in ['Crossing','Corner']:
  bef=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(prod/f'Henshaw{part}-{tier}.glb'),import_pack_images=False);newlist=list(set(bpy.data.objects)-bef)
  for ob in newlist:
   if ob.type!='MESH':continue
   for slot in ob.material_slots:
    role=slot.material.name.split('.')[0];assert role in mats,role;slot.material=mats[role]
   for c in list(ob.users_collection):c.objects.unlink(ob)
   co.objects.link(ob);nm=ob.name.split('.')[0];ob.name=f'{tier} | '+nm;ob.data.name=ob.name;ob.hide_render=tier=='Far';ob.hide_set(tier=='Far')
   if part=='Corner':
    for rot in [1,2,3]:
     twin=ob.copy();twin.data=ob.data;co.objects.link(twin);twin.name=f'{tier} | {nm} Q{rot+1}';twin.rotation_mode="XYZ";twin.rotation_euler.z=rot*math.pi/2;twin.hide_set(tier=='Far')
  for ob in newlist:
   if ob.type!='MESH':bpy.data.objects.remove(ob,do_unlink=True)
for k,(x,z)in enumerate([(0,8),(8,0),(0,-8),(-8,0)]):
 ob=bpy.data.objects.new('Port %d | 8m asphalt, 2m flank'%k,None);bpy.context.scene.collection.objects.link(ob);ob.location=(x,-z,0);ob.empty_display_size=.25
for m in list(bpy.data.materials):
 if not m.users:bpy.data.materials.remove(m)
for im in bpy.data.images:
 if im.packed_file:im.filepath='//source-registered/'+im.name
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene['asset_id']='D-INTERSECTION-002';bpy.context.scene['dimensions']='16x16m; original level four-way crossing; 4 m grid extension, four splayed curb cuts; four shared geometric corner instances per LOD. Does not replace any prior street.';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=False);print('HENSHAW_EDITABLE',out.stat().st_size)
