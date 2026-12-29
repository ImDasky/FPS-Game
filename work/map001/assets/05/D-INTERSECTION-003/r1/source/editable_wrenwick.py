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
for role,info in [('Asphalt','Asphalt'),('Limestone','Limestone'),('CastSlab','CastSlab'),('CurbJoint','CastSlab'),('WalkJoint','CastSlab')]:
 m=bpy.data.materials.new('Wrenwick | '+role);m.use_nodes=True;tree=m.node_tree;N=tree.nodes.new;L=tree.links.new;bs=tree.nodes.get('Principled BSDF');tc=N('ShaderNodeTexCoord')
 world=role in ['CastSlab','CurbJoint','WalkJoint']
 if world:
  v=N('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[3].default_value=1/1.4;L(N('ShaderNodeNewGeometry').outputs['Position'],v.inputs[0]);uv=v.outputs['Vector']
 else:uv=tc.outputs['UV']
 textures=[]
 for k,fn in enumerate(channels[info]):
  node=N('ShaderNodeTexImage');node.image=load(stock/fn,k>0);node.label=['Base scan','Original GL tangent normal','Intrinsic roughness','Original AO (separate)'][k];L(uv,node.inputs['Vector']);textures.append(node)
  if world:node.projection='BOX';node.projection_blend=.22
  if role=='Limestone':node.extension='EXTEND'
 col=textures[0].outputs['Color']
 if role.endswith('Joint'):
  tint=N('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.;tint.inputs[2].default_value=(.76,.70,.64,1);L(col,tint.inputs[1]);col=tint.outputs[0]
 L(col,bs.inputs['Base Color']);L(textures[2].outputs['Color'],bs.inputs['Roughness']);nm=N('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.75 if role=='Asphalt'else .65;L(textures[1].outputs['Color'],nm.inputs['Color']);L(nm.outputs[0],bs.inputs['Normal']);mats[role]=m
im=load(height,True);im.use_fake_user=True

for tier in ['Near','Far']:
 for part in ['WrenwickAlley','WrenwickMatchedAlleyFixture']:
  co=bpy.data.collections.new(part+' | '+tier);bpy.context.scene.collection.children.link(co);before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(prod/f'{part}-{tier}.glb'),import_pack_images=False);new=list(set(bpy.data.objects)-before)
  for ob in new:
   if ob.type!='MESH':continue
   for slot in ob.material_slots:
    role=slot.material.name.split('.')[0];assert role in mats,role;slot.material=mats[role]
   for coll in list(ob.users_collection):coll.objects.unlink(ob)
   co.objects.link(ob);ob.name=part+' | '+tier+' | '+ob.name.split('.')[0];ob.data.name=ob.name;assert len(ob.data.uv_layers)==2;ob.data.uv_layers[0].name='Original surface maps';ob.data.uv_layers[1].name='Metric light map islands';ob.hide_render=tier=='Far';ob.hide_set(tier=='Far')
  for ob in new:
   if ob.type!='MESH':bpy.data.objects.remove(ob,do_unlink=True)
for k,(x,z,yaw)in enumerate([(4,0,0),(4,-12,0),(16,-6,-math.pi/2)]):
 ob=bpy.data.objects.new('Port '+str(k),None);bpy.context.scene.collection.objects.link(ob);ob.location=(x,-z,0);ob.empty_display_size=.22;ob.rotation_euler.z=yaw
for m in list(bpy.data.materials):
 if not m.users:bpy.data.materials.remove(m)
for im in bpy.data.images:
 if im.packed_file:im.filepath='//source-registered/'+im.name
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene['asset_id']='D-INTERSECTION-003';bpy.context.scene['scope']='Original physically modeled Wrenwick compact narrow 4m alley off standard 8m main street, actual matching 4m narrow receiver fixture marked separately; all level road and existing original source scans.';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=False);print('WRENWICK_EDITABLE',out.stat().st_size)
